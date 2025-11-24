import Foundation

@MainActor
final class ShiftFormViewModel: ObservableObject {
    @Published var shiftType: ShiftType = .day
    @Published var startAt = Date()
    @Published var endAt = Date().addingTimeInterval(60 * 60 * 12)
    @Published var locationName = ""
    @Published var roleTags: [String] = []
    @Published var notes: String = ""

    func save() async throws {
        struct Payload: Encodable {
            let shift_type: ShiftType
            let start_at: Date
            let end_at: Date
            let duration_hours: Double
            let location_name: String
            let role_tags: [String]
            let break_minutes: Int
            let notes: String?
        }
        let payload = Payload(
            shift_type: shiftType,
            start_at: startAt,
            end_at: endAt,
            duration_hours: endAt.timeIntervalSince(startAt) / 3600,
            location_name: locationName,
            role_tags: roleTags,
            break_minutes: 30,
            notes: notes.isEmpty ? nil : notes
        )
        let _: ShiftDTO = try await APIClient.shared.request("shifts", method: "POST", body: payload)
    }
}
