import SwiftUI
import CodexCore
#if os(macOS)
import AppKit
#endif

struct ContentView: View {
    @Environment(BookStore.self) private var store
    @Environment(\.accessibilityReduceTransparency) private var reduceTransparency
    @Environment(\.accessibilityVoiceOverEnabled) private var voiceOverEnabled
    @State private var query = ""
    @State private var columnVisibility: NavigationSplitViewVisibility = .automatic

    private var barQuiet: Bool {
        #if os(macOS)
        store.barQuiet && !voiceOverEnabled
        #else
        false
        #endif
    }

    private var hideToolbarBackground: Bool {
        #if os(macOS)
        if reduceTransparency || voiceOverEnabled { return false }
        return barQuiet || !store.pinnedSectionTitle.isEmpty
        #else
        return false
        #endif
    }

    var body: some View {
        NavigationSplitView(columnVisibility: $columnVisibility) {
            Sidebar(query: query)
                .navigationTitle("CODEX_LMS")
                #if os(macOS)
                .navigationSplitViewColumnWidth(min: 240, ideal: 290, max: 380)
                #endif
        } detail: {
            BookWebView(controller: store.web)
                .opacity(store.pageReady ? 1 : 0)
                .overlay {
                    if !store.pageReady { ProgressView().controlSize(.large) }
                }
                .animation(.easeOut(duration: 0.2), value: store.pageReady)
                #if os(macOS)
                .ignoresSafeArea(edges: [.top, .bottom])
                .overlay {
                    MacTitleBarOverlay(
                        showStrip: hideToolbarBackground,
                        sectionTitle: (reduceTransparency || voiceOverEnabled) ? "" : store.pinnedSectionTitle,
                        pageTextLeft: store.pageTextLeft,
                        textZoom: store.textZoom,
                        chapterTitle: store.currentTitle,
                        chapterSubtitle: store.currentSubtitle,
                        appearance: store.appearance,
                        barQuiet: barQuiet,
                        sidebarHidden: columnVisibility == .detailOnly,
                        onMetrics: { barH, viewH in
                            store.updateBarMetrics(barHeight: barH, viewHeight: viewH)
                        }
                    )
                    .ignoresSafeArea(edges: [.top, .bottom])
                }
                .navigationTitle(store.currentTitle)
                .navigationSubtitle(store.currentSubtitle)
                .modifier(MacToolbarFade(hideBackground: hideToolbarBackground))
                #else
                .ignoresSafeArea(edges: [.bottom])
                .navigationTitle(store.currentTitle)
                .navigationBarTitleDisplayMode(.inline)
                #endif
                .toolbar { ReaderToolbar(store: store, quiet: barQuiet) }
        }
        .searchable(text: $query, placement: .sidebar, prompt: "Search commands and topics")
        #if os(macOS)
        // preferredColorScheme(nil) does not hand a Mac window back to the system appearance,
        // so "System" would stay stuck on the last forced mode. Set the app's appearance instead.
        .onChange(of: store.appearance, initial: true) { _, mode in
            NSApp.appearance = switch mode {
            case .system: nil
            case .light: NSAppearance(named: .aqua)
            case .dark: NSAppearance(named: .darkAqua)
            }
        }
        .frame(minWidth: 760, minHeight: 480)
        #else
        .preferredColorScheme(store.colorScheme)
        #endif
        .task { store.start() }
    }
}

/// Parts and chapters with progress, or search results while there is a query.
private struct Sidebar: View {
    @Environment(BookStore.self) private var store
    let query: String

    var body: some View {
        let selection = Binding<String?>(
            get: { store.selectedRow },
            set: { if let r = $0 { store.select(r) } }
        )
        let searching = !query.trimmingCharacters(in: .whitespaces).isEmpty
        let hits = searching ? store.search.search(query) : []
        List(selection: selection) {
            if searching {
                results(hits)
            } else {
                contents
            }
        }
        // Also on the iPhone: only the sidebar style lets sections open and close.
        .listStyle(.sidebar)
        .overlay {
            if searching && hits.isEmpty {
                ContentUnavailableView.search(text: query)
            }
        }
    }

