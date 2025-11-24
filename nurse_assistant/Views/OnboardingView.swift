import SwiftUI

struct OnboardingView: View {
    @EnvironmentObject private var authViewModel: AuthViewModel
    @State private var nickname = ""

    var body: some View {
        VStack(spacing: 32) {
            Spacer()
            Text("NurseShift Pro")
                .font(.largeTitle.bold())
            Text("Track shifts, pay, and swaps effortlessly.")
                .multilineTextAlignment(.center)
                .foregroundStyle(.secondary)
            TextField("Nickname", text: $nickname)
                .textFieldStyle(.roundedBorder)
                .textInputAutocapitalization(.words)
            Button {
                Task { await authViewModel.loginAnonymously(displayName: nickname) }
            } label: {
                if authViewModel.isLoading {
                    ProgressView()
                } else {
                    Text("Start")
                        .frame(maxWidth: .infinity)
                }
            }
            .buttonStyle(.borderedProminent)
            .disabled(nickname.isEmpty)
            if let error = authViewModel.errorMessage {
                Text(error).foregroundStyle(.red)
            }
            Spacer()
        }
        .padding()
    }
}
