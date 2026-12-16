import Capacitor
import Foundation
import UIKit

/// What the page cannot do on its own on an iPhone: send a Wake-on-LAN packet, and save
/// downloaded files where the Files app shows them (On My iPhone › DeskLink › Downloads).
@objc(DeskLinkNativePlugin)
public class DeskLinkNativePlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "DeskLinkNativePlugin"
    public let jsName = "DeskLinkNative"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "storeVersion", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "openStore", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "wake", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "saveStart", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "saveChunk", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "saveEnd", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "saveAbort", returnType: CAPPluginReturnPromise),
    ]

    private static let maxSaves = 4
    private static let maxSaveBytes: UInt64 = 4 * 1024 * 1024 * 1024
    private static let maxNameLength = 180

    private final class Save {
        let handle: FileHandle
        let url: URL
        var limit: UInt64
        var written: UInt64 = 0

        init(handle: FileHandle, url: URL, limit: UInt64) {
            self.handle = handle
            self.url = url
            self.limit = limit
        }
    }

    private let queue = DispatchQueue(label: "desklink.native.io")
    private var saves: [String: Save] = [:]

    // MARK: App Store version

    /// This version, and the one in the App Store once the app is published there.
    /// The App Store installs updates itself; the page only says that one is waiting.
    @objc func storeVersion(_ call: CAPPluginCall) {
        let installed = Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String ?? ""
        var parts = URLComponents(string: "https://itunes.apple.com/lookup")
        parts?.queryItems = [URLQueryItem(name: "bundleId", value: Bundle.main.bundleIdentifier ?? "")]
        guard let url = parts?.url else {
            call.resolve(["version": installed])
            return
        }
        let request = URLRequest(url: url, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 15)
        URLSession.shared.dataTask(with: request) { data, _, _ in
            var result: [String: Any] = ["version": installed]
            if let data = data,
               let answer = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
               let app = (answer["results"] as? [[String: Any]])?.first,
               let latest = app["version"] as? String, let id = app["trackId"] as? Int {
                result["latest"] = latest
                result["id"] = id
            }
            call.resolve(result)
        }.resume()
    }

    @objc func openStore(_ call: CAPPluginCall) {
        guard let id = call.getInt("id"), id > 0,
              let url = URL(string: "https://apps.apple.com/app/id\(id)") else {
            call.reject("bad_id")
            return
        }
        DispatchQueue.main.async {
            UIApplication.shared.open(url)
            call.resolve()
        }
    }

    // MARK: Wake-on-LAN

    static func magicPacket(_ mac: String) -> Data? {
        let digits = mac.filter { $0.isHexDigit }
        guard digits.count == 12 else { return nil }
        var address = [UInt8]()
        var index = digits.startIndex
        for _ in 0..<6 {
            let next = digits.index(index, offsetBy: 2)
            guard let byte = UInt8(digits[index..<next], radix: 16) else { return nil }
            address.append(byte)
            index = next
        }
        var packet = [UInt8](repeating: 0xFF, count: 6)
        for _ in 0..<16 { packet.append(contentsOf: address) }
        return Data(packet)
    }

    static func isIPv4(_ host: String) -> Bool {
        let parts = host.split(separator: ".", omittingEmptySubsequences: false)
        guard parts.count == 4 else { return false }
        return parts.allSatisfy { part in
            guard !part.isEmpty, part.count <= 3, part.allSatisfy({ $0.isNumber }), let value = Int(part) else { return false }
            return value <= 255 && (part.count == 1 || part.first != "0")
        }
    }

    @objc func wake(_ call: CAPPluginCall) {
        let host = call.getString("host") ?? "255.255.255.255"
        guard DeskLinkNativePlugin.isIPv4(host) else {
            call.reject("bad_host")
            return
        }
        guard let packet = DeskLinkNativePlugin.magicPacket(call.getString("mac") ?? "") else {
            call.reject("bad_mac")
            return
        }
        // A plain UDP socket: broadcast needs SO_BROADCAST, which Network.framework does not offer.
        queue.async {
            let socketFd = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP)
            guard socketFd >= 0 else {
                call.reject("send_failed")
                return
            }
            defer { Darwin.close(socketFd) }
            var on: Int32 = 1
            setsockopt(socketFd, SOL_SOCKET, SO_BROADCAST, &on, socklen_t(MemoryLayout<Int32>.size))
            var sent = false
            for port in [UInt16(9), UInt16(7)] {
                var address = sockaddr_in()
                address.sin_len = UInt8(MemoryLayout<sockaddr_in>.size)
                address.sin_family = sa_family_t(AF_INET)
                address.sin_port = port.bigEndian
                inet_pton(AF_INET, host, &address.sin_addr)
                for _ in 0..<3 {
                    let result = packet.withUnsafeBytes { bytes in
                        withUnsafePointer(to: &address) { pointer in
                            pointer.withMemoryRebound(to: sockaddr.self, capacity: 1) { target in
                                sendto(socketFd, bytes.baseAddress, packet.count, 0, target,
                                       socklen_t(MemoryLayout<sockaddr_in>.size))
                            }
                        }
                    }
                    if result >= 0 { sent = true }
                }
            }
            if sent { call.resolve() } else { call.reject("send_failed") }
        }
    }

    // MARK: Saving downloads

    static func safeName(_ raw: String?) -> String {
        var name = (raw ?? "").replacingOccurrences(of: "\\", with: "/")
        name = String(name.split(separator: "/", omittingEmptySubsequences: false).last ?? "")
        let banned = CharacterSet(charactersIn: "<>:\"|?*").union(.controlCharacters)
        name = String(name.unicodeScalars.filter { !banned.contains($0) }).trimmingCharacters(in: .whitespaces)
        if name.isEmpty || name.hasPrefix(".") { name = "file" + name }
        return String(name.prefix(maxNameLength))
    }

    private func downloadsFolder() throws -> URL {
        let documents = try FileManager.default.url(for: .documentDirectory, in: .userDomainMask,
                                                    appropriateFor: nil, create: true)
        let folder = documents.appendingPathComponent("Downloads", isDirectory: true)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        return folder
    }

    private func freeURL(in folder: URL, for name: String) -> URL {
        var url = folder.appendingPathComponent(name)
        let stem = (name as NSString).deletingPathExtension
        let ext = (name as NSString).pathExtension
        var number = 1
        while FileManager.default.fileExists(atPath: url.path) {
            let numbered = "\(stem) (\(number))" + (ext.isEmpty ? "" : ".\(ext)")
            url = folder.appendingPathComponent(numbered)
            number += 1
        }
        return url
    }

    private func discard(_ save: Save) {
        try? save.handle.close()
        try? FileManager.default.removeItem(at: save.url)
    }

    @objc func saveStart(_ call: CAPPluginCall) {
        let name = DeskLinkNativePlugin.safeName(call.getString("name"))
        let declared = call.getDouble("size")
        queue.async {
            guard self.saves.count < DeskLinkNativePlugin.maxSaves else {
                call.reject("busy")
                return
            }
            do {
                let url = self.freeURL(in: try self.downloadsFolder(), for: name)
                guard FileManager.default.createFile(atPath: url.path, contents: nil) else {
                    call.reject("io")
                    return
                }
                let handle = try FileHandle(forWritingTo: url)
                var limit = DeskLinkNativePlugin.maxSaveBytes
                if let declared = declared, declared >= 0, declared < Double(limit) {
                    limit = UInt64(declared)
                }
                let id = UUID().uuidString
                self.saves[id] = Save(handle: handle, url: url, limit: limit)
                call.resolve(["id": id])
            } catch {
                call.reject("io")
            }
        }
    }

    @objc func saveChunk(_ call: CAPPluginCall) {
        let id = call.getString("id") ?? ""
        let data = Data(base64Encoded: call.getString("data") ?? "") ?? Data()
        queue.async {
            guard let save = self.saves[id] else {
                call.reject("bad_id")
                return
            }
            if save.written + UInt64(data.count) > save.limit {
                self.saves.removeValue(forKey: id)
                self.discard(save)
                call.reject("too_large")
                return
            }
            do {
                try save.handle.write(contentsOf: data)
                save.written += UInt64(data.count)
                call.resolve()
            } catch {
                call.reject("io")
            }
        }
    }

    @objc func saveEnd(_ call: CAPPluginCall) {
        let id = call.getString("id") ?? ""
        queue.async {
            guard let save = self.saves.removeValue(forKey: id) else {
                call.reject("bad_id")
                return
            }
            do {
                try save.handle.close()
                call.resolve(["path": "DeskLink/Downloads/" + save.url.lastPathComponent])
            } catch {
                call.reject("io")
            }
        }
    }

    @objc func saveAbort(_ call: CAPPluginCall) {
        let id = call.getString("id") ?? ""
        queue.async {
            if let save = self.saves.removeValue(forKey: id) {
                self.discard(save)
            }
            call.resolve()
        }
    }
}