    @ViewBuilder private var contents: some View {
        let total = store.overallProgress
        SwiftUI.Section {
            VStack(alignment: .leading, spacing: 6) {
                ProgressView(value: total.fraction)
                Text("\(total.done) of \(total.total) practice items done")
                    .font(.caption)
                    .foregroundStyle(.secondary)
            }
            .padding(.vertical, 4)
            .selectionDisabled()
        }
        ForEach(store.toc.parts) { part in
            let rows = store.toc.rows(in: part)
            let pages = store.toc.special.filter { store.toc.homePart(of: $0.id) == part.id }
            let isOpen = Binding<Bool>(
                get: { store.openParts.contains(part.id) },
                set: { store.setPart(part.id, open: $0) }
            )
            if !rows.isEmpty || !pages.isEmpty {
                SwiftUI.Section(isExpanded: isOpen) {
                    ForEach(rows) { row in
                        let c = row.chapter
                        if let heading = row.heading {
                            Text(heading)
                                .font(.caption.weight(.semibold))
                                .foregroundStyle(.secondary)
                                .accessibilityAddTraits(.isHeader)
                                .selectionDisabled()
                        }
                        ChapterRow(chapter: c, progress: store.progress(for: c)).tag(row.id)
                        // The open chapter shows its sections underneath its home row.
                        if !row.isListing && c.id == store.currentPage {
                            ForEach(c.sections) { s in
                                SectionRow(section: s).tag("\(c.id)/\(s.id)")
                            }
                        }
                    }
                    ForEach(pages) { p in
                        Label(p.title, systemImage: icon(for: p.id)).tag(p.id)
                    }
                } header: {
                    Button {
                        store.setPart(part.id, open: !isOpen.wrappedValue)
                    } label: {
                        Text(part.title)
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .contentShape(Rectangle())
                    }
                    .buttonStyle(.plain)
                    .accessibilityValue(isOpen.wrappedValue ? "Expanded" : "Collapsed")
                }
            }
        }
    }

    @ViewBuilder private func results(_ hits: [SearchHit]) -> some View {
        ForEach(hits) { hit in
            VStack(alignment: .leading, spacing: 2) {
                Label {
                    Text(hit.title).font(hit.kind == .command ? .body.monospaced() : .body)
                } icon: {
                    Image(systemName: icon(for: hit.kind))
                }
                Text(hit.detail)
                    .font(.caption)
                    .foregroundStyle(.secondary)
                    .lineLimit(1)
            }
            .tag(hit.route)
        }
    }

    private func icon(for kind: SearchHit.Kind) -> String {
        switch kind {
        case .chapter: return "book"
        case .page: return "square.grid.2x2"
        case .section: return "number"
        case .command: return "terminal"
        }
    }

    private func icon(for page: String) -> String {
        switch page {
        case "paths": return "point.topleft.down.to.point.bottomright.curvepath"
        case "atlas": return "terminal"
        case "practice": return "checklist"
        case "glossary": return "character.book.closed"
        case "values": return "slider.horizontal.3"
        default: return "doc"
        }
    }
}

private struct ChapterRow: View {
    let chapter: Chapter
    let progress: ItemProgress
    @ScaledMetric(relativeTo: .caption) private var numberWidth: CGFloat = RowMetrics.number

    var body: some View {
        HStack(spacing: RowMetrics.gap) {
            Text(chapter.numberLabel)
                .font(.caption.monospacedDigit())
                .foregroundStyle(.secondary)
                .frame(width: numberWidth, alignment: .trailing)
            Text(chapter.plainTitle)
                .lineLimit(2)
            Spacer(minLength: 4)
            ProgressMark(progress: progress)
        }
        .accessibilityElement(children: .combine)
        .accessibilityValue(progress.total == 0 ? "" : "\(progress.done) of \(progress.total) done")
    }
}

/// Chapter rows put the number in a fixed column; section rows indent to the title after it.
private enum RowMetrics {
    static let number: CGFloat = 28
    static let gap: CGFloat = 10
}

/// A section of the open chapter, indented under the chapter's title.
private struct SectionRow: View {
    let section: ChapterSection
    // Scales with the same text style as the chapter number, so the indent stays aligned.
    @ScaledMetric(relativeTo: .caption) private var numberWidth: CGFloat = RowMetrics.number

    var body: some View {
        Text(section.plainText)
            .font(.callout)
            .foregroundStyle(.secondary)
            .lineLimit(2)
            .padding(.leading, numberWidth + RowMetrics.gap)
    }
}

/// A check mark when a chapter is finished, a small ring while it is in progress.
private struct ProgressMark: View {
    let progress: ItemProgress

    /// Ring and check share one footprint so titles and marks line up down the list.
    @ScaledMetric(relativeTo: .body) private var size: CGFloat = 15

    var body: some View {
        if progress.isComplete {
            Image(systemName: "checkmark.circle.fill")
                .resizable()
                .scaledToFit()
                .foregroundStyle(.green)
                .frame(width: size, height: size)
        } else if progress.done > 0 {
            ZStack {
                Circle().stroke(.secondary.opacity(0.3), lineWidth: 2)
                Circle().trim(from: 0, to: progress.fraction)
                    .stroke(Color.accentColor, style: StrokeStyle(lineWidth: 2, lineCap: .round))
                    .rotationEffect(.degrees(-90))
            }
            .padding(1)
            .frame(width: size, height: size)
        }
    }
}

