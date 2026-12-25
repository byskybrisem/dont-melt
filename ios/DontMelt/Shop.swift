import StoreKit
import UIKit

/// In-app purchases with StoreKit 2. The page owns the product list and the player's progress; this class owns the talk with the App Store.
/// A transaction is finished only after the page has booked and stored it. If the app dies in between, the App Store delivers it again.
@MainActor
final class Shop {
    /// sends one message to the page: DMApp.shop({...})
    var send: ([String: Any]) -> Void = { _ in }
    weak var controller: UIViewController?
    private var products: [String: Product] = [:]
    private var packs: [String] = []
    private var open: [UInt64: Transaction] = [:]
    private var waiting: [Transaction] = []
    private var pageReady = false
    private var updates: Task<Void, Never>?

    init() {
        // from the first moment: approvals by a parent, refunds and purchases made elsewhere arrive here
        updates = Task { [weak self] in
            for await r in Transaction.updates { await self?.deliver(r) }
        }
    }
    deinit { updates?.cancel() }

    /// the page went away (reload): hold everything until it asks again
    func pageGone() { pageReady = false }

    func handle(_ m: [String: Any]) {
        switch m["op"] as? String {
        case "load": Task { await load(m["ids"] as? [String] ?? [], packs: m["packs"] as? [String] ?? []) }
        case "buy": if let id = m["id"] as? String { Task { await buy(id) } }
        case "restore": Task { await restore() }
        case "done": if let s = m["tx"] as? String, let id = UInt64(s) { Task { await done(id) } }
        default: break
        }
    }

    private func load(_ ids: [String], packs: [String]) async {
        self.packs = packs
        pageReady = true
        let held = waiting
        waiting = []
        for t in held { await pass(t) }
        for await r in Transaction.unfinished { await deliver(r) }
        _ = await tellOwned()
        var found: [Product] = []
        do { found = try await Product.products(for: ids) } catch { NSLog("shop: products failed: \(error)") }
        products = Dictionary(found.map { ($0.id, $0) }, uniquingKeysWith: { a, _ in a })
        send(["type": "list", "allowed": AppStore.canMakePayments, "items": found.map { [$0.id, $0.displayPrice] }])
    }

    private func buy(_ id: String) async {
        guard let p = products[id] else { return end("fail") }
        do {
            let r: Product.PurchaseResult
            if #available(iOS 17.0, *), let scene = controller?.view.window?.windowScene { r = try await p.purchase(confirmIn: scene) } else { r = try await p.purchase() }
            switch r {
            case .success(let v):
                await deliver(v)
                if case .verified = v { end("ok") } else { end("fail") }
            case .pending: end("pending")
            case .userCancelled: end("cancel")
            @unknown default: end("fail")
            }
        } catch StoreKitError.userCancelled {
            end("cancel")
        } catch {
            NSLog("shop: purchase failed: \(error)")
            end("fail")
        }
    }

    private func restore() async {
        do {
            try await AppStore.sync()
            for await r in Transaction.unfinished { await deliver(r) }
            end("ok", count: await tellOwned())
        } catch StoreKitError.userCancelled {
            end("cancel")
        } catch {
            NSLog("shop: restore failed: \(error)")
            end("fail")
        }
    }

    private func end(_ how: String, count: Int = 0) { send(["type": "end", "how": how, "count": count]) }

    /// Only transactions signed by the App Store count. Unverified ones are neither granted nor finished.
    private func deliver(_ r: VerificationResult<Transaction>) async {
        guard case .verified(let t) = r else { NSLog("shop: unverified transaction ignored"); return }
        await pass(t)
    }

    private func pass(_ t: Transaction) async {
        guard pageReady else { waiting.append(t); return }
        if t.revocationDate != nil {
            send(["type": "revoked", "id": t.productID, "tx": String(t.id)])
            await t.finish()
        } else {
            open[t.id] = t
            send(["type": "bought", "id": t.productID, "tx": String(t.id)])
        }
    }

    private func done(_ id: UInt64) async { if let t = open.removeValue(forKey: id) { await t.finish() } }

    /// The lasting packs, as the App Store knows them. One without any record is left out, and the page keeps what it has.
    private func tellOwned() async -> Int {
        var have: [String] = [], gone: [String] = []
        for id in packs {
            guard case .verified(let t)? = await Transaction.latest(for: id) else { continue }
            if t.revocationDate == nil { have.append(id) } else { gone.append(id) }
        }
        send(["type": "owned", "have": have, "gone": gone])
        return have.count
    }
}
