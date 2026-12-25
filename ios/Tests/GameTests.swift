import WebKit
import XCTest
@testable import DontMelt

/// Hosted in the app: talks to the real page inside the real WKWebView.
@MainActor
final class GameTests: XCTestCase {
    private var game: GameViewController {
        let scene = UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }.first!
        return scene.windows.compactMap { $0.rootViewController as? GameViewController }.first!
    }

    private func js(_ s: String) async throws -> Any? { try await game.webView.evaluateJavaScript("(()=>{\(s)})()") }
    private func state() async throws -> [String: Any] {
        let t = try await js("return globalThis.DM?JSON.stringify(DM.state):'{}'") as? String ?? "{}"
        return try JSONSerialization.jsonObject(with: Data(t.utf8)) as? [String: Any] ?? [:]
    }
    private func until(_ seconds: Double, _ what: String, _ f: () async throws -> Bool) async throws {
        let end = Date().addingTimeInterval(seconds)
        while Date() < end { if try await f() { return }; try await Task.sleep(nanoseconds: 250_000_000) }
        XCTFail("timed out: \(what); state \(try await state()); fatal \(game.fatalMessage ?? "none")")
        throw CancellationError()
    }
    private func act(_ a: String, _ v: String = "") async throws { _ = try await js("DM.act('\(a)',{v:'\(v)'});return 1") }
    private func note(_ name: String, _ text: String) { print("DM-REPORT \(name): \(text)"); let a = XCTAttachment(string: text); a.name = name; a.lifetime = .keepAlways; add(a) }

    func test1_LoadsOfflineWithWebGL() async throws {
        try await until(120, "ready") { self.game.fatalMessage == nil && self.game.readyInfo != nil }
        let s = try await state()
        XCTAssertEqual(s["mode"] as? String, "home")
        XCTAssertEqual(s["native"] as? Bool, true)
        let n = try await js("return performance.getEntriesByType('resource').filter(e=>!e.name.startsWith('dontmelt://')&&!e.name.startsWith('blob:')&&!e.name.startsWith('data:')).length") as? Int
        XCTAssertEqual(n, 0, "nothing may come from the network")
        let e = try await js("const g=DM.view.R.getContext();DM.view.render();return g.getError()") as? Int
        XCTAssertEqual(e, 0, "GL error")
        note("graphics", try await js("const s=DM.state;return JSON.stringify({caps:s.caps,px:s.px,css:[innerWidth,innerHeight],tier:s.tier,stats:s.stats,kitchens:s.kitchens,safeTop:getComputedStyle(document.getElementById('num')).top})") as? String ?? "?")
    }

    func test2_PauseAndResume() async throws {
        try await until(120, "ready") { self.game.readyInfo != nil }
        try await act("play", "next")
        try await until(30, "run") { try await self.state()["mode"] as? String == "run" }
        game.setActive(false)
        try await until(5, "pause") { try await self.state()["mode"] as? String == "pause" }
        let d1 = try await state()["d"] as? Double
        try await Task.sleep(nanoseconds: 1_000_000_000)
        let d2 = try await state()["d"] as? Double
        XCTAssertEqual(d1, d2, "the run must stand still while paused")
        game.setActive(true)
        let m = try await state()["mode"] as? String
        XCTAssertEqual(m, "pause", "coming back waits for the player")
        try await act("resume")
        try await until(5, "resume") { try await self.state()["mode"] as? String == "run" }
    }

    func test3_ThermalLimitLowersQuality() async throws {
        try await until(120, "ready") { self.game.readyInfo != nil }
        _ = try await js("DMApp.limit(3);return 1")
        let t = try await state()["tier"] as? Int ?? 99
        XCTAssertLessThanOrEqual(t, 1)
        _ = try await js("DMApp.limit(0);return 1")
    }

    /// The bot steers along the solver's line; the physics, melting and finish are the shipped ones.
    func test4_FullRunIsSavedAndShared() async throws {
        try await until(120, "ready") { self.game.readyInfo != nil }
        _ = try await js("DM.perf.on=true;return 1")
        if try await state()["mode"] as? String != "run" { try await act("play", "next") }
        let begun = Date()
        try await until(600, "end") { try await self.state()["mode"] as? String == "end" }
        let s = try await state()
        XCTAssertEqual(s["simState"] as? String, "win")
        XCTAssertLessThan(s["t"] as? Double ?? 99, 60)
        XCTAssertNotNil(GameStore().snapshot["save"], "progress kept in UserDefaults")
        let p = try await js("const a=DM.perf.frames.slice(10).sort((x,y)=>x-y);return a.length?[a.length,a[a.length>>1],a[Math.floor(a.length*.95)]].map(v=>v.toFixed(1)).join(' / '):''") as? String ?? ""
        note("run", "game time \(s["t"] ?? "?") s, ice \(s["m"] ?? "?"), wall \(Int(Date().timeIntervalSince(begun))) s, frames / median ms / p95 ms: \(p) (simulator, not a phone)")
        try await act("share")
        try await until(30, "share sheet") { self.game.presentedViewController is UIActivityViewController }
        game.dismiss(animated: false)
        try await act("again")
        try await until(10, "restart") { try await self.state()["mode"] as? String == "run" }
    }

    /// Walks through all five kitchens: each has to load, draw without GL errors, and older ones have to be released.
    func test5_EveryKitchenLoads() async throws {
        try await until(120, "ready") { self.game.readyInfo != nil }
        for n in [8, 16, 24, 32, 40] {
            try await act("play", "\(n)")
            try await until(60, "level \(n)") { let s = try await self.state(); return s["mode"] as? String == "run" && s["id"] as? Int == n && (s["d"] as? Double ?? 0) > 3 }
            let e = try await js("const g=DM.view.R.getContext();DM.view.render();return g.getError()") as? Int
            XCTAssertEqual(e, 0, "GL error in level \(n)")
        }
        let k = try await state()["kitchens"] as? [String] ?? []
        XCTAssertLessThanOrEqual(k.count, 4, "old kitchens are released: \(k)")
        note("kitchens", "loaded at the end: \(k)")
    }

    func testStoreIgnoresUnknownKeys() {
        let d = UserDefaults(suiteName: "dm-test")!
        d.removePersistentDomain(forName: "dm-test")
        let s = GameStore(d)
        s.set("save", json: "{\"v\":1,\"gems\":61}"); s.set("evil", json: "1")
        XCTAssertEqual(s.snapshot, ["save": "{\"v\":1,\"gems\":61}"])
    }

    func testAssetsStayInsideTheBundle() {
        let root = Bundle.main.resourceURL!.appendingPathComponent("Web")
        let h = AssetHandler(root: root)
        XCTAssertNil(h.file(for: URL(string: "dontmelt://app/../../Info.plist")!).flatMap { $0.lastPathComponent == "Info.plist" && !$0.path.hasPrefix(root.standardizedFileURL.path) ? $0 : nil })
        XCTAssertNil(h.file(for: URL(string: "dontmelt://app/%2e%2e/Info.plist")!))
        XCTAssertEqual(h.file(for: URL(string: "dontmelt://app/")!)?.lastPathComponent, "index.html")
        XCTAssertEqual(AssetHandler.mime("js"), "text/javascript")
        XCTAssertTrue(FileManager.default.fileExists(atPath: root.appendingPathComponent("assets/F.webp").path))
    }
}
