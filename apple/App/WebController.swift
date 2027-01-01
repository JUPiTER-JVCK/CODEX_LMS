import Foundation
import WebKit
#if os(macOS)
import AppKit
#else
import UIKit
#endif

/// Owns the WKWebView that shows the book, and the bridge between the page and the app.
///
/// Page to app: the engine (src/engine.js) saves through `window.__store`, which the injected
/// script below routes to the "codex" message handler, and posts `{type: "route"}` whenever the
/// page changes. App to page: navigation sets `location.hash` and appearance calls
/// `window.__setReaderTheme`.
@MainActor
final class WebController: NSObject {
    let webView: WKWebView

    /// Current saved state as JSON text; read each time the page loads.
    var stateProvider: () -> String = { "{}" }
    var onSave: (String) -> Void = { _ in }
    var onRoute: (_ id: String, _ section: String, _ title: String) -> Void = { _, _, _ in }
    var onLoaded: () -> Void = {}
    var onHistoryChange: (_ canGoBack: Bool, _ canGoForward: Bool) -> Void = { _, _ in }
    var onBarQuiet: (Bool) -> Void = { _ in }
    var onSection: (_ title: String) -> Void = { _ in }

    private var started = false
    private var observations: [NSKeyValueObservation] = []
    private var downloadDestinations: [WKDownload: URL] = [:]

    override init() {
        let config = WKWebViewConfiguration()
        if let root = Bundle.main.url(forResource: "dist", withExtension: nil) {
            config.setURLSchemeHandler(BundleSchemeHandler(root: root), forURLScheme: BundleSchemeHandler.scheme)
        }
        config.defaultWebpagePreferences.allowsContentJavaScript = true
        #if os(iOS)
        config.allowsInlineMediaPlayback = true
        #endif
        webView = WKWebView(frame: .zero, configuration: config)
        super.init()
        config.userContentController.add(WeakMessageHandler(self), name: "codex")
        config.userContentController.addScriptMessageHandler(WeakReplyHandler(self), contentWorld: .page, name: "codexClipboard")
        webView.navigationDelegate = self
        webView.uiDelegate = self
        #if os(iOS)
        // Let the app's background show until the page paints its own (no white flash in dark mode).
        webView.isOpaque = false
        webView.backgroundColor = .clear
        webView.scrollView.backgroundColor = .clear
        #endif
        // Back/forward enablement follows the page's history, including in-page (#hash) moves.
        // KVO for WKWebView arrives on the main thread.
        let update: @Sendable (WKWebView, NSKeyValueObservedChange<Bool>) -> Void = { [weak self] view, _ in
            MainActor.assumeIsolated { self?.onHistoryChange(view.canGoBack, view.canGoForward) }
        }
        observations = [
            webView.observe(\.canGoBack, options: [.new], changeHandler: update),
            webView.observe(\.canGoForward, options: [.new], changeHandler: update),
        ]
        #if DEBUG
        webView.isInspectable = true
        #endif
    }

    /// Loads the book once, at `#route`.
    func start(route: String) {
        guard !started else { return }
        started = true
        installBridge()
        var c = URLComponents(url: BundleSchemeHandler.indexURL, resolvingAgainstBaseURL: false)!
        c.fragment = route
        webView.load(URLRequest(url: c.url ?? BundleSchemeHandler.indexURL))
    }

    func navigate(to route: String) {
        // Setting the same hash again fires no event; re-run the engine's router so the
        // page still scrolls back to that section.
        evaluate("""
        (function(h){ if (location.hash === h) window.dispatchEvent(new HashChangeEvent('hashchange')); else location.hash = h; })(\(Self.jsString("#" + route)));
        """)
    }

    func goBack() { if webView.canGoBack { webView.goBack() } }
    func goForward() { if webView.canGoForward { webView.goForward() } }

    func reload() {
        // The bridge script carries the saved state, so refresh it before the page reloads.
        installBridge()
        webView.reload()
    }

    /// Appearance changes leave the page's pending progress and placeholder edits in place.
    func apply(theme: String) {
        evaluate("window.__setReaderTheme?.(\(Self.jsString(theme)));")
    }

    /// Passes the Mac title bar height, web view height, and zoom so the page sets scroll padding and tracks sections.
    func setBarMetrics(barHeight: Double, viewHeight: Double, pageZoom: Double) {
        evaluate("window.__setBarMetrics?.(\(barHeight), \(viewHeight), \(pageZoom));")
    }

