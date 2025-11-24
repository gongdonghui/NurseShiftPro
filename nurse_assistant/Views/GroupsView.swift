import SwiftUI

struct GroupsView: View {
    @StateObject private var viewModel = GroupsViewModel()
    @State private var selectedGroup: GroupDTO?

    var body: some View {
        VStack {
            List(selection: $selectedGroup) {
                ForEach(viewModel.groups) { group in
                    VStack(alignment: .leading) {
                        Text(group.name).font(.headline)
                        Text("Invite: \(group.invite_code)").font(.subheadline)
                    }
                    .tag(group as GroupDTO?)
                }
            }
            if let selected = selectedGroup {
                List(viewModel.swaps) { swap in
                    VStack(alignment: .leading) {
                        Text("Swap \(swap.id.uuidString.prefix(4))")
                        Text("Status: \(swap.status)")
                    }
                }
                .onAppear { Task { await viewModel.fetchSwaps(for: selected) } }
            } else {
                Text("Select a group to view swaps")
                    .foregroundStyle(.secondary)
                    .padding()
            }
        }
        .navigationTitle("Swap Pool")
        .task { await viewModel.fetchGroups() }
    }
}
