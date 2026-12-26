import XCTest
@testable import CodexCore

final class CodexCoreTests: XCTestCase {
    /// The real table of contents the build writes; the app bundles this same file.
    static let tocURL = URL(fileURLWithPath: #filePath)
        .deletingLastPathComponent() // CodexCoreTests
        .deletingLastPathComponent() // Tests
        .deletingLastPathComponent() // apple
        .deletingLastPathComponent() // repo root
        .appendingPathComponent("dist/toc.json")

    func loadTOC() throws -> TOC { try TOC.load(from: Self.tocURL) }

    func testTOCDecodes() throws {
        let toc = try loadTOC()
        XCTAssertEqual(toc.parts.first?.id, "start")
        XCTAssertEqual(toc.parts.count, 18)
        XCTAssertGreaterThanOrEqual(toc.chapters.count, 190)
        XCTAssertEqual(Set(toc.chapters.map(\.id)).count, toc.chapters.count, "chapter ids are unique")
        XCTAssertEqual(toc.chapters.first?.id, "welcome")
        XCTAssertEqual(toc.chapters.map(\.num), Array(0..<toc.chapters.count))
        for c in toc.chapters {
            XCTAssertNotNil(toc.parts.first { $0.id == c.part }, "chapter \(c.id) has a known part")
        }
        XCTAssertNotNil(toc.specialPage(id: "atlas"))
        XCTAssertEqual(toc.chapter(id: "wifi")?.section, "Wi-Fi")
        let radio = try XCTUnwrap(toc.chapter(id: "rf-physics")).num
        XCTAssertEqual(toc.chapter(id: "defend")?.num, radio - 1, "Wireless and Radio follows Defensive Security")
        XCTAssertEqual(toc.chapter(id: "hack-rules")?.num, radio + 14)
        XCTAssertEqual(toc.chapter(id: "crypto")?.section, "Foundations")
        XCTAssertEqual(toc.chapter(id: "rf-capstone")?.part, "rf")
        XCTAssertEqual(toc.chapter(id: "itp-intro")?.part, "field")
        XCTAssertNil(try XCTUnwrap(toc.chapter(id: "itp-intro")).section)
        XCTAssertNil(try XCTUnwrap(toc.chapter(id: "welcome")).section)
        XCTAssertGreaterThan(toc.chapters.reduce(0) { $0 + $1.items.count }, 0)
    }

    func testSecondListingDecodes() throws {
        let toc = try loadTOC()
        XCTAssertEqual(toc.chapter(id: "wifi")?.part, "rf")
        XCTAssertEqual(toc.chapter(id: "wifi")?.also, Listing(part: "net", group: "Wireless (after Cryptography)"))
        XCTAssertNil(try XCTUnwrap(toc.chapter(id: "welcome")).also)
        let listed = toc.chapters.filter { $0.also != nil }
        XCTAssertEqual(listed.count, 35)
        for c in listed {
            XCTAssertNotEqual(c.also?.part, c.part, "chapter \(c.id) is listed in its own part")
            XCTAssertNotNil(toc.parts.first { $0.id == c.also?.part }, "chapter \(c.id) is listed in a known part")
        }
    }

    func testOldRoutesLeadToTheNewPlace() throws {
        var toc = try loadTOC()
        XCTAssertNotNil(toc.redirects)
        toc.redirects = ["old": "ssh", "old/part": "dns/practice", "dns/moved": "ssh/practice"]
        XCTAssertEqual(toc.resolve("old"), "ssh")
        XCTAssertEqual(toc.resolve("old/practice"), "ssh/practice")
        XCTAssertEqual(toc.resolve("old/part"), "dns/practice")
        XCTAssertEqual(toc.resolve("dns/moved"), "ssh/practice")
        XCTAssertEqual(toc.resolve("dns/practice"), "dns/practice")
        XCTAssertEqual(toc.resolve("atlas"), "atlas")
        toc.redirects = nil
        XCTAssertEqual(toc.resolve("old/part"), "old/part")
    }

    func testRowsOfAPartListOwnChaptersThenTheListedOnes() throws {
        let toc = try loadTOC()
        let net = try XCTUnwrap(toc.parts.first { $0.id == "net" })
        let rows = toc.rows(in: net)
        let own = toc.chapters(in: net)
        XCTAssertEqual(rows.prefix(own.count).map(\.chapter), own)
        XCTAssertFalse(rows.prefix(own.count).contains { $0.isListing })
        let listed = Array(rows.dropFirst(own.count))
        XCTAssertEqual(listed.map(\.chapter.id), ["wifi", "ble", "lowpower", "lora", "itp-pcap", "itp-tunnels", "pr-dns", "capstone"])
        XCTAssertTrue(listed.allSatisfy { $0.isListing })
        XCTAssertEqual(listed.map(\.heading), ["Wireless (after Cryptography)", nil, nil, nil, "Projects", nil, nil, nil])
    }

    func testSidebarTagsAreUniqueAndEveryChapterHasOneHomeRow() throws {
        let toc = try loadTOC()
        let rows = toc.parts.flatMap { toc.rows(in: $0) }
        XCTAssertEqual(Set(rows.map(\.id)).count, rows.count)
        XCTAssertEqual(toc.chapters.count, 193)
        XCTAssertEqual(rows.filter { !$0.isListing }.map(\.chapter.id), toc.chapters.map(\.id))
        XCTAssertEqual(rows.filter(\.isListing).count, 35)
        for row in rows {
            XCTAssertEqual(SidebarRow.listedChapter(tag: row.id), row.isListing ? row.chapter.id : nil)
        }
    }

    func testHomePart() throws {
        let toc = try loadTOC()
        XCTAssertEqual(toc.homePart(of: "wifi"), "rf")
        XCTAssertEqual(toc.homePart(of: "atlas"), "ref")
        XCTAssertEqual(toc.homePart(of: "paths"), "start")
        XCTAssertNil(toc.homePart(of: "missing"))
    }

    func testSearchFindsCommandFirst() throws {
        let toc = try loadTOC()
        let hits = BookSearch(toc: toc).search("grep")
        XCTAssertEqual(hits.first?.kind, .command)
        XCTAssertEqual(hits.first?.title, "grep")
        XCTAssertTrue(hits.first?.route.contains("/cmd-") ?? false)
    }

    func testSearchFindsChapterAndSections() throws {
        let toc = try loadTOC()
        let hits = BookSearch(toc: toc).search("dns")
        XCTAssertTrue(hits.contains { $0.kind == .chapter && $0.chapterID == "dns" })
        XCTAssertTrue(hits.contains { $0.kind == .section && $0.chapterID == "dns" })
        XCTAssertTrue(BookSearch(toc: toc).search("   ").isEmpty)
        XCTAssertTrue(BookSearch(toc: toc).search("atlas").contains { $0.kind == .page && $0.route == "atlas" })
    }

    func testStateRoundTripKeepsValues() throws {
        let json = #"{"vals":{"host":"my.example"},"done":{"a":1,"b":false,"c":3,"d":0.5},"theme":"dark","last":"dns"}"#
        let s = BookState.decode(Data(json.utf8))
        XCTAssertEqual(s.theme, "dark")
        XCTAssertEqual(s.last, "dns")
        XCTAssertTrue(s.isDone("a"))
        XCTAssertFalse(s.isDone("b"))
        XCTAssertTrue(s.isDone("c"))
        XCTAssertFalse(s.isDone("missing"))
        let again = BookState.decode(s.encoded())
        XCTAssertEqual(again, s)
        let text = String(decoding: s.encoded(), as: UTF8.self)
        XCTAssertTrue(text.contains(#""a":1"#), text)
        XCTAssertTrue(text.contains(#""b":false"#), text)
    }

    func testSearchFindsContentsAndLastChapter() throws {
        let toc = try loadTOC()
        let search = BookSearch(toc: toc)
        let contents = search.search("Contents").first
        XCTAssertEqual(contents?.kind, .page)
        XCTAssertEqual(contents?.route, "contents")
        let last = try XCTUnwrap(toc.chapters.last)
        XCTAssertGreaterThanOrEqual(toc.chapters.count, 101, "the last number has three digits")
        XCTAssertEqual(last.numberLabel, String(toc.chapters.count - 1), "three digits are shown in full")
        XCTAssertEqual(toc.chapters.first?.numberLabel, "00", "short numbers get a zero in front")
        XCTAssertTrue(search.search(last.plainTitle).contains { $0.kind == .chapter && $0.route == last.id })
    }

    func testStateKeepsCompletedDates() throws {
        let json = #"{"done":{"ex-1":1},"completed":{"ex-1":"2024-05-10","ex-2":"2024-05-11"}}"#
        let s = BookState.decode(Data(json.utf8))
        let fields = try JSONDecoder().decode([String: JSONValue].self, from: s.encoded())
        XCTAssertEqual(fields["completed"], .object(["ex-1": .string("2024-05-10"), "ex-2": .string("2024-05-11")]))
        let again = BookState.decode(s.encoded())
        XCTAssertEqual(fields["completed"], try XCTUnwrap(JSONDecoder().decode([String: JSONValue].self, from: again.encoded())["completed"]))
    }

    func testOldDoneSaveDoesNotInventACompletionDate() throws {
        let json = #"{"done":{"ex-1":1},"theme":"dark","last":"dns"}"#
        let s = BookState.decode(Data(json.utf8))
        XCTAssertTrue(s.isDone("ex-1"))
        let fields = try JSONDecoder().decode([String: JSONValue].self, from: s.encoded())
        XCTAssertNil(fields["completed"])
    }

    func testOldSaveWithoutNotesOrBookmarksOpens() throws {
        let json = #"{"done":{"ex-1":1},"theme":"dark","last":"dns"}"#
        let s = BookState.decode(Data(json.utf8))
        XCTAssertTrue(s.isDone("ex-1"))
        XCTAssertEqual(s.last, "dns")
        let fields = try JSONDecoder().decode([String: JSONValue].self, from: s.encoded())
        XCTAssertNil(fields["notes"])
        XCTAssertNil(fields["bookmarks"])
    }

    func testStateKeepsNotesAndBookmarks() throws {
        let json = #"{"done":{"ex-1":1},"notes":{"dns":{"text":"Read the resolver twice.","updated":"2026-03-01"}},"bookmarks":[{"href":"dns/practice","title":"Practice"}]}"#
        let s = BookState.decode(Data(json.utf8))
        let fields = try JSONDecoder().decode([String: JSONValue].self, from: s.encoded())
        XCTAssertEqual(fields["notes"], .object(["dns": .object(["text": .string("Read the resolver twice."), "updated": .string("2026-03-01")])]))
        XCTAssertEqual(fields["bookmarks"], .array([.object(["href": .string("dns/practice"), "title": .string("Practice")])]))
        let again = BookState.decode(s.encoded())
        let againFields = try JSONDecoder().decode([String: JSONValue].self, from: again.encoded())
        XCTAssertEqual(againFields["notes"], fields["notes"])
        XCTAssertEqual(againFields["bookmarks"], fields["bookmarks"])
        XCTAssertTrue(again.isDone("ex-1"))
    }

    func testStateKeepsFormatAndAnUnknownField() throws {
        let json = #"{"done":{"ex-1":1},"format":1,"futureNote":"keep-me"}"#
        let again = BookState.decode(BookState.decode(Data(json.utf8)).encoded())
        let fields = try JSONDecoder().decode([String: JSONValue].self, from: again.encoded())
        XCTAssertEqual(fields["futureNote"], .string("keep-me"))
        XCTAssertEqual(fields["format"], .number(1))
        XCTAssertTrue(again.isDone("ex-1"))
    }

    func testStateKeepsUnknownFieldsWhenThemeChanges() throws {
        let json = #"{"vals":{"host":"my.example"},"theme":"dark","future":{"tabs":["wifi",2,true,null]},"nullable":null,"0":"numeric key"}"#
        var state = BookState.decode(Data(json.utf8))
        state.theme = "light"
        let fields = try JSONDecoder().decode([String: JSONValue].self, from: state.encoded())
        XCTAssertEqual(fields["future"], .object(["tabs": .array([.string("wifi"), .number(2), .bool(true), .null])]))
        XCTAssertEqual(fields["nullable"], JSONValue.null)
        XCTAssertEqual(fields["0"], .string("numeric key"))
        XCTAssertEqual(fields["theme"], .string("light"))
        XCTAssertEqual(fields["vals"], .object(["host": .string("my.example")]))
    }

    func testMergedExerciseKeepsTheOldTick() {
        let json = #"{"done":{"rfdev-layers-ex-ad":1}}"#
        let s = BookState.decode(Data(json.utf8))
        XCTAssertTrue(s.isDone("ble-ex-ad"))
        XCTAssertTrue(s.isDone("rfdev-layers-ex-ad"))
        let already = BookState.decode(Data(#"{"done":{"rfdev-layers-ex-ad":1,"ble-ex-ad":false}}"#.utf8))
        XCTAssertTrue(already.isDone("ble-ex-ad"))
    }

    func testBadStateGivesFreshState() {
        XCTAssertEqual(BookState.decode(Data("not json".utf8)), BookState())
        XCTAssertEqual(BookState.decode(Data("{}".utf8)), BookState())
    }

    func testProgress() {
        let c = Chapter(id: "x", num: 1, title: "X", sub: "", part: "found", section: nil, time: 5, level: "", sections: [], cards: [], items: ["e1", "e2", "p#0"])
        var s = BookState()
        XCTAssertEqual(s.progress(for: c), ItemProgress(done: 0, total: 3))
        s.done["e1"] = .number(1)
        s.done["p#0"] = .bool(true)
        s.done["e2"] = .bool(false)
        XCTAssertEqual(s.progress(for: c).done, 2)
        XCTAssertFalse(s.progress(for: c).isComplete)
        s.done["e2"] = .number(1)
        XCTAssertTrue(s.progress(for: c).isComplete)
    }

    func testInlinePlain() {
        XCTAssertEqual(Inline.plain("Use `ls` and **ssh** to {{host}}"), "Use ls and ssh to host")
    }
}
