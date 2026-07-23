import Foundation

final class BridgeSettings: ObservableObject {
    static let defaultDashboardURL = "https://ripplenode.one/app.html"
    private static let dashboardURLKey = "dashboardURLString"

    @Published var dashboardURLString: String {
        didSet {
            UserDefaults.standard.set(dashboardURLString, forKey: Self.dashboardURLKey)
        }
    }

    init() {
        dashboardURLString = UserDefaults.standard.string(forKey: Self.dashboardURLKey) ?? Self.defaultDashboardURL
    }

    var dashboardURL: URL {
        URL(string: dashboardURLString) ?? URL(string: Self.defaultDashboardURL)!
    }

    func usePublicDemo() {
        dashboardURLString = Self.defaultDashboardURL
    }

    func useLocalDashboard(macIP: String) {
        let cleanIP = macIP.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !cleanIP.isEmpty else { return }
        dashboardURLString = "http://\(cleanIP):5180/app.html"
    }
}