/// Back/forward, the current chapter's sections, and appearance.
private struct ReaderToolbar: ToolbarContent {
    let store: BookStore
    let quiet: Bool

    var body: some ToolbarContent {
        ToolbarItemGroup(placement: .navigation) {
            if !quiet {
                Button { store.web.goBack() } label: { Label("Back", systemImage: "chevron.backward") }
                    .disabled(!store.canGoBack)
                    .help("Back")
                Button { store.web.goForward() } label: { Label("Forward", systemImage: "chevron.forward") }
                    .disabled(!store.canGoForward)
                    .help("Forward")
            }
        }
        ToolbarItemGroup(placement: .primaryAction) {
            if !quiet {
                if let chapter = store.currentChapter, !chapter.sections.isEmpty {
                    Menu {
                        Button("Top of Chapter") { store.open(chapter.id) }
                        Divider()
                        ForEach(chapter.sections) { s in
                            Button(s.plainText) { store.open("\(chapter.id)/\(s.id)") }
                        }
                    } label: {
                        Label("Sections", systemImage: "list.bullet")
                    }
                    .help("Jump to a section")
                }
                Menu {
                    Picker("Appearance", selection: Binding(get: { store.appearance }, set: { store.appearance = $0 })) {
                        ForEach(BookStore.Appearance.allCases) { Text($0.label).tag($0) }
                    }
                    SwiftUI.Section("Text Size (\(Int((store.textZoom * 100).rounded()))%)") {
                        Button { store.zoomIn() } label: { Label("Larger", systemImage: "textformat.size.larger") }
                            .disabled(!store.canZoomIn)
                        Button { store.zoomOut() } label: { Label("Smaller", systemImage: "textformat.size.smaller") }
                            .disabled(!store.canZoomOut)
                        Button("Actual Size") { store.resetZoom() }
                            .disabled(store.textZoom == 1)
                    }
                } label: {
                    Label("Appearance", systemImage: "textformat.size")
                }
                .help("Appearance and text size")
            }
        }
    }
}

#if os(macOS)
private struct MacToolbarFade: ViewModifier {
    let hideBackground: Bool

    func body(content: Content) -> some View {
        if #available(macOS 15.0, *) {
            content.toolbarBackgroundVisibility(hideBackground ? .hidden : .automatic, for: .windowToolbar)
        } else {
            content.toolbarBackground(hideBackground ? .hidden : .automatic, for: .windowToolbar)
        }
    }
}

/// Draws the page-coloured strip behind the transparent Mac title bar (B1) and the pinned section
/// heading on that strip (B2). Never intercepts pointer input and is hidden from VoiceOver.
private struct MacTitleBarOverlay: View {
    let showStrip: Bool
    let sectionTitle: String
    let pageTextLeft: Double
    let textZoom: Double
    let chapterTitle: String
    let chapterSubtitle: String
    let appearance: BookStore.Appearance
    let barQuiet: Bool
    let sidebarHidden: Bool
    let onMetrics: (_ barHeight: Double, _ viewHeight: Double) -> Void

    @Environment(\.colorScheme) private var colorScheme
    @State private var barHeight: CGFloat = 52
    @State private var detailOriginX: CGFloat = 290

    private static let fadeHeight: CGFloat = 12
    private static let minTitleWidth: CGFloat = 120
    private static let titleGap: CGFloat = 24

    private var isDark: Bool {
        switch appearance {
        case .light: return false
        case .dark: return true
        case .system: return colorScheme == .dark
        }
    }

    private var pageBackground: Color {
        isDark
            ? Color(red: 9.0 / 255.0, green: 9.0 / 255.0, blue: 11.0 / 255.0)
            : Color(red: 250.0 / 255.0, green: 250.0 / 255.0, blue: 250.0 / 255.0)
    }

    private var pageForeground: Color {
        isDark
            ? Color(red: 236.0 / 255.0, green: 236.0 / 255.0, blue: 238.0 / 255.0)
            : Color(red: 24.0 / 255.0, green: 24.0 / 255.0, blue: 27.0 / 255.0)
    }

    private var effectiveSidebarHidden: Bool {
        sidebarHidden || detailOriginX < 40
    }

