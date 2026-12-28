// ui: see and control apps on this Mac from the terminal or over SSH.
// Whatever runs it needs Accessibility. For SSH that is /usr/libexec/sshd-keygen-wrapper.
import AppKit
import ApplicationServices

let usage = """
ui list <app>                     what is on screen in that app, with positions
ui press <app> <text> [n]         press the button, switch or row with that text
ui set <app> <field> <text>       fill in a text field without using the keyboard
ui click <x> <y>                  click at a point
ui drag <x1> <y1> <x2> <y2>       drag from one point to another
ui scroll <x> <y> <lines>         scroll at a point, negative goes down
ui type <text>                    type text
ui key <key>                      press a key, for example return, escape, cmd+shift+g
"""

// Some apps have items that contain each other, or thousands of them. Without these limits, one look at such an app
// filled 65 GB of memory in a day.
let mostItems = 20_000
let longestText = 500
let longestLook: TimeInterval = 8
let longestAnswer: Float = 2  // seconds that one app may take for one question
let longestRun: UInt32 = 15  // after this the system ends the program, even if it hangs

func attribute(_ element: AXUIElement, _ name: String) -> AnyObject? {
    var value: AnyObject?
    return AXUIElementCopyAttributeValue(element, name as CFString, &value) == .success ? value : nil
}

func text(_ element: AXUIElement, _ name: String) -> String { (attribute(element, name) as? String) ?? "" }

struct Item {
    let element: AXUIElement
    let role: String
    let label: String
    let value: String
    let frame: CGRect
}

func item(_ element: AXUIElement) -> Item {
    var origin = CGPoint.zero, size = CGSize.zero
    if let value = attribute(element, "AXPosition") { AXValueGetValue(value as! AXValue, .cgPoint, &origin) }
    if let value = attribute(element, "AXSize") { AXValueGetValue(value as! AXValue, .cgSize, &size) }
    let names = ["AXTitle", "AXDescription", "AXIdentifier", "AXPlaceholderValue"]
    let label = names.map { String(text(element, $0).prefix(longestText)) }.filter { !$0.isEmpty }
    let value = attribute(element, "AXValue").map { "\($0)" } ?? ""
    return Item(element: element, role: text(element, "AXRole"), label: label.joined(separator: " / "),
                value: String(value.prefix(120)), frame: CGRect(origin: origin, size: size))
}

/// Two of these are equal when they are the same thing on the screen.
struct Identity: Hashable {
    let element: AXUIElement
    static func == (a: Identity, b: Identity) -> Bool { CFEqual(a.element, b.element) }
    func hash(into hasher: inout Hasher) { hasher.combine(CFHash(element)) }
}

/// Everything inside these, from top to bottom, and each thing once.
func everything(in roots: [AXUIElement]) -> [Item] {
    let end = Date().addingTimeInterval(longestLook)
    var waiting = Array(roots.reversed())
    var seen = Set<Identity>()
    var items: [Item] = []
    while let element = waiting.popLast() {
        guard seen.insert(Identity(element: element)).inserted else { continue }
        guard items.count < mostItems, Date() < end else {
            complain("this is only a part, because there is too much on screen")
            break
        }
        items.append(item(element))
        let children = (attribute(element, "AXChildren") as? [AXUIElement]) ?? []
        waiting += children.prefix(mostItems).reversed()
    }
    return items
}

func windows(of name: String) -> [Item] {
    guard let app = NSWorkspace.shared.runningApplications.first(where: { $0.localizedName == name || $0.bundleIdentifier == name })
    else { fail("\(name) is not running") }
    alarm(longestRun)
    AXUIElementSetMessagingTimeout(AXUIElementCreateSystemWide(), longestAnswer)
    let root = AXUIElementCreateApplication(app.processIdentifier)
    AXUIElementSetAttributeValue(root, "AXManualAccessibility" as CFString, kCFBooleanTrue)  // Electron apps
    return everything(in: (attribute(root, "AXWindows") as? [AXUIElement]) ?? [])
}

func complain(_ message: String) {
    FileHandle.standardError.write((message + "\n").data(using: .utf8)!)
}

func fail(_ message: String) -> Never {
    complain(message)
    exit(1)
}

func mouse(_ type: CGEventType, _ point: CGPoint) {
    CGEvent(mouseEventSource: nil, mouseType: type, mouseCursorPosition: point, mouseButton: .left)?.post(tap: .cghidEventTap)
    usleep(30_000)
}

func click(_ point: CGPoint) {
    mouse(.mouseMoved, point); usleep(150_000)
    mouse(.leftMouseDown, point); usleep(60_000)
    mouse(.leftMouseUp, point)
}

