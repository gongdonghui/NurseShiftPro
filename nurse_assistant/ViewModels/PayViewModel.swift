import Foundation

@MainActor
final class PayViewModel: ObservableObject {
    @Published var summary: PaySummaryDTO?

    func fetch(start: Date, end: Date) async {
        let formatter = ISO8601DateFormatter()
        formatter.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
        let endpoint = "pay/summary?start=\(formatter.string(from: start))&end=\(formatter.string(from: end))"
        do {
            summary = try await APIClient.shared.request(endpoint)
        } catch {
            print("Pay summary error: \(error)")
        }
    }
}
