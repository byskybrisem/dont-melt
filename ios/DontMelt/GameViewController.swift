import AVFoundation
import UIKit
import WebKit

final class GameViewController: UIViewController, WKNavigationDelegate, WKScriptMessageHandler {
    private(set) var webView: WKWebView!
    private(set) var readyInfo: [String: Any]?
    private(set) var fatalMessage: String?
    private let haptics = Haptics()
    private let store = GameStore()
    let shop = Shop()
    private var crashes = 0
    private var memoryTight = false
    private var ready = false

    override var prefersStatusBarHidden: Bool { true }
    override var prefersHomeIndicatorAutoHidden: Bool { true }
    override var preferredScreenEdgesDeferringSystemGestures: UIRectEdge { [.bottom, .top] }
    override var supportedInterfaceOrientations: UIInterfaceOrientationMask { .portrait }

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = UIColor(named: "LaunchBackground")
        // ambient: follows the silent switch and leaves the player's own music running
        try? AVAudioSession.sharedInstance().setCategory(.ambient)
        shop.controller = self
        shop.send = { [weak self] m in
            guard let d = try? JSONSerialization.data(withJSONObject: m), let j = String(data: d, encoding: .utf8) else { return }
            self?.run("globalThis.DMApp?.shop(\(j))")
        }
        makeWebView()
        let nc = NotificationCenter.default
        nc.addObserver(self, selector: #selector(limitsChanged), name: ProcessInfo.thermalStateDidChangeNotification, object: nil)
        nc.addObserver(self, selector: #selector(limitsChanged), name: .NSProcessInfoPowerStateDidChange, object: nil)
        haptics.prepare()
    }

    private func makeWebView() {
        let c = WKWebViewConfiguration()
        let root = Bundle.main.resourceURL!.appendingPathComponent("Web", isDirectory: true)
        c.setURLSchemeHandler(AssetHandler(root: root), forURLScheme: AssetHandler.scheme)
        c.mediaTypesRequiringUserActionForPlayback = []
        c.allowsInlineMediaPlayback = true
        c.dataDetectorTypes = []
        c.userContentController.add(Weak(self), name: "dm")
        c.userContentController.addUserScript(WKUserScript(source: bootScript(), injectionTime: .atDocumentStart, forMainFrameOnly: true))
        let w = WKWebView(frame: view.bounds, configuration: c)
        w.autoresizingMask = [.flexibleWidth, .flexibleHeight]
        w.navigationDelegate = self
        w.isOpaque = false
        w.backgroundColor = .clear
        w.scrollView.backgroundColor = .clear
        w.scrollView.contentInsetAdjustmentBehavior = .never
        w.scrollView.isScrollEnabled = false
        w.scrollView.bounces = false
        w.allowsLinkPreview = false
        w.accessibilityIdentifier = "game"
        #if DEBUG
        w.isInspectable = true
        #endif
        view.addSubview(w)
        webView = w
        #if DEBUG
        startProbe()
        #endif
        w.load(URLRequest(url: Self.startURL))
    }

    /// Debug builds accept DM_QUERY (seed, bot, tier, lang) so that tests can replay one exact course.
    static var startURL: URL {
        #if DEBUG
        if let q = ProcessInfo.processInfo.environment["DM_QUERY"], !q.isEmpty { return URL(string: AssetHandler.start.absoluteString + "?" + q)! }
        #endif
        return AssetHandler.start
    }

    private func bootScript() -> String {
        let info: [String: Any] = ["store": store.snapshot, "limit": limit]
        let json = (try? JSONSerialization.data(withJSONObject: info)).flatMap { String(data: $0, encoding: .utf8) } ?? "{}"
        return "globalThis.DM_NATIVE=\(json);"
    }

    #if DEBUG
    // Tests read the page's state from a tiny label, because a canvas has nothing for accessibility to see.
    private var probe: UILabel?
    private var probeTimer: Timer?
    private func startProbe() {
        guard ProcessInfo.processInfo.environment["DM_QUERY"] != nil else { return }
        let l = probe ?? UILabel(frame: CGRect(x: 0, y: 0, width: 2, height: 2))
        l.accessibilityIdentifier = "state"
        l.isAccessibilityElement = true
        l.isUserInteractionEnabled = false
        l.textColor = .clear
        view.addSubview(l)
        probe = l
        probeTimer?.invalidate()
        probeTimer = Timer.scheduledTimer(withTimeInterval: 0.3, repeats: true) { [weak self] _ in
            self?.webView.evaluateJavaScript("(()=>{const s=globalThis.DM?.state;return s?[s.mode,s.d.toFixed(1),s.x.toFixed(2),s.m.toFixed(3),s.simState,s.hits,s.screen,s.runs,s.bank].join('|'):document.documentElement.dataset.mode})()") { v, _ in
                self?.probe?.accessibilityLabel = v as? String
            }
        }
    }
    #endif

    // MARK: limits

    /// 0 normal, 1 warm or low power mode, 2 hot, 3 critical or short of memory
    var limit: Int {
        let p = ProcessInfo.processInfo
        var l = p.isLowPowerModeEnabled ? 1 : 0
        switch p.thermalState {
        case .fair: l = max(l, 0)
        case .serious: l = max(l, 2)
        case .critical: l = 3
        default: break
        }
        return memoryTight ? 3 : l
    }

    @objc private func limitsChanged() { DispatchQueue.main.async { self.pushLimit() } }
    private func pushLimit() { if ready { run("globalThis.DMApp?.limit(\(limit))") } }

    override func didReceiveMemoryWarning() {
        super.didReceiveMemoryWarning()
        memoryTight = true
        pushLimit()
    }

    // MARK: life cycle

    func setActive(_ on: Bool) {
        UIApplication.shared.isIdleTimerDisabled = on
        run(on ? "globalThis.DMApp?.active()" : "globalThis.DMApp?.pause()")
        if on { haptics.prepare(); pushLimit() }
    }

    private func run(_ js: String) { webView?.evaluateJavaScript(js, completionHandler: nil) }

    // iOS stopped the page's process, usually for memory. Reload lighter; after three times leave a button instead of looping.
    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
        ready = false
        shop.pageGone()
        memoryTight = true
        crashes += 1
        if crashes <= 3 { rebuild() } else { showRetry() }
    }

