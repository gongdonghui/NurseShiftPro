import SwiftUI

struct AddShiftView: View {
    @StateObject private var viewModel = ShiftFormViewModel()
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        Form {
            Picker("Type", selection: $viewModel.shiftType) {
                ForEach(ShiftType.allCases) { type in
                    Text(type.title).tag(type)
                }
            }
            DatePicker("Start", selection: $viewModel.startAt)
            DatePicker("End", selection: $viewModel.endAt)
            TextField("Location", text: $viewModel.locationName)
            TextField("Notes", text: $viewModel.notes)
            Button("Save Shift") {
                Task {
                    try? await viewModel.save()
                    dismiss()
                }
            }
        }
        .navigationTitle("Add Shift")
    }
}
