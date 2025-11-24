import Foundation

@MainActor
final class HomeViewModel: ObservableObject {
    @Published var nextShift: ShiftDTO?
    @Published var summary: PaySummaryDTO?

    func load() async {
        let now = Date()
        let formatter = ISO8601DateFormatter()
        formatter.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
        let to = Calendar.current.date(byAdding: .day, value: 7, to: now) ?? now
        do {
            let shifts: [ShiftDTO] = try await APIClient.shared.request(
                "shifts?from=\(formatter.string(from: now))&to=\(formatter.string(from: to))"
            )
            nextShift = shifts.sorted { $0.start_at < $1.start_at }.first
            summary = try await APIClient.shared.request(
                "pay/summary?start=\(formatter.string(from: now))&end=\(formatter.string(from: to))"
            )
        } catch {
            print("Home load error: \(error)")
        }
    }
}
