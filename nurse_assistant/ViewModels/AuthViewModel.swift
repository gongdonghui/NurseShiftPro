import Foundation

@MainActor
final class AuthViewModel: ObservableObject {
    @Published var user: UserDTO?
    @Published var isAuthenticated = false
    @Published var isLoading = false
    @Published var errorMessage: String?

    private let api = APIClient.shared

    func loginAnonymously(displayName: String) async {
        guard !displayName.isEmpty else {
            errorMessage = "Please add a nickname"
            return
        }
        isLoading = true
        defer { isLoading = false }
        do {
            let user = try await api.anonymousLogin(name: displayName)
            self.user = user
            isAuthenticated = true
            errorMessage = nil
        } catch {
            errorMessage = "Login failed"
        }
    }
}
