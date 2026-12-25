// Grant Permissions: one window listing every app that needs a privacy permission.
// Each row opens the right System Settings pane; app tiles drag straight into its list.
import SwiftUI
import AppKit

struct Target: Identifiable {
    let id = UUID()
    let name: String
    let path: String
    var note: String = ""
    var url: URL { URL(fileURLWithPath: (path as NSString).expandingTildeInPath).resolvingSymlinksInPath() }
    var rawPath: String { (path as NSString).expandingTildeInPath }
    var exists: Bool { FileManager.default.fileExists(atPath: url.path) }
    var client: String { Bundle(url: url)?.bundleIdentifier ?? url.path }
}

struct Pane: Identifiable {
    let id: String          // System Settings anchor
    let title: String
    let service: String     // TCC service name
    let why: String
    let targets: [Target]
}

let rex = Target(name: "Rex", path: "/Applications/Rex.app")
let rexServer = Target(name: "Rex Server", path: "~/Library/Application Support/com.superlogical.rex/RexServer/Versions/Current/Rex Server.app", note: "the part of Rex that runs your terminals and agents; appears after Rex has been opened once")
let kitty = Target(name: "kitty", path: "/Applications/kitty.app")
let terminal = Target(name: "Terminal", path: "/System/Applications/Utilities/Terminal.app")
let codex = Target(name: "ChatGPT (Codex)", path: "/Applications/ChatGPT.app")
let codexCU = Target(name: "Codex Computer Use", path: "~/.codex/computer-use/Codex Computer Use.app", note: "appears after computer use is set up in Codex")
let claude = Target(name: "Claude", path: "/Applications/Claude.app")
let aero = Target(name: "AeroSpace", path: "/Applications/AeroSpace.app")
let raycast = Target(name: "Raycast", path: "/Applications/Raycast.app")
let homerow = Target(name: "Homerow", path: "/Applications/Homerow.app")
let shottr = Target(name: "Shottr", path: "/Applications/Shottr.app")
let clop = Target(name: "Clop", path: "/Applications/Clop.app")
let control = Target(name: "Control", path: "/Applications/Control.app")
let sketchybar = Target(name: "sketchybar", path: "/opt/homebrew/opt/sketchybar/bin/sketchybar", note: "only for menu bar item mirroring")
let borders = Target(name: "borders", path: "/Applications/borders.app", note: "draws the window borders")
let sshd = Target(name: "SSH sessions", path: "/usr/libexec/sshd-keygen-wrapper", note: "lets commands sent over SSH from your other Macs do this")
let chrome = Target(name: "Chrome", path: "/Applications/Google Chrome.app", note: "needed for the Cmd+S vertical tabs toggle")

let panes: [Pane] = [
    Pane(id: "Privacy_AllFiles", title: "Full Disk Access", service: "kTCCServiceSystemPolicyAllFiles", why: "Terminals and SSH reading protected folders. SSH sessions first: this window reads what is granted through it.",
         targets: [sshd, rex, rexServer, kitty, raycast, codex]),
    Pane(id: "Privacy_Accessibility", title: "Accessibility", service: "kTCCServiceAccessibility", why: "Move windows, read UI, send clicks and keys.",
         targets: [chrome, aero, borders, raycast, homerow, rex, rexServer, kitty, shottr, clop, control, codex, codexCU, claude, sshd]),
    Pane(id: "Privacy_ScreenCapture", title: "Screen Recording", service: "kTCCServiceScreenCapture", why: "Screenshots, remote control, computer use.",
         targets: [shottr, aero, rex, rexServer, kitty, control, codex, codexCU, claude, raycast, homerow, sketchybar]),
    Pane(id: "Privacy_ListenEvent", title: "Input Monitoring", service: "kTCCServiceListenEvent", why: "Global hotkeys and keyboard navigation.",
         targets: [homerow, rex, kitty, control]),
    Pane(id: "Privacy_DevTools", title: "Developer Tools", service: "kTCCServiceDeveloperTool", why: "Lets terminals run unsigned builds without Gatekeeper checks.",
         targets: [rex, kitty, terminal]),
    Pane(id: "Privacy_AppBundles", title: "App Management", service: "kTCCServiceSystemPolicyAppBundles", why: "Lets agents update and replace apps.",
         targets: [codex, rexServer]),
    Pane(id: "Privacy_Bluetooth", title: "Bluetooth", service: "kTCCServiceBluetoothAlways", why: "Moving Magic keyboards, mice and trackpads between Macs.",
         targets: [sshd, rex, kitty]),
]