func drag(_ from: CGPoint, _ to: CGPoint) {
    mouse(.mouseMoved, from); usleep(200_000)
    mouse(.leftMouseDown, from); usleep(200_000)
    for step in 1...40 {
        let part = CGFloat(step) / 40
        mouse(.leftMouseDragged, CGPoint(x: from.x + (to.x - from.x) * part, y: from.y + (to.y - from.y) * part))
    }
    usleep(700_000)
    mouse(.leftMouseUp, to)
}

func type(_ string: String) {
    for character in string.utf16 {
        for down in [true, false] {
            let event = CGEvent(keyboardEventSource: nil, virtualKey: 0, keyDown: down)
            var unit = character
            event?.keyboardSetUnicodeString(stringLength: 1, unicodeString: &unit)
            event?.post(tap: .cghidEventTap)
            usleep(12_000)
        }
    }
}

let keyCodes: [String: CGKeyCode] = ["return": 36, "tab": 48, "space": 49, "escape": 53, "delete": 51, "left": 123, "right": 124,
                                     "down": 125, "up": 126, "a": 0, "c": 8, "g": 5, "l": 37, "n": 45, "q": 12, "r": 15, "t": 17, "v": 9, "w": 13]
let modifiers: [String: CGEventFlags] = ["cmd": .maskCommand, "shift": .maskShift, "ctrl": .maskControl, "alt": .maskAlternate]

func key(_ combination: String) {
    let parts = combination.split(separator: "+").map(String.init)
    guard let code = keyCodes[parts.last!] else { fail("unknown key \(combination)") }
    let flags = parts.dropLast().reduce(CGEventFlags()) { $0.union(modifiers[$1] ?? []) }
    for down in [true, false] {
        let event = CGEvent(keyboardEventSource: nil, virtualKey: code, keyDown: down)
        event?.flags = flags
        event?.post(tap: .cghidEventTap)
        usleep(40_000)
    }
}

let arguments = Array(CommandLine.arguments.dropFirst())
let numbers = arguments.dropFirst().compactMap { Double($0) }.map { CGFloat($0) }
guard AXIsProcessTrusted() else { fail("not allowed yet: turn on Accessibility for the app or SSH session running this") }

switch arguments.first {
case "list" where arguments.count == 2:
    for found in windows(of: arguments[1]) where !(found.label + found.value).isEmpty {
        let at = found.frame
        print("\(found.role.dropFirst(2)) [\(found.label)] \(found.value) @ \(Int(at.midX)),\(Int(at.midY)) \(Int(at.width))x\(Int(at.height))")
    }
case "press" where arguments.count >= 3:
    let matches = windows(of: arguments[1]).filter { ($0.label + " " + $0.value).contains(arguments[2]) && $0.role != "AXWindow" }
    let index = arguments.count > 3 ? Int(arguments[3])! : 0
    guard index < matches.count else { fail("nothing called \(arguments[2])") }
    let target = matches[index]
    if AXUIElementPerformAction(target.element, kAXPressAction as CFString) != .success {
        click(CGPoint(x: target.frame.midX, y: target.frame.midY))
    }
    print("pressed \(target.role.dropFirst(2)) [\(target.label)] \(target.value)")
case "set" where arguments.count == 4:
    guard let target = windows(of: arguments[1]).first(where: { $0.role.hasPrefix("AXText") && $0.label.contains(arguments[2]) })
    else { fail("no text field called \(arguments[2])") }
    AXUIElementSetAttributeValue(target.element, kAXFocusedAttribute as CFString, kCFBooleanTrue)
    let result = AXUIElementSetAttributeValue(target.element, kAXValueAttribute as CFString, arguments[3] as CFString)
    guard result == .success else { fail("could not fill in \(arguments[2])") }
case "click" where numbers.count == 2: click(CGPoint(x: numbers[0], y: numbers[1]))
case "drag" where numbers.count == 4: drag(CGPoint(x: numbers[0], y: numbers[1]), CGPoint(x: numbers[2], y: numbers[3]))
case "scroll" where numbers.count == 3:
    mouse(.mouseMoved, CGPoint(x: numbers[0], y: numbers[1])); usleep(150_000)
    CGEvent(scrollWheelEvent2Source: nil, units: .line, wheelCount: 1, wheel1: Int32(numbers[2]), wheel2: 0, wheel3: 0)?.post(tap: .cghidEventTap)
case "type" where arguments.count == 2: type(arguments[1])
case "key" where arguments.count == 2: key(arguments[1])
default: print(usage)
}