    private func evaluate(_ js: String) {
        webView.evaluateJavaScript(js) { _, error in
            if let error { NSLog("CODEX_LMS: script failed: %@", String(describing: error)) }
        }
    }

    private func installBridge() {
        let ucc = webView.configuration.userContentController
        ucc.removeAllUserScripts()
        let source = """
        window.__app = 1;
        (function () {
          var initial;
          try { initial = JSON.parse(\(Self.jsString(stateProvider()))); } catch (e) { }
          window.__store = {
            load: function () { return initial; },
            save: function (s) {
              try { window.webkit.messageHandlers.codex.postMessage({ type: 'save', state: JSON.stringify({ ...initial, ...s }) }); } catch (e) { }
            }
          };
        })();
        """
        ucc.addUserScript(WKUserScript(source: source, injectionTime: .atDocumentStart, forMainFrameOnly: true))
    }

    /// A JavaScript string literal for any text.
    static func jsString(_ s: String) -> String {
        let data = (try? JSONEncoder().encode(s)) ?? Data("\"\"".utf8)
        return String(decoding: data, as: UTF8.self)
            .replacingOccurrences(of: "\u{2028}", with: "\\u2028")
            .replacingOccurrences(of: "\u{2029}", with: "\\u2029")
    }

    fileprivate func handle(_ body: Any) {
        guard let msg = body as? [String: Any], let type = msg["type"] as? String else { return }
        switch type {
        case "save":
            if let state = msg["state"] as? String { onSave(state) }
        case "route":
            onRoute(msg["id"] as? String ?? "", msg["sec"] as? String ?? "", msg["title"] as? String ?? "")
        case "bar":
            if let quiet = msg["quiet"] as? Bool { onBarQuiet(quiet) }
        case "section":
            onSection(msg["title"] as? String ?? "")
        default:
            break
        }
    }

    fileprivate func readClipboard(from frame: WKFrameInfo) -> String? {
        guard frame.isMainFrame,
              frame.securityOrigin.`protocol` == BundleSchemeHandler.scheme,
              frame.securityOrigin.host == "book" else {
            return nil
        }
        #if os(macOS)
        return NSPasteboard.general.string(forType: .string)
        #else
        return UIPasteboard.general.string
        #endif
    }

    fileprivate static func openExternally(_ url: URL) {
        #if os(macOS)
        NSWorkspace.shared.open(url)
        #else
        UIApplication.shared.open(url)
        #endif
    }
}

extension WebController: WKNavigationDelegate, WKUIDelegate {
    #if os(macOS)
    func webView(_ webView: WKWebView, runOpenPanelWith parameters: WKOpenPanelParameters,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping @MainActor @Sendable ([URL]?) -> Void) {
        guard frame.isMainFrame, frame.request.url?.scheme == BundleSchemeHandler.scheme,
              frame.request.url?.host == BundleSchemeHandler.indexURL.host, let window = webView.window else {
            completionHandler(nil)
            return
        }
        let panel = NSOpenPanel()
        panel.canChooseDirectories = parameters.allowsDirectories
        panel.canChooseFiles = !parameters.allowsDirectories
        panel.allowsMultipleSelection = parameters.allowsMultipleSelection
        panel.beginSheetModal(for: window) { result in
            completionHandler(result == .OK ? panel.urls : nil)
        }
    }
    #endif

    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction) async -> WKNavigationActionPolicy {
        if action.shouldPerformDownload { return .download }
        guard let url = action.request.url, let scheme = url.scheme?.lowercased() else { return .allow }
        let mainFrame = action.targetFrame?.isMainFrame ?? true
        // Web links leave the app and open in the browser; the book itself and the playground
        // frames (about:, blob:, data:) stay inside.
        if mainFrame, ["http", "https", "mailto"].contains(scheme) {
            Self.openExternally(url)
            return .cancel
        }
        return .allow
    }

    func webView(_ webView: WKWebView, navigationAction: WKNavigationAction, didBecome download: WKDownload) {
        download.delegate = self
    }

    // target="_blank" and window.open: open web links in the browser instead of a new view.
    func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration, for action: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        if let url = action.request.url, ["http", "https", "mailto"].contains(url.scheme?.lowercased() ?? "") {
            Self.openExternally(url)
        }
        return nil
    }

    func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
        onLoaded()
    }

    // Show the web view even if the load failed, so the reader never sits behind a spinner.
    func webView(_ webView: WKWebView, didFail navigation: WKNavigation!, withError error: Error) {
        NSLog("CODEX_LMS: page failed: %@", String(describing: error))
        onLoaded()
    }

    func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {
        NSLog("CODEX_LMS: page failed to start: %@", String(describing: error))
        onLoaded()
    }

    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
        reload()
    }
}

