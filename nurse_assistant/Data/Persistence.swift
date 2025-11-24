import Foundation
import SwiftData

final class CacheStore {
    private let context: ModelContext

    init(context: ModelContext) {
        self.context = context
    }

    func upsert(shifts: [ShiftDTO]) {
        shifts.forEach { dto in
            let descriptor = FetchDescriptor<StoredShift>(predicate: #Predicate { $0.id == dto.id })
            if let existing = try? context.fetch(descriptor).first {
                existing.startAt = dto.start_at
                existing.endAt = dto.end_at
                existing.locationName = dto.location_name
                existing.roleTags = dto.role_tags
                existing.notes = dto.notes
            } else {
                let stored = StoredShift(
                    id: dto.id,
                    shiftType: dto.shift_type,
                    startAt: dto.start_at,
                    endAt: dto.end_at,
                    locationName: dto.location_name,
                    roleTags: dto.role_tags,
                    notes: dto.notes
                )
                context.insert(stored)
            }
        }
        try? context.save()
    }
}
