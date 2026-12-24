import UIKit

@main
final class AppDelegate: UIResponder, UIApplicationDelegate {
    func application(_ application: UIApplication, configurationForConnecting session: UISceneSession, options: UIScene.ConnectionOptions) -> UISceneConfiguration {
        UISceneConfiguration(name: "Default", sessionRole: session.role)
    }
}

final class SceneDelegate: UIResponder, UIWindowSceneDelegate {
    var window: UIWindow?
    private var game: GameViewController? { window?.rootViewController as? GameViewController }

    func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options: UIScene.ConnectionOptions) {
        guard let scene = scene as? UIWindowScene else { return }
        let w = UIWindow(windowScene: scene)
        w.overrideUserInterfaceStyle = .dark
        w.rootViewController = GameViewController()
        w.makeKeyAndVisible()
        window = w
    }

    // Calls, Control Centre, the app switcher and the lock screen all pass through here: the run waits.
    func sceneWillResignActive(_ scene: UIScene) { game?.setActive(false) }
    func sceneDidBecomeActive(_ scene: UIScene) { game?.setActive(true) }
}