extension WebController: WKDownloadDelegate {
    func download(_ download: WKDownload, decideDestinationUsing response: URLResponse, suggestedFilename: String) async -> URL? {
        let files = FileManager.default
        let basename = (suggestedFilename as NSString).lastPathComponent
        let filename = ["", ".", "..", "/"].contains(basename) ? "Download" : basename
        do {
            #if os(macOS)
            // Receive into an empty destination first. The save panel can then replace an existing file safely.
            let directory = files.temporaryDirectory.appendingPathComponent(UUID().uuidString, isDirectory: true)
            try files.createDirectory(at: directory, withIntermediateDirectories: false)
            let destination = directory.appendingPathComponent(filename)
            #else
            let documents = try files.url(for: .documentDirectory, in: .userDomainMask, appropriateFor: nil, create: true)
            let directory = documents.appendingPathComponent("Downloads", isDirectory: true)
            try files.createDirectory(at: directory, withIntermediateDirectories: true)
            let name = filename as NSString
            let suffix = name.pathExtension.isEmpty ? "" : "." + name.pathExtension
            var destination = directory.appendingPathComponent(filename)
            var number = 2
            while files.fileExists(atPath: destination.path) || downloadDestinations.values.contains(destination) {
                destination = directory.appendingPathComponent("\(name.deletingPathExtension) \(number)\(suffix)")
                number += 1
            }
            #endif
            downloadDestinations[download] = destination
            return destination
        } catch {
            NSLog("CODEX_LMS: could not prepare download: %@", String(describing: error))
            return nil
        }
    }

    func downloadDidFinish(_ download: WKDownload) {
        guard let source = downloadDestinations.removeValue(forKey: download) else { return }
        #if os(macOS)
        let panel = NSSavePanel()
        panel.nameFieldStringValue = source.lastPathComponent
        panel.directoryURL = FileManager.default.urls(for: .downloadsDirectory, in: .userDomainMask).first
        panel.begin { result in
            let files = FileManager.default
            defer { try? files.removeItem(at: source.deletingLastPathComponent()) }
            guard result == .OK, let destination = panel.url else { return }
            do {
                if files.fileExists(atPath: destination.path) {
                    try Data(contentsOf: source, options: .mappedIfSafe).write(to: destination, options: .atomic)
                } else {
                    try files.moveItem(at: source, to: destination)
                }
            } catch {
                NSAlert(error: error).runModal()
            }
        }
        #endif
    }

    func download(_ download: WKDownload, didFailWithError error: Error, resumeData: Data?) {
        if let destination = downloadDestinations.removeValue(forKey: download) {
            #if os(macOS)
            try? FileManager.default.removeItem(at: destination.deletingLastPathComponent())
            #else
            try? FileManager.default.removeItem(at: destination)
            #endif
        }
        NSLog("CODEX_LMS: download failed: %@", String(describing: error))
    }
}

/// WKUserContentController keeps its handlers alive; this breaks the retain cycle.
private final class WeakMessageHandler: NSObject, WKScriptMessageHandler {
    weak var target: WebController?

    init(_ target: WebController) {
        self.target = target
    }

    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
        let body = message.body
        MainActor.assumeIsolated { target?.handle(body) }
    }
}

/// Reply handler for `codexClipboard`, keeping WebController weakly referenced.
private final class WeakReplyHandler: NSObject, WKScriptMessageHandlerWithReply {
    weak var target: WebController?

    init(_ target: WebController) {
        self.target = target
    }

    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage, replyHandler: @escaping (Any?, String?) -> Void) {
        let frame = message.frameInfo
        MainActor.assumeIsolated {
            replyHandler(target?.readClipboard(from: frame) ?? NSNull(), nil)
        }
    }
}
