import Foundation

@MainActor
final class GroupsViewModel: ObservableObject {
    @Published var groups: [GroupDTO] = []
    @Published var swaps: [SwapDTO] = []

    func fetchGroups() async {
        do {
            groups = try await APIClient.shared.request("groups/me")
        } catch {
            print("Group fetch error: \(error)")
        }
    }

    func fetchSwaps(for group: GroupDTO) async {
        do {
            swaps = try await APIClient.shared.request("groups/\(group.id)/swaps")
        } catch {
            print("Swap fetch error: \(error)")
        }
    }
}
