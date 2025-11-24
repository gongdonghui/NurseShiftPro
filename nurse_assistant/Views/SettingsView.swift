import SwiftUI

struct SettingsView: View {
    @EnvironmentObject private var authViewModel: AuthViewModel
    @StateObject private var subscriptionManager = SubscriptionManager()

    var body: some View {
        List {
            Section("Profile") {
                Text(authViewModel.user?.display_name ?? "Unknown")
                Button("Sign out") { authViewModel.isAuthenticated = false }
            }
            Section("Pro Subscription") {
                if subscriptionManager.currentProducts.isEmpty {
                    ProgressView().task { await subscriptionManager.loadProducts() }
                } else {
                    ForEach(subscriptionManager.currentProducts, id: \.id) { product in
                        Button(product.displayName) {
                            Task { await subscriptionManager.purchase(product) }
                        }
                    }
                }
                NavigationLink("Paywall") {
                    PaywallView {
                        if let product = subscriptionManager.currentProducts.first {
                            Task { await subscriptionManager.purchase(product) }
                        }
                    }
                }
            }
        }
        .navigationTitle("Settings")
    }
}
