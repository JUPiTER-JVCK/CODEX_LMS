import Foundation
import Observation
import SwiftUI
import CodexCore
#if os(macOS)
import AppKit
#endif

/// App state: the table of contents, the reader's saved progress and the page being shown.
@MainActor
@Observable
final class BookStore {
    let toc: TOC
    @ObservationIgnored let search: BookSearch
    @ObservationIgnored let web = WebController()

    private(set) var state: BookState
    /// Chapter or special page id that is showing.
    private(set) var currentPage: String
    private(set) var currentSection: String = ""
    private(set) var currentTitle: String = "CODEX_LMS"
    /// False until the book has loaded once; the reader stays hidden until then (no blank flash).
    private(set) var pageReady = false
    private(set) var canGoBack = false
    private(set) var canGoForward = false
    /// Last quiet state reported by the page (`ws-0-bar.js`).
    private var pageBarQuiet = false
    /// True on macOS while a menu is open, so the toolbar never fades out under the reader's pointer.
    private(set) var menuOpen = false
    /// True on macOS while the reader has scrolled down and no menu is open.
    var barQuiet: Bool { pageBarQuiet && !menuOpen }
    /// Current section heading scrolled behind the Mac title bar, and the text column left edge in CSS px.
    private(set) var pinnedSectionTitle: String = ""
    private(set) var pageTextLeft: Double = 0
    /// Parts that are open in the sidebar, saved between launches.
    private(set) var openParts: Set<String> {
        didSet { UserDefaults.standard.set(openParts.sorted(), forKey: Self.openPartsKey) }
    }
    /// The chapter last picked from its second entry in the sidebar, which then stays highlighted.
    private var listedPage: String? = nil

    /// Page zoom for the book (1 = 100%), saved between launches.
    var textZoom: Double {
        didSet {
            UserDefaults.standard.set(textZoom, forKey: Self.zoomKey)
            web.webView.pageZoom = textZoom
            #if os(macOS)
            pushBarMetrics(force: true)
            #endif
        }
    }
    static let zoomRange = 0.7...2.0
    private static let zoomKey = "textZoom"
    private static let openPartsKey = "openParts"

    @ObservationIgnored private var rawState: String
    @ObservationIgnored private let stateURL: URL
    #if os(macOS)
    @ObservationIgnored private var menuObservers: [NSObjectProtocol] = []
    @ObservationIgnored private var lastBarHeight: Double = 0
    @ObservationIgnored private var lastViewHeight: Double = 0
    @ObservationIgnored private var lastSentZoom: Double = 0
    #endif

    init() {
        guard let url = Bundle.main.url(forResource: "toc", withExtension: "json", subdirectory: "dist"),
              let toc = try? TOC.load(from: url) else {
            preconditionFailure("dist/toc.json is missing from the app bundle; run python3 tools/build.py")
        }
        self.toc = toc
        search = BookSearch(toc: toc)

        let support = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0]
            .appendingPathComponent("CODEX_LMS", isDirectory: true)
        try? FileManager.default.createDirectory(at: support, withIntermediateDirectories: true)
        stateURL = support.appendingPathComponent("state.json")
        let data = (try? Data(contentsOf: stateURL)) ?? Data("{}".utf8)
        // Work with locals: @Observable properties can't be read until every one is set.
        let saved = BookState.decode(data)
        let page = saved.last.isEmpty ? (toc.chapters.first?.id ?? "welcome") : toc.resolve(saved.last)
        rawState = String(decoding: data, as: UTF8.self)
        state = saved
        currentPage = page
        currentTitle = toc.title(of: page) ?? "CODEX_LMS"
        var parts = Set(UserDefaults.standard.stringArray(forKey: Self.openPartsKey) ?? [])
        if let home = toc.homePart(of: page) { parts.insert(home) }
        openParts = parts
        let zoom = UserDefaults.standard.double(forKey: Self.zoomKey)
        textZoom = Self.zoomRange.contains(zoom) ? zoom : 1
        web.webView.pageZoom = textZoom

