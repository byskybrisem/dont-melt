import Foundation
import UniformTypeIdentifiers
import WebKit

/// Serves the bundled game at dontmelt://app/... so that modules, fetch and textures share one origin. Nothing touches the network.
final class AssetHandler: NSObject, WKURLSchemeHandler {
    static let scheme = "dontmelt"
    static let start = URL(string: "dontmelt://app/index.html")!
    private let root: URL
    private let queue = DispatchQueue(label: "assets", qos: .userInitiated, attributes: .concurrent)
    private var live = Set<ObjectIdentifier>()   // main thread only

    init(root: URL) { self.root = root.standardizedFileURL }

    static func mime(_ ext: String) -> String {
        switch ext.lowercased() {
        case "html": return "text/html"
        case "js", "mjs": return "text/javascript"
        case "css": return "text/css"
        case "json": return "application/json"
        case "webp": return "image/webp"
        case "png": return "image/png"
        case "jpg", "jpeg": return "image/jpeg"
        default: return UTType(filenameExtension: ext)?.preferredMIMEType ?? "application/octet-stream"
        }
    }

    /// nil when the path leaves the game folder
    func file(for url: URL) -> URL? {
        let path = url.path.isEmpty || url.path == "/" ? "/index.html" : url.path
        let f = root.appendingPathComponent(String(path.dropFirst())).standardizedFileURL
        return f.path.hasPrefix(root.path + "/") ? f : nil
    }

    func webView(_ webView: WKWebView, start task: WKURLSchemeTask) {
        let id = ObjectIdentifier(task)
        live.insert(id)
        guard let url = task.request.url else { return finish(task, id, URL(string: "dontmelt://app/")!, 400, nil, "") }
        let f = file(for: url)
        queue.async {
            let data = f.flatMap { try? Data(contentsOf: $0, options: .mappedIfSafe) }
            DispatchQueue.main.async { self.finish(task, id, url, data == nil ? 404 : 200, data, Self.mime(url.pathExtension)) }
        }
    }

    func webView(_ webView: WKWebView, stop task: WKURLSchemeTask) { live.remove(ObjectIdentifier(task)) }

    private func finish(_ task: WKURLSchemeTask, _ id: ObjectIdentifier, _ url: URL, _ status: Int, _ data: Data?, _ mime: String) {
        guard live.remove(id) != nil else { return }   // stopped meanwhile: calling back would raise
        let text = mime.hasPrefix("text/") || mime == "application/json"
        let head = ["Content-Type": text ? mime + "; charset=utf-8" : mime, "Content-Length": "\(data?.count ?? 0)", "Cache-Control": "no-cache"]
        task.didReceive(HTTPURLResponse(url: url, statusCode: status, httpVersion: "HTTP/1.1", headerFields: head)!)
        if let data { task.didReceive(data) }
        task.didFinish()
    }
}
