import Foundation
import SwiftData

enum ShiftType: String, Codable, CaseIterable, Identifiable {
    case day
    case night
    case call_standby

    var id: String { rawValue }
    var title: String {
        switch self {
        case .day: return "Day"
        case .night: return "Night"
        case .call_standby: return "Call"
        }
    }
}

@Model
final class StoredShift {
    @Attribute(.unique) var id: UUID
    var shiftTypeRaw: String
    var startAt: Date
    var endAt: Date
    var locationName: String
    var roleTags: [String]
    var notes: String?

    init(
        id: UUID = UUID(),
        shiftType: ShiftType,
        startAt: Date,
        endAt: Date,
        locationName: String,
        roleTags: [String],
        notes: String? = nil
    ) {
        self.id = id
        self.shiftTypeRaw = shiftType.rawValue
        self.startAt = startAt
        self.endAt = endAt
        self.locationName = locationName
        self.roleTags = roleTags
        self.notes = notes
    }

    var shiftType: ShiftType {
        ShiftType(rawValue: shiftTypeRaw) ?? .day
    }
}

@Model
final class StoredPayRule {
    @Attribute(.unique) var id: UUID
    var baseHourlyRate: Double
    var nightDifferential: Double
    var weekendPremium: Double

    init(
        id: UUID = UUID(),
        baseHourlyRate: Double = 0,
        nightDifferential: Double = 0,
        weekendPremium: Double = 0
    ) {
        self.id = id
        self.baseHourlyRate = baseHourlyRate
        self.nightDifferential = nightDifferential
        self.weekendPremium = weekendPremium
    }
}

struct ShiftDTO: Codable, Identifiable {
    var id: UUID
    var user_id: UUID
    var shift_type: ShiftType
    var start_at: Date
    var end_at: Date
    var duration_hours: Double
    var location_name: String
    var role_tags: [String]
    var notes: String?
}

struct PaySummaryDTO: Codable {
    struct ShiftBreakdown: Codable, Identifiable {
        var id: UUID { UUID() }
        var shift_id: String
        var hours: Double
        var total_pay: Double
    }

    var total_hours: Double
    var total_pay: Double
    var overtime_hours: Double
    var per_shift_breakdown: [ShiftBreakdown]
}

struct UserDTO: Codable {
    let id: UUID
    let display_name: String
}

struct GroupDTO: Codable, Identifiable {
    let id: UUID
    let name: String
    let invite_code: String
}

struct SwapDTO: Codable, Identifiable {
    let id: UUID
    let status: String
    let type: String
    let shift_event_snapshot: [String: String]
}
