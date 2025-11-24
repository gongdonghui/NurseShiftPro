import Foundation

final class APIClient: ObservableObject {
    static let shared = APIClient()
    private init() {}

    private let baseURL = URL(string: "// TODO: backend base URL")!
    @Published var accessToken: String?
    private var refreshToken: String?

    func setTokens(access: String, refresh: String) {
        accessToken = access
        refreshToken = refresh
    }

    func request<T: Decodable>(_ path: String, method: String = "GET", body: Encodable? = nil) async throws -> T {
        var request = URLRequest(url: baseURL.appendingPathComponent(path))
        request.httpMethod = method
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        if let token = accessToken {
            request.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        if let body = body {
            request.httpBody = try JSONEncoder().encode(body)
        }
        let (data, response) = try await URLSession.shared.data(for: request)
        guard let http = response as? HTTPURLResponse, http.statusCode < 400 else {
            throw URLError(.badServerResponse)
        }
        let decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .iso8601
        return try decoder.decode(T.self, from: data)
    }

    func anonymousLogin(name: String) async throws -> UserDTO {
        struct Payload: Encodable { let display_name: String }
        struct Response: Decodable {
            let access_token: String
            let refresh_token: String
            let user: UserDTO
        }
        let response: Response = try await request(
            "auth/anonymous",
            method: "POST",
            body: Payload(display_name: name)
        )
        setTokens(access: response.access_token, refresh: response.refresh_token)
        return response.user
    }
}
