import XCTest

/// Real touches through the system, plus the App Store screenshots.
final class TouchTests: XCTestCase {
    private let app = XCUIApplication()
    override func setUp() { continueAfterFailure = false }

    private func open(_ q: String) { app.launchEnvironment["DM_QUERY"] = q; app.launch() }
    private func fields() -> [String] { app.descendants(matching: .any)["state"].label.components(separatedBy: "|") }
    private func wait(_ s: Double, _ what: String, _ f: ([String]) -> Bool) {
        let end = Date().addingTimeInterval(s)
        while Date() < end { if f(fields()) { return }; usleep(300_000) }
        XCTFail("timed out: \(what), state \(fields())")
    }
    private func shot(_ n: String) { let a = XCTAttachment(screenshot: XCUIScreen.main.screenshot()); a.name = n; a.lifetime = .keepAlways; add(a) }
    private func at(_ x: Double, _ y: Double) -> XCUICoordinate { app.coordinate(withNormalizedOffset: CGVector(dx: x, dy: y)) }

    func test1_TouchStartSteerPauseAndRecordAfterRelaunch() {
        open("seed=5&lang=tr&tier=0")
        wait(150, "title") { $0[0] == "title" }
        at(0.5, 0.75).tap()
        wait(20, "run") { $0[0] == "run" }
        at(0.35, 0.75).press(forDuration: 0.05, thenDragTo: at(0.85, 0.75))
        wait(10, "steered right") { $0.count > 2 && (Double($0[2]) ?? 0) > 0.4 }
        XCUIDevice.shared.press(.home)
        sleep(2)
        app.activate()
        wait(10, "paused after coming back") { $0[0] == "pause" }
        at(0.5, 0.75).tap()
        wait(10, "resumed") { $0[0] == "run" }
        wait(400, "melts when nobody steers") { $0[0] == "end" }
        shot("end-lose")
        app.terminate()
        open("seed=5&lang=tr&tier=0")
        wait(150, "title again") { $0[0] == "title" }
        XCTAssertFalse(app.staticTexts["En iyi: henüz yok"].exists, "the record must survive a relaunch")
    }

    func test2_FallbackWithoutHDR() {
        open("seed=5&lang=en&tier=0&ldr=1&nomsaa=1")
        wait(150, "title") { $0[0] == "title" }
        at(0.5, 0.75).tap()
        wait(20, "run") { $0[0] == "run" }
        shot("fallback")
    }

    private func store(_ lang: String) {
        open("seed=5&lang=\(lang)&bot=0&tier=3")
        wait(150, "title") { $0[0] == "title" }
        sleep(2); shot("\(lang)-1-title")
        at(0.5, 0.75).tap()
        for (i, d) in [60.0, 142, 214, 376].enumerated() {
            wait(400, "distance \(d)") { $0.count > 1 && (Double($0[1]) ?? 0) >= d }
            shot("\(lang)-\(i + 2)-run")
        }
        wait(120, "end") { $0[0] == "end" }
        sleep(4); shot("\(lang)-6-win")
    }
    func test3_StoreShotsTR() { store("tr") }
    func test4_StoreShotsEN() { store("en") }
}
