import SwiftUI

struct RootTabView: View {
    var body: some View {
        TabView {
            NavigationStack { HomeView() }
                .tabItem { Label("Home", systemImage: "house") }
            NavigationStack { CalendarView() }
                .tabItem { Label("Calendar", systemImage: "calendar") }
            NavigationStack { GroupsView() }
                .tabItem { Label("Swaps", systemImage: "person.2") }
            NavigationStack { SettingsView() }
                .tabItem { Label("Settings", systemImage: "gear") }
        }
    }
}

struct HomeView: View {
    @StateObject private var viewModel = HomeViewModel()

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                if let next = viewModel.nextShift {
                    VStack(alignment: .leading, spacing: 8) {
                        Text("Next shift")
                            .font(.headline)
                        Text(next.location_name)
                        Text(next.start_at, style: .date)
                        Text(next.start_at, style: .time)
                    }
                    .padding()
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .background(Color.blue.opacity(0.1))
                    .cornerRadius(12)
                }
                if let summary = viewModel.summary {
                    VStack(alignment: .leading, spacing: 8) {
                        Text("This week")
                            .font(.headline)
                        Text("Hours: \(summary.total_hours, specifier: "%.1f")")
                        Text("Pay: $\(summary.total_pay, specifier: "%.2f")")
                        Text("OT: \(summary.overtime_hours, specifier: "%.1f")h")
                    }
                    .padding()
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .background(Color.green.opacity(0.1))
                    .cornerRadius(12)
                }
                NavigationLink("Add Shift") {
                    AddShiftView()
                }
                .buttonStyle(.borderedProminent)
                NavigationLink("Pay Summary") {
                    PaySummaryView()
                }
                NavigationLink("Swap Pool") {
                    GroupsView()
                }
            }
            .padding()
        }
        .navigationTitle("Home")
        .task { await viewModel.load() }
        .refreshable { await viewModel.load() }
    }
}
