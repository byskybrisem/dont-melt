import StoreKitTest
import XCTest

/// Real touches through the system, plus the App Store screenshots.
final class TouchTests: XCTestCase {
    private let app = XCUIApplication()
    override func setUp() { continueAfterFailure = false }

    private func open(_ q: String) { app.launchEnvironment["DM_QUERY"] = q; app.launch() }
    /// mode | distance | x | ice | sim state | hits | screen | runs | crystals
    private func fields() -> [String] { app.descendants(matching: .any)["state"].label.components(separatedBy: "|") }
    private func wait(_ s: Double, _ what: String, _ f: ([String]) -> Bool) {
        let end = Date().addingTimeInterval(s)
        while Date() < end { if f(fields()) { return }; usleep(300_000) }
        XCTFail("timed out: \(what), state \(fields())")
    }
    private func shot(_ n: String) { let a = XCTAttachment(screenshot: XCUIScreen.main.screenshot()); a.name = n; a.lifetime = .keepAlways; add(a) }
    private func at(_ x: Double, _ y: Double) -> XCUICoordinate { app.coordinate(withNormalizedOffset: CGVector(dx: x, dy: y)) }
    private func press(_ label: String) {
        let b = app.webViews.buttons.matching(NSPredicate(format: "label BEGINSWITH %@", label)).firstMatch
        XCTAssertTrue(b.waitForExistence(timeout: 20), "button \(label)")
        b.tap()
    }

    func test1_FirstLaunchIntroThenPlayPauseAndProgressAfterRelaunch() {
        open("fresh=1&lang=tr&tier=0")
        wait(150, "intro") { $0[0] == "intro" }
        usleep(1_500_000); shot("intro-1")
        press("Geç")
        wait(30, "home") { $0[0] == "home" }
        press("Oyna")
        wait(20, "run") { $0[0] == "run" }
        shot("first-run")
        at(0.35, 0.75).press(forDuration: 0.05, thenDragTo: at(0.85, 0.75))
        wait(10, "steered right") { $0.count > 2 && (Double($0[2]) ?? 0) > 0.4 }
        XCUIDevice.shared.press(.home)
        sleep(2)
        app.activate()
        wait(10, "paused after coming back") { $0[0] == "pause" }
        shot("pause")
        press("Devam et")
        wait(10, "resumed") { $0[0] == "run" }
        wait(400, "ends when nobody steers") { $0[0] == "end" }
        sleep(2); shot("end")
        app.terminate()
        open("lang=tr&tier=0")
        wait(150, "home again, without the intro") { $0[0] == "home" }
        XCTAssertEqual(fields()[7], "1", "the finished run must survive a relaunch")
    }

    func test2_FallbackWithoutHDR() {
        open("skip=1&play=3&lang=en&tier=0&ldr=1&nomsaa=1")
        wait(150, "home") { $0[0] == "home" }
        press("Play")
        wait(20, "run") { $0[0] == "run" }
        shot("fallback")
    }

    /// The shop with real touches and Xcode's test store; also the picture App Review asks for with each product.
    func test5_ShopByTouch() throws {
        let s = try SKTestSession(contentsOf: XCTUnwrap(Bundle(for: TouchTests.self).url(forResource: "DontMelt", withExtension: "storekit")))
        s.resetToDefaultState(); s.disableDialogs = true; s.clearTransactions()
        open("fresh=1&skip=1&done=12&lang=tr&tier=1")
        wait(150, "home") { $0[0] == "home" }
        press("Kristal 0"); wait(10, "shop") { $0[6] == "shop" }
        let b = app.webViews.buttons.matching(NSPredicate(format: "label CONTAINS '39,99'")).firstMatch
        XCTAssertTrue(b.waitForExistence(timeout: 30), "price from the store")
        sleep(1); shot("shop-tr")
        b.tap()
        wait(30, "500 crystals") { $0[8] == "500" }
        sleep(1); shot("shop-bought")
        app.terminate()
        open("skip=1&done=12&lang=en&tier=1")
        wait(150, "home") { $0[0] == "home" }
        XCTAssertEqual(fields()[8], "500", "bought crystals must survive a relaunch, and only once")
        press("Crystals 500"); wait(10, "shop") { $0[6] == "shop" }
        sleep(2); shot("shop-en")
        s.clearTransactions()
    }

    private func store(_ lang: String, _ play: String) {
        open("skip=1&done=40&cube=cherry&lang=\(lang)&bot=0&tier=3&play=33")
        wait(150, "home") { $0[0] == "home" }
        sleep(3); shot("\(lang)-1-home")
        press(lang == "tr" ? "Küpler" : "Cubes"); wait(10, "cubes") { $0[6] == "cubes" }
        sleep(2); shot("\(lang)-2-cubes")
        press(lang == "tr" ? "Geri" : "Back"); wait(10, "home") { $0[6] == "home" }
        press(play)
        wait(200, "market") { $0.count > 1 && $0[0] == "run" && (Double($0[1]) ?? 0) >= 60 }
        shot("\(lang)-3-market")
        open("skip=1&done=30&cube=duck&lang=\(lang)&bot=0&tier=3&play=25")
        wait(150, "home") { $0[0] == "home" }
        press(play)
        wait(200, "patisserie") { $0.count > 1 && $0[0] == "run" && (Double($0[1]) ?? 0) >= 36 }
        shot("\(lang)-4-patisserie")
        wait(300, "end") { $0[0] == "end" }
        sleep(4); shot("\(lang)-5-win")
    }
    func test3_StoreShotsTR() { store("tr", "Oyna") }
    func test4_StoreShotsEN() { store("en", "Play") }
}
