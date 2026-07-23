import SwiftUI

@main
struct RippleGuardApp: App {
    @StateObject private var settings = BridgeSettings()

    var body: some Scene {
        WindowGroup {
            ContentView()
                .environmentObject(settings)
        }
    }
}
