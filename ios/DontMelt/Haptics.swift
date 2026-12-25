import UIKit

final class Haptics {
    private let heavy = UIImpactFeedbackGenerator(style: .heavy)
    private let soft = UIImpactFeedbackGenerator(style: .soft)
    private let light = UIImpactFeedbackGenerator(style: .light)
    private let rigid = UIImpactFeedbackGenerator(style: .rigid)
    private let pick = UISelectionFeedbackGenerator()
    private let note = UINotificationFeedbackGenerator()

    func prepare() { heavy.prepare(); light.prepare() }

    func play(_ kind: String) {
        switch kind {
        case "hit": heavy.impactOccurred(); heavy.prepare()
        case "soft": soft.impactOccurred(intensity: 0.8)
        case "pickup": light.impactOccurred(); light.prepare()
        case "gem": light.impactOccurred(intensity: 0.45); light.prepare()
        case "tap": pick.selectionChanged()
        case "near": rigid.impactOccurred(intensity: 0.5)
        case "win": note.notificationOccurred(.success)
        case "lose": note.notificationOccurred(.error)
        default: break
        }
    }
}