// A transparent view that starts a file drag for one or more URLs.
final class DragView: NSView, NSDraggingSource {
    var urls: [URL] = []
    func draggingSession(_ session: NSDraggingSession, sourceOperationMaskFor context: NSDraggingContext) -> NSDragOperation {
        [.copy, .link, .generic]
    }
    // Dragging has to work while System Settings is in front.
    override func acceptsFirstMouse(for event: NSEvent?) -> Bool { true }
    override func mouseDown(with event: NSEvent) {}
    override func mouseDragged(with event: NSEvent) {
        let p = convert(event.locationInWindow, from: nil)
        let items: [NSDraggingItem] = urls.enumerated().map { i, u in
            let item = NSDraggingItem(pasteboardWriter: u as NSURL)
            let icon = NSWorkspace.shared.icon(forFile: u.path)
            icon.size = NSSize(width: 44, height: 44)
            item.setDraggingFrame(NSRect(x: p.x - 22 + CGFloat(i * 8), y: p.y - 22 - CGFloat(i * 8), width: 44, height: 44), contents: icon)
            return item
        }
        if !items.isEmpty { beginDraggingSession(with: items, event: event, source: self) }
    }
}

struct DragSource: NSViewRepresentable {
    let urls: [URL]
    func makeNSView(context: Context) -> DragView { let v = DragView(); v.urls = urls; return v }
    func updateNSView(_ v: DragView, context: Context) { v.urls = urls }
}

final class Status: ObservableObject {
    @Published var granted: Set<String> = []     // "Permission|client"
    @Published var readable = false
    @Published var tick = 0                       // forces a rescan of which apps exist
    private var timer: Timer?
    func start() {
        refresh()
        timer = Timer.scheduledTimer(withTimeInterval: 4, repeats: true) { [weak self] _ in self?.refresh() }
    }
    // Reads both TCC databases through a local SSH session: SSH sessions hold Full Disk Access,
    // so this app needs no grant of its own and keeps working after it is rebuilt.
    func refresh() {
        tick += 1
        DispatchQueue.global().async {
            let q = "select service||'|'||client from access where auth_value >= 2"
            let cmd = "for d in '/Library/Application Support/com.apple.TCC/TCC.db' \"$HOME/Library/Application Support/com.apple.TCC/TCC.db\"; do [ -f \"$d\" ] || continue; /usr/bin/sqlite3 \"$d\" \"\(q)\" || exit 9; done"
            let p = Process()
            p.executableURL = URL(fileURLWithPath: "/usr/bin/ssh")
            p.arguments = ["-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=accept-new", "-o", "ConnectTimeout=4", "localhost", cmd]
            let out = Pipe(); p.standardOutput = out; p.standardError = Pipe()
            guard (try? p.run()) != nil else { return }
            let data = out.fileHandleForReading.readDataToEndOfFile()
            p.waitUntilExit()
            let ok = p.terminationStatus == 0
            let lines = String(data: data, encoding: .utf8)?.split(separator: "\n").map(String.init) ?? []
            DispatchQueue.main.async { if ok { self.granted = Set(lines) }; self.readable = ok }
        }
    }
    func has(_ pane: Pane, _ t: Target) -> Bool {
        granted.contains("\(pane.service)|\(t.client)") || granted.contains("\(pane.service)|\(t.rawPath)")
    }
}

