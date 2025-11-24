import SwiftUI

struct PaywallView: View {
    let subscribeAction: () -> Void

    var body: some View {
        VStack(spacing: 20) {
            Spacer()
            Text("NurseShift Pro")
                .font(.system(size: 32, weight: .bold))
            Text("Unlock detailed pay analytics, swap pool, and premium support.")
                .multilineTextAlignment(.center)
            Button("Upgrade Now", action: subscribeAction)
                .buttonStyle(.borderedProminent)
            Spacer()
        }
        .padding()
    }
}
