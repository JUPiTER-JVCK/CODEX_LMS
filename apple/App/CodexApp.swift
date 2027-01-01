import SwiftUI

@main
struct CodexApp: App {
    @State private var store: BookStore?

    var body: some Scene {
        WindowGroup {
            Group {
                if let store {
                    ContentView()
                        .environment(store)
                } else {
                    ProgressView()
                }
            }
            .onAppear {
                // Creating WebKit before UIApplication finishes launching can crash on the first tap.
                if store == nil { store = BookStore() }
            }
        }
        #if os(macOS)
        .defaultSize(width: 1240, height: 820)
        #endif
        .commands {
            CommandGroup(after: .toolbar) {
                Button("Reload Page") { store?.web.reload() }
                    .keyboardShortcut("r", modifiers: .command)
                    .disabled(store == nil)
                Divider()
                Button("Actual Size") { store?.resetZoom() }
                    .keyboardShortcut("0", modifiers: .command)
                    .disabled((store?.textZoom ?? 1) == 1)
                Button("Zoom In") { store?.zoomIn() }
                    .keyboardShortcut("+", modifiers: .command)
                    .disabled(store?.canZoomIn != true)
                Button("Zoom Out") { store?.zoomOut() }
                    .keyboardShortcut("-", modifiers: .command)
                    .disabled(store?.canZoomOut != true)
            }
            CommandMenu("Go") {
                Button("Back") { store?.web.goBack() }
                    .keyboardShortcut("[", modifiers: .command)
                    .disabled(store?.canGoBack != true)
                Button("Forward") { store?.web.goForward() }
                    .keyboardShortcut("]", modifiers: .command)
                    .disabled(store?.canGoForward != true)
                Divider()
                Group {
                    Button("Welcome") { store?.open("welcome") }
                    Button("Contents") { store?.open("contents") }
                    Button("Command Atlas") { store?.open("atlas") }
                        .keyboardShortcut("1", modifiers: [.command, .shift])
                    Button("Practice Hub") { store?.open("practice") }
                        .keyboardShortcut("2", modifiers: [.command, .shift])
                    Button("Glossary") { store?.open("glossary") }
                    Button("My Values") { store?.open("values") }
                }
                .disabled(store == nil)
            }
        }
    }
}