struct Tile: View {
    let target: Target
    let pane: Pane
    @ObservedObject var status: Status
    var body: some View {
        let exists = target.exists
        let ok = status.has(pane, target)
        VStack(spacing: 4) {
            ZStack(alignment: .bottomTrailing) {
                Image(nsImage: exists ? NSWorkspace.shared.icon(forFile: target.url.path) : NSWorkspace.shared.icon(for: .application))
                    .resizable().frame(width: 44, height: 44).opacity(exists ? 1 : 0.3)
                if ok { Image(systemName: "checkmark.circle.fill").foregroundColor(.green).background(Circle().fill(Color(nsColor: .windowBackgroundColor))) }
            }
            Text(target.name).font(.system(size: 11)).lineLimit(2).multilineTextAlignment(.center)
            if !exists { Text("not installed").font(.system(size: 9)).foregroundColor(.secondary) }
        }
        .frame(width: 92, height: 86)
        .background(RoundedRectangle(cornerRadius: 8).fill(Color.primary.opacity(ok ? 0.03 : 0.07)))
        .overlay(exists ? DragSource(urls: [target.url]) : nil)
        .help(exists ? (target.note.isEmpty ? "Drag into the list in System Settings" : target.note) : target.note)
    }
}

struct PaneRow: View {
    let pane: Pane
    @ObservedObject var status: Status
    var body: some View {
        let present = pane.targets.filter { $0.exists }
        let pending = present.filter { !status.has(pane, $0) }
        VStack(alignment: .leading, spacing: 8) {
            HStack(alignment: .firstTextBaseline) {
                Text(pane.title).font(.system(size: 15, weight: .semibold))
                Text(pane.why).font(.system(size: 12)).foregroundColor(.secondary).lineLimit(1)
                Spacer()
                if status.readable {
                    Text(pending.isEmpty ? "all granted" : "\(pending.count) to go").font(.system(size: 12)).foregroundColor(pending.isEmpty ? .green : .orange)
                }
                Button("Open in System Settings") {
                    NSWorkspace.shared.open(URL(string: "x-apple.systempreferences:com.apple.preference.security?\(pane.id)")!)
                }
            }
            ScrollView(.horizontal, showsIndicators: false) { HStack(alignment: .top, spacing: 8) {
                let all = status.readable ? pending : present
                if all.count > 1 {
                    VStack(spacing: 4) {
                        Image(systemName: "square.stack.3d.up.fill").font(.system(size: 30)).frame(width: 44, height: 44)
                        Text(status.readable ? "Drag the \(all.count) remaining" : "Drag all \(all.count)").font(.system(size: 11, weight: .medium)).multilineTextAlignment(.center)
                    }
                    .frame(width: 92, height: 86)
                    .background(RoundedRectangle(cornerRadius: 8).strokeBorder(Color.accentColor, style: StrokeStyle(lineWidth: 1.5, dash: [5, 3])))
                    .overlay(DragSource(urls: all.map { $0.url }))
                    .help("Drag this stack into the list to add them in one go")
                }
                ForEach(status.readable ? pane.targets.filter { !$0.exists || !status.has(pane, $0) } : pane.targets) { t in Tile(target: t, pane: pane, status: status) }
                if status.readable && pending.isEmpty && pane.targets.allSatisfy({ $0.exists }) { Text("Nothing to do here.").font(.system(size: 12)).foregroundColor(.secondary).padding(.vertical, 30) }
            } }
        }
        .padding(12)
        .background(RoundedRectangle(cornerRadius: 10).fill(Color(nsColor: .controlBackgroundColor)))
    }
}

struct ContentView: View {
    @StateObject var status = Status()
    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 12) {
                Text("For each row: click Open in System Settings, then drag the tiles (or the dashed stack) into the list that appears and switch them on. macOS asks for your password or Touch ID once per pane.")
                    .font(.system(size: 12)).foregroundColor(.secondary).fixedSize(horizontal: false, vertical: true)
                if !status.readable {
                    Text("Cannot read what is granted yet. Give SSH sessions Full Disk Access (first row) and keep Remote Login on.")
                        .font(.system(size: 12)).foregroundColor(.orange).fixedSize(horizontal: false, vertical: true)
                }
                ForEach(panes) { PaneRow(pane: $0, status: status) }
                Text("Automation (one app controlling another) cannot be granted ahead of time. macOS asks the first time it happens; click Allow.")
                    .font(.system(size: 12)).foregroundColor(.secondary)
            }.padding(16)
        }
        .frame(minWidth: 760, minHeight: 640)
        .onAppear { status.start() }
        .id(status.tick / 1000)
    }
}

@main
struct GrantPermissionsApp: App {
    var body: some Scene {
        WindowGroup("Grant Permissions") { ContentView() }
    }
}
