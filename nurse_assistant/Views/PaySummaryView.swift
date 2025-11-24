import SwiftUI

struct PaySummaryView: View {
    @StateObject private var viewModel = PayViewModel()
    @State private var start = Date().startOfWeek
    @State private var end = Date().endOfWeek

    var body: some View {
        List {
            if let summary = viewModel.summary {
                Section("Totals") {
                    Text("Hours: \(summary.total_hours, specifier: "%.1f")")
                    Text("Pay: $\(summary.total_pay, specifier: "%.2f")")
                    Text("Overtime: \(summary.overtime_hours, specifier: "%.1f")h")
                }
                Section("Per shift") {
                    ForEach(summary.per_shift_breakdown) { shift in
                        VStack(alignment: .leading) {
                            Text("Shift #\(shift.shift_id)")
                            Text("Hours: \(shift.hours, specifier: "%.1f")")
                            Text("Pay: $\(shift.total_pay, specifier: "%.2f")")
                        }
                    }
                }
            } else {
                ProgressView()
            }
        }
        .navigationTitle("Pay")
        .toolbar {
            ToolbarItem(placement: .navigationBarTrailing) {
                Button("This Week") {
                    start = Date().startOfWeek
                    end = Date().endOfWeek
                    Task { await viewModel.fetch(start: start, end: end) }
                }
            }
        }
        .task { await viewModel.fetch(start: start, end: end) }
    }
}

private extension Date {
    var startOfWeek: Date {
        Calendar.current.date(from: Calendar.current.dateComponents([.yearForWeekOfYear, .weekOfYear], from: self))!
    }

    var endOfWeek: Date {
        Calendar.current.date(byAdding: .day, value: 6, to: startOfWeek) ?? self
    }
}
