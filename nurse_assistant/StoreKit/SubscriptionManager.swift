import Foundation
import StoreKit

@MainActor
final class SubscriptionManager: ObservableObject {
    @Published var currentProducts: [Product] = []
    private let api = APIClient.shared
    private var updatesTask: Task<Void, Never>?

    init() {
        updatesTask = listenForTransactions()
    }

    func loadProducts() async {
        do {
            currentProducts = try await Product.products(for: ["pro_monthly", "pro_yearly"])
        } catch {
            print("Product load failed: \(error)")
        }
    }

    func purchase(_ product: Product) async {
        do {
            let result = try await product.purchase()
            switch result {
            case .success(let verification):
                if case .verified(let transaction) = verification {
                    try await sendTransaction(transaction, productID: product.id)
                    await transaction.finish()
                }
            default:
                break
            }
        } catch {
            print("Purchase error: \(error)")
        }
    }

    private func sendTransaction(_ transaction: Transaction, productID: String) async throws {
        struct Payload: Encodable {
            let transaction_jws: String
            let product_id: String
        }
        _ = try await api.request(
            "subscriptions/verify",
            method: "POST",
            body: Payload(transaction_jws: transaction.jwsRepresentation ?? "", product_id: productID)
        ) as SubscriptionDTO
    }

    private func listenForTransactions() -> Task<Void, Never> {
        Task.detached { [weak self] in
            for await update in Transaction.updates {
                guard let self else { continue }
                if case .verified(let transaction) = update {
                    try? await self.sendTransaction(transaction, productID: transaction.productID)
                    await transaction.finish()
                }
            }
        }
    }
}

struct SubscriptionDTO: Decodable {
    let product_id: String
    let status: String
    let expires_at: Date
}
