import SwiftUI
import SwiftData

@main
struct NurseShiftProApp: App {
    @StateObject private var authViewModel = AuthViewModel()

    var body: some Scene {
        WindowGroup {
            if authViewModel.isAuthenticated {
                RootTabView()
                    .environmentObject(authViewModel)
                    .modelContainer(sharedModelContainer)
            } else {
                OnboardingView()
                    .environmentObject(authViewModel)
            }
        }
    }

    private var sharedModelContainer: ModelContainer {
        let schema = Schema([StoredShift.self, StoredPayRule.self])
        return try! ModelContainer(for: schema)
    }
}