        web.stateProvider = { [unowned self] in self.rawState }
        web.onSave = { [unowned self] json in self.savePageState(json) }
        web.onRoute = { [unowned self] id, sec, title in self.didRoute(id: id, section: sec, title: title) }
        web.onLoaded = { [unowned self] in
            self.pageBarQuiet = false
            self.pinnedSectionTitle = ""
            self.web.apply(theme: self.state.theme)
            self.pageReady = true
            #if os(macOS)
            self.pushBarMetrics(force: true)
            #endif
        }
        web.onHistoryChange = { [unowned self] back, forward in
            self.canGoBack = back
            self.canGoForward = forward
        }
        #if os(macOS)
        web.onBarQuiet = { [unowned self] quiet in
            self.pageBarQuiet = quiet
        }
        web.onSection = { [unowned self] title, left in
            self.pinnedSectionTitle = title
            self.pageTextLeft = left
        }
        let center = NotificationCenter.default
        menuObservers = [
            center.addObserver(forName: NSMenu.didBeginTrackingNotification, object: nil, queue: .main) { [weak self] _ in
                MainActor.assumeIsolated {
                    self?.menuOpen = true
                }
            },
            center.addObserver(forName: NSMenu.didEndTrackingNotification, object: nil, queue: .main) { [weak self] _ in
                MainActor.assumeIsolated {
                    self?.menuOpen = false
                }
            },
        ]
        #endif
    }

    #if os(macOS)
    func updateBarMetrics(barHeight: Double, viewHeight: Double) {
        guard barHeight > 0, viewHeight > 0 else { return }
        guard barHeight != lastBarHeight || viewHeight != lastViewHeight else { return }
        lastBarHeight = barHeight
        lastViewHeight = viewHeight
        pushBarMetrics(force: true)
    }

    private func pushBarMetrics(force: Bool) {
        guard pageReady, lastBarHeight > 0, lastViewHeight > 0 else { return }
        guard force || lastSentZoom != textZoom else { return }
        lastSentZoom = textZoom
        web.setBarMetrics(barHeight: lastBarHeight, viewHeight: lastViewHeight, pageZoom: textZoom)
    }
    #endif

    func start() {
        web.start(route: currentPage)
    }

    // MARK: navigation

    /// Shows a chapter, special page or `chapter/anchor`.
    func open(_ asked: String) {
        let route = toc.resolve(asked)
        let id = String(route.split(separator: "/", maxSplits: 1).first ?? "")
        guard !id.isEmpty else { return }
        listedPage = nil
        openHomePart(of: id)
        let section = route.count > id.count ? String(route.dropFirst(id.count + 1)) : ""
        if id == currentPage && section.isEmpty && currentSection.isEmpty { return }
        currentPage = id
        currentSection = section
        web.navigate(to: route)
    }

    /// A sidebar selection: a route, or the tag of a chapter's second entry.
    func select(_ row: String) {
        guard let id = SidebarRow.listedChapter(tag: row) else { return open(row) }
        open(id)
        listedPage = id
    }

    func setPart(_ id: String, open: Bool) {
        if open { openParts.insert(id) } else { openParts.remove(id) }
    }

    private func openHomePart(of page: String) {
        if let home = toc.homePart(of: page) { openParts.insert(home) }
    }

    var currentChapter: Chapter? { toc.chapter(id: currentPage) }

    /// Subtitle for the Mac window title bar (e.g. "CODEX_LMS · Chapter 45").
    var currentSubtitle: String {
        if let chapter = currentChapter {
            return "CODEX_LMS · Chapter \(chapter.num)"
        }
        return "CODEX_LMS"
    }

    /// Sidebar row to highlight: the section when it is one of the chapter's headings
    /// (not a command card or exercise anchor), otherwise the chapter. The chapter's home row,
    /// unless it was picked from its second entry.
    var selectedRow: String {
        guard !currentSection.isEmpty,
              currentChapter?.sections.contains(where: { $0.id == currentSection }) == true else {
            return listedPage == currentPage ? SidebarRow.listingTag(currentPage) : currentPage
        }
        return "\(currentPage)/\(currentSection)"
    }

    private func didRoute(id: String, section: String, title: String) {
        // A link, "Next" or Back led to another page. The same page is the echo of `open`.
        if id != currentPage {
            listedPage = nil
            pinnedSectionTitle = ""
            openHomePart(of: id)
        }
        currentPage = id
        currentSection = section
        currentTitle = toc.title(of: id) ?? Inline.plain(title)
    }

    // MARK: text size

    func zoomIn() { setZoom(textZoom + 0.1) }
    func zoomOut() { setZoom(textZoom - 0.1) }
    func resetZoom() { textZoom = 1 }
    var canZoomIn: Bool { textZoom < Self.zoomRange.upperBound - 0.001 }
    var canZoomOut: Bool { textZoom > Self.zoomRange.lowerBound + 0.001 }

    private func setZoom(_ z: Double) {
        // Round to whole tens of percent so repeated steps don't drift (0.7999...).
        textZoom = min(max((z * 10).rounded() / 10, Self.zoomRange.lowerBound), Self.zoomRange.upperBound)
    }

    // MARK: state

    private func savePageState(_ json: String) {
        guard var updated = try? JSONDecoder().decode(BookState.self, from: Data(json.utf8)) else { return }
        // The toolbar owns appearance. An in-flight page save may still carry the previous theme.
        if updated.theme != state.theme {
            updated.theme = state.theme
            save(String(decoding: updated.encoded(), as: UTF8.self))
        } else {
            save(json)
        }
    }

    private func save(_ json: String) {
        rawState = json
        let data = Data(json.utf8)
        state = BookState.decode(data)
        do {
            try data.write(to: stateURL, options: .atomic)
        } catch {
            NSLog("CODEX_LMS: could not save progress: %@", String(describing: error))
        }
    }

    func progress(for chapter: Chapter) -> ItemProgress { state.progress(for: chapter) }

    var overallProgress: ItemProgress { state.progress(for: toc) }

    // MARK: appearance

    enum Appearance: String, CaseIterable, Identifiable {
        case system = "", light, dark
        var id: String { rawValue }
        var label: String {
            switch self {
            case .system: return "System"
            case .light: return "Light"
            case .dark: return "Dark"
            }
        }
    }

    var appearance: Appearance {
        get { Appearance(rawValue: state.theme) ?? .system }
        set {
            var s = state
            s.theme = newValue.rawValue
            let json = String(decoding: s.encoded(), as: UTF8.self)
            save(json)
            if pageReady { web.apply(theme: newValue.rawValue) }
        }
    }

    var colorScheme: ColorScheme? {
        switch appearance {
        case .system: return nil
        case .light: return .light
        case .dark: return .dark
        }
    }
}
