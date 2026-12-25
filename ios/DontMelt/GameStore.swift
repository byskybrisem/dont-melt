import Foundation

/// Player progress, sound switch and graphics tier. UserDefaults outlives web storage, which iOS may clear.
struct GameStore {
    static let keys: Set<String> = ["save", "muted", "tier"]
    let defaults: UserDefaults
    init(_ defaults: UserDefaults = .standard) { self.defaults = defaults }

    func set(_ key: String, json: String) {
        guard Self.keys.contains(key), json.utf8.count < 16384 else { return }
        defaults.set(json, forKey: "dontmelt." + key)
    }

    /// key -> JSON text, as the page expects it
    var snapshot: [String: String] {
        var out: [String: String] = [:]
        for k in Self.keys { if let v = defaults.string(forKey: "dontmelt." + k) { out[k] = v } }
        return out
    }
}