    private func rebuild() {
        webView.configuration.userContentController.removeAllScriptMessageHandlers()
        webView.removeFromSuperview()
        makeWebView()
    }

    private func showRetry() {
        webView.isHidden = true
        var c = UIButton.Configuration.bordered()
        c.title = String(localized: "retry")
        c.baseForegroundColor = .white
        let b = UIButton(configuration: c, primaryAction: UIAction { [weak self] a in
            (a.sender as? UIView)?.removeFromSuperview()
            self?.crashes = 0
            self?.rebuild()
        })
        b.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(b)
        NSLayoutConstraint.activate([b.centerXAnchor.constraint(equalTo: view.centerXAnchor), b.centerYAnchor.constraint(equalTo: view.centerYAnchor), b.heightAnchor.constraint(greaterThanOrEqualToConstant: 50)])
    }

    // The game is one local page: refuse every other address.
    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction, decisionHandler: @escaping @MainActor (WKNavigationActionPolicy) -> Void) {
        decisionHandler(action.request.url?.scheme == AssetHandler.scheme ? .allow : .cancel)
    }

    // MARK: messages from the page

    func userContentController(_ c: WKUserContentController, didReceive message: WKScriptMessage) {
        guard let m = message.body as? [String: Any], let type = m["type"] as? String else { return }
        switch type {
        case "haptic": if let k = m["kind"] as? String { haptics.play(k) }
        case "store": if let k = m["key"] as? String, let v = m["value"] as? String { store.set(k, json: v) }
        case "share": share(m)
        case "shop": shop.handle(m)
        case "ready": ready = true; readyInfo = m; pushLimit()
        case "fatal": fatalMessage = m["message"] as? String
        default: break
        }
    }

    /// The picture of a finished run goes to the system share sheet. Nothing leaves the phone unless the player picks a target there.
    private func share(_ m: [String: Any]) {
        guard presentedViewController == nil, let b = m["image"] as? String, b.utf8.count < 8_000_000, let d = Data(base64Encoded: b), let image = UIImage(data: d) else { return }
        var items: [Any] = [image]
        if let t = m["text"] as? String { items.append(t) }
        let sheet = UIActivityViewController(activityItems: items, applicationActivities: nil)
        sheet.popoverPresentationController?.sourceView = view
        present(sheet, animated: true)
    }

    /// the content controller keeps its handlers alive, so hand it a weak one
    private final class Weak: NSObject, WKScriptMessageHandler {
        weak var target: WKScriptMessageHandler?
        init(_ t: WKScriptMessageHandler) { target = t }
        func userContentController(_ c: WKUserContentController, didReceive m: WKScriptMessage) { target?.userContentController(c, didReceive: m) }
    }
}
