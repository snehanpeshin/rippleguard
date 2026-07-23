import SwiftUI

struct ContentView: View {
    @EnvironmentObject private var settings: BridgeSettings
    @State private var macIP = ""
    @State private var showSettings = false

    var body: some View {
        NavigationStack {
            RippleGuardWebView(url: settings.dashboardURL)
                .ignoresSafeArea(.container, edges: .bottom)
                .navigationTitle("RippleGuard")
                .navigationBarTitleDisplayMode(.inline)
                .toolbar {
                    ToolbarItem(placement: .topBarTrailing) {
                        Button("Connect") {
                            showSettings = true
                        }
                    }
                }
                .sheet(isPresented: $showSettings) {
                    settingsSheet
                }
        }
    }

    private var settingsSheet: some View {
        NavigationStack {
            Form {
                Section("Mode") {
                    Button("Use Public Demo") {
                        settings.usePublicDemo()
                        showSettings = false
                    }
                    Text(settings.dashboardURLString)
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                }

                Section("Live Local Trial") {
                    TextField("Mac IP, for example 10.0.0.57", text: $macIP)
                        .textInputAutocapitalization(.never)
                        .keyboardType(.numbersAndPunctuation)
                    Button("Use Local Dashboard") {
                        settings.useLocalDashboard(macIP: macIP)
                        showSettings = false
                    }
                }

                Section("What It Measures") {
                    Text("RippleGuard compares wireless signal changes around a room with a calm-room baseline. It estimates quiet, movement, entry-like change, still presence proxy, and likely disturbed zone when calibrated.")
                    Text("It does not use the iPhone Wi-Fi radio for raw sensing. Live data comes from RippleNode One through your Mac bridge.")
                }

                Section("Safety") {
                    Text("Experimental room-awareness tool. Not a camera, not a medical device, and not for safety-critical decisions.")
                }
            }
            .navigationTitle("RippleGuard Setup")
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") {
                        showSettings = false
                    }
                }
            }
        }
    }
}
