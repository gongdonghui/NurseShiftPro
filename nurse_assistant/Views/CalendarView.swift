import SwiftUI
import SwiftData

struct CalendarView: View {
    @Environment(\.modelContext) private var context
    @Query(sort: \StoredShift.startAt) private var shifts: [StoredShift]

    var grouped: [Date: [StoredShift]] {
        Dictionary(grouping: shifts) { shift in
            let comps = Calendar.current.dateComponents([.year, .month, .day], from: shift.startAt)
            return Calendar.current.date(from: comps) ?? shift.startAt
        }
    }

    var body: some View {
        List {
            ForEach(grouped.keys.sorted(), id: \.self) { date in
                Section(date.formatted(date: .abbreviated, time: .omitted)) {
                    ForEach(grouped[date] ?? []) { shift in
                        VStack(alignment: .leading) {
                            Text(shift.locationName).font(.headline)
                            Text(shift.shiftType.title)
                            Text(shift.startAt, style: .time)
                        }
                    }
                }
            }
        }
        .navigationTitle("Calendar")
    }
}
