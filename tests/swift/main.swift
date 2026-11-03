import Foundation

// Plain test executable (Command Line Tools have no XCTest): catalog decoding, request shape,
// and a real UDP round trip against tests/fake_live.py.

var failures = 0
func check(_ condition: Bool, _ label: String) {
    print("\(condition ? "PASS" : "FAIL") \(label)")
    if !condition { failures += 1 }
}

let root = URL(fileURLWithPath: CommandLine.arguments[1])
let testPort: UInt16 = 47599
let silentPort: UInt16 = 47598

guard let catalog = LiveDeviceCatalog.load(from: root.appendingPathComponent("catalog/m4l-devices.json")) else {
    print("FAIL catalog decodes"); exit(1)
}
check(catalog.port == 47500, "catalog port")
check(catalog.devices(for: "analogRytm").map(\.name) == ["Rytm Switcher", "AVO BOP", "AVO BOP Out"], "Rytm devices in order")
check(catalog.devices(for: "octatrack").count == 3, "three Octatrack devices")
check(catalog.devices(for: "deluge").isEmpty, "no Deluge device")
check(catalog.fileURL(of: catalog.devices[0]).path.hasPrefix(NSHomeDirectory() + "/Music/Music Production/Samples/User Library/Presets/"),
      "file URL expands the library root")
check(LiveDeviceCatalog.load(from: root.appendingPathComponent("nope.json")) == nil, "missing catalog is nil")

let switcher = catalog.devices[0]
let request = LiveLoaderClient.request(for: switcher, target: .selectedTrack, id: "abc")
let fields = (try? JSONSerialization.jsonObject(with: request)) as? [String: String] ?? [:]
check(fields == ["id": "abc", "op": "load", "path": switcher.path, "kind": "midi", "target": "selected"], "request fields")

let server = Process()
server.executableURL = URL(fileURLWithPath: "/usr/bin/env")
server.arguments = ["python3", root.appendingPathComponent("tests/fake_live.py").path, String(testPort), "2"]
let output = Pipe()
server.standardOutput = output
try server.run()
_ = output.fileHandleForReading.availableData  // "ready": the socket is bound

let slicer = catalog.devices.first { $0.name == "Octatrack Slicer" }!
check(LiveLoaderClient.load(slicer, target: .newTrack, port: testPort) == .loaded("audio new \(slicer.path)"), "load round trip")
let missing = LiveDevice(name: "Gone", path: "Missing/Gone.amxd", kind: "midi", hardware: [])
if case .refused = LiveLoaderClient.load(missing, target: .newTrack, port: testPort) { check(true, "refusal passes through") }
else { check(false, "refusal passes through") }
server.waitUntilExit()

let started = Date()
check(LiveLoaderClient.load(switcher, target: .newTrack, port: silentPort) == .noAnswer, "no server = noAnswer")
check(Date().timeIntervalSince(started) < LiveLoaderClient.timeout + 1, "noAnswer within the timeout")

print(failures == 0 ? "all checks passed" : "\(failures) checks failed")
exit(failures == 0 ? 0 : 1)
