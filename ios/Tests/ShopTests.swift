import StoreKit
import StoreKitTest
import XCTest
@testable import DontMelt

/// Purchases against Xcode's test store: real StoreKit calls in the real app, no real money.
@MainActor
final class ShopTests: XCTestCase {
    private var session: SKTestSession!
    private var game: GameViewController {
        let scene = UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }.first!
        return scene.windows.compactMap { $0.rootViewController as? GameViewController }.first!
    }
    private func js(_ s: String) async throws -> Any? { try await game.webView.evaluateJavaScript("(()=>{\(s)})()") }
    private func num(_ s: String) async throws -> Int { try await js("return Number(\(s))") as? Int ?? -1 }
    private func text(_ s: String) async throws -> String { try await js("return String(\(s))") as? String ?? "" }
    private func act(_ a: String, _ v: String = "") async throws { _ = try await js("DM.act('\(a)',{v:'\(v)'});return 1") }
    private func until(_ seconds: Double, _ what: String, _ f: () async throws -> Bool) async throws {
        let end = Date().addingTimeInterval(seconds)
        while Date() < end { if try await f() { return }; try await Task.sleep(nanoseconds: 200_000_000) }
        XCTFail("timed out: \(what); shop \(try await text("JSON.stringify({st:DM.shop.st,busy:DM.shop.busy,note:DM.shop.note,price:DM.shop.price,packs:DM.save.packs,gems:DM.save.gems,tx:DM.save.tx.length})"))")
        throw CancellationError()
    }
    private func unfinished() async -> Int { var n = 0; for await _ in StoreKit.Transaction.unfinished { n += 1 }; return n }

    override func setUp() async throws {
        continueAfterFailure = false
        session = try SKTestSession(contentsOf: XCTUnwrap(Bundle(for: ShopTests.self).url(forResource: "DontMelt", withExtension: "storekit")))
        session.resetToDefaultState()
        session.disableDialogs = true
        session.clearTransactions()
        try await until(120, "game ready") { self.game.readyInfo != nil }
        _ = try await js("Object.assign(DM.save,{packs:[],tx:[],gems:0,cube:'pure',done:12});DM.act('quit');return 1")
        try await until(60, "home") { try await self.text("DM.state.mode") == "home" }
        try await act("reload")
        try await until(30, "products") { try await self.text("DM.shop.st") == "ok" }
        try await act("screen", "shop")
    }
    override func tearDown() async throws { session?.clearTransactions() }

    func test1_FiveProductsWithStorePrices() async throws {
        let n = try await num("Object.keys(DM.shop.price).length")
        XCTAssertEqual(n, 5)
        let t = try await text("document.querySelector('#shop').innerText")
        print("DM-REPORT shop: \(try await text("JSON.stringify(DM.shop.price)"))")
        XCTAssertTrue(t.contains("39"), t)
    }

    func test2_CrystalsCanBeBoughtAgainAndAreFinished() async throws {
        try await act("buy", "g500")
        try await until(20, "500 crystals") { try await self.num("DM.save.gems") == 500 }
        try await until(10, "sheet closed") { try await self.text("DM.shop.busy") == "null" }
        try await act("buy", "g500")
        try await until(20, "1000 crystals") { try await self.num("DM.save.gems") == 1000 }
        try await until(10, "finished") { await self.unfinished() == 0 }
        XCTAssertTrue(GameStore().snapshot["save"]?.contains("\"gems\":1000") ?? false, "stored before the transaction is finished")
    }

    func test3_PackIsRestoredAfterTheProgressIsGone() async throws {
        try await act("buy", "cubes")
        try await until(20, "pack") { try await self.text("DM.save.packs") == "cubes" }
        try await act("cube", "crown")
        let cube = try await text("DM.save.cube")
        XCTAssertEqual(cube, "crown")
        try await until(10, "sheet closed") { try await self.text("DM.shop.busy") == "null" }
        // a new phone: nothing stored
        _ = try await js("Object.assign(DM.save,{packs:[],tx:[],cube:'pure'});return 1")
        try await act("restore")
        try await until(30, "restored") { try await self.text("DM.save.packs+'|'+DM.shop.note") == "cubes|restored" }
    }

    func test4_RefundClosesThePack() async throws {
        try await act("buy", "double")
        try await until(20, "pack") { try await self.text("DM.save.packs") == "double" }
        try await until(10, "finished") { await self.unfinished() == 0 }
        let t = try XCTUnwrap(session.allTransactions().first)
        try session.refundTransaction(identifier: t.identifier)
        try await until(30, "pack gone") { try await self.text("DM.save.packs") == "" }
    }

    func test5_AskToBuyWaitsAndArrivesLater() async throws {
        session.askToBuyEnabled = true
        try await act("buy", "g1500")
        try await until(20, "pending") { try await self.text("DM.shop.note") == "pending" }
        let g = try await num("DM.save.gems")
        XCTAssertEqual(g, 0, "nothing before the approval")
        let t = try XCTUnwrap(session.allTransactions().first)
        try session.approveAskToBuyTransaction(identifier: t.identifier)
        try await until(30, "arrives by itself") { try await self.num("DM.save.gems") == 1500 }
    }

    /// The app dies between payment and booking: the next start has to deliver the same transaction, once.
    func test6_InterruptedPurchaseIsDeliveredAgain() async throws {
        _ = try await js("DM.shop.keepOn=DM.shop.on;DM.shop.on=()=>{};return 1") // the page never hears of it
        try await act("buy", "g4000")
        try await until(20, "paid but open") { await self.unfinished() == 1 }
        let g = try await num("DM.save.gems")
        XCTAssertEqual(g, 0)
        _ = try await js("DM.shop.on=DM.shop.keepOn;DM.shop.busy=null;return 1")
        try await act("reload")
        try await until(20, "delivered") { try await self.num("DM.save.gems") == 4000 }
        try await until(10, "finished") { await self.unfinished() == 0 }
        try await act("reload")
        try await Task.sleep(nanoseconds: 1_500_000_000)
        let again = try await num("DM.save.gems")
        XCTAssertEqual(again, 4000, "never twice")
    }

    func test7_NoStoreMeansAMessageAndNoPurchase() async throws {
        _ = try await js("DMApp.shop({type:'list',items:[],allowed:true});DM.act('buy',{v:'g500'});return 1")
        let t = try await text("DM.shop.st+'|'+DM.shop.busy+'|'+!!document.querySelector('#sMsg [data-act=reload]')")
        XCTAssertEqual(t, "error|null|true")
    }
}