    private func titleBarTextWidth() -> CGFloat {
        let titleFont = NSFont.titleBarFont(ofSize: 0)
        let subtitleFont = NSFont.systemFont(ofSize: max(11, titleFont.pointSize - 2), weight: .regular)
        let titleW = (chapterTitle as NSString).size(withAttributes: [.font: titleFont]).width
        let subW = (chapterSubtitle as NSString).size(withAttributes: [.font: subtitleFont]).width
        return ceil(max(titleW, subW))
    }

    private func pinnedLayout(detailWidth: CGFloat) -> (left: CGFloat, width: CGFloat)? {
        guard showStrip, !sectionTitle.isEmpty else { return nil }
        let leadingChrome: CGFloat = effectiveSidebarHidden
            ? (barQuiet ? 140 : 224)
            : (barQuiet ? 20 : 104)
        let chapterEnd = leadingChrome + titleBarTextWidth()
        let alignedLeft = CGFloat(pageTextLeft) * CGFloat(textZoom)
        let left = max(alignedLeft, chapterEnd + Self.titleGap)
        let trailingReserve: CGFloat = barQuiet ? 20 : 140
        let available = detailWidth - trailingReserve - left
        guard available >= Self.minTitleWidth else { return nil }
        return (left, available)
    }

    var body: some View {
        GeometryReader { proxy in
            ZStack(alignment: .topLeading) {
                MacTitleBarMetricsView { bh, originX, viewH in
                    if abs(barHeight - bh) >= 0.5 { barHeight = bh }
                    if abs(detailOriginX - originX) >= 0.5 { detailOriginX = originX }
                    onMetrics(Double(bh), Double(viewH))
                }
                if showStrip {
                    VStack(spacing: 0) {
                        pageBackground
                            .frame(height: barHeight)
                        LinearGradient(
                            colors: [pageBackground, pageBackground.opacity(0)],
                            startPoint: .top,
                            endPoint: .bottom
                        )
                        .frame(height: Self.fadeHeight)
                    }
                    .frame(width: proxy.size.width, alignment: .top)

                    if let layout = pinnedLayout(detailWidth: proxy.size.width) {
                        Text(sectionTitle)
                            .font(.system(size: 21, weight: .semibold))
                            .foregroundStyle(pageForeground)
                            .lineLimit(1)
                            .truncationMode(.tail)
                            .frame(width: layout.width, height: barHeight, alignment: .leading)
                            .offset(x: layout.left)
                    }
                }
            }
            .frame(width: proxy.size.width, height: proxy.size.height, alignment: .topLeading)
        }
        .allowsHitTesting(false)
        .accessibilityHidden(true)
    }
}

/// Measures the live macOS title bar height, detail pane X origin in the window, and detail view height.
private struct MacTitleBarMetricsView: NSViewRepresentable {
    var onChange: (_ barHeight: CGFloat, _ detailOriginX: CGFloat, _ viewHeight: CGFloat) -> Void

    func makeNSView(context: Context) -> MetricsNSView {
        let view = MetricsNSView()
        view.onChange = onChange
        return view
    }

    func updateNSView(_ nsView: MetricsNSView, context: Context) {
        nsView.onChange = onChange
        nsView.report()
    }

    final class MetricsNSView: NSView {
        var onChange: ((CGFloat, CGFloat, CGFloat) -> Void)?
        private var last: (CGFloat, CGFloat, CGFloat) = (0, 0, 0)

        override func hitTest(_ point: NSPoint) -> NSView? { nil }

        override func viewWillMove(toWindow newWindow: NSWindow?) {
            super.viewWillMove(toWindow: newWindow)
            if newWindow == nil {
                NotificationCenter.default.removeObserver(self, name: NSWindow.didResizeNotification, object: nil)
            }
        }

        override func viewDidMoveToWindow() {
            super.viewDidMoveToWindow()
            NotificationCenter.default.removeObserver(self, name: NSWindow.didResizeNotification, object: nil)
            if let win = window {
                NotificationCenter.default.addObserver(
                    self,
                    selector: #selector(windowDidResize(_:)),
                    name: NSWindow.didResizeNotification,
                    object: win
                )
            }
            report()
        }

        override func layout() {
            super.layout()
            report()
        }

        @objc private func windowDidResize(_ note: Notification) {
            report()
        }

        func report() {
            guard let win = window else { return }
            let barH = max(38, win.frame.height - win.contentLayoutRect.height)
            let originX = convert(NSPoint.zero, to: nil).x
            let viewH = bounds.height
            let next = (barH.rounded(), originX.rounded(), viewH.rounded())
            guard next != last else { return }
            last = next
            DispatchQueue.main.async { [weak self] in
                guard let self else { return }
                self.onChange?(next.0, next.1, next.2)
            }
        }
    }
}
#endif
