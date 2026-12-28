// Turns on input sources by their ID, without opening System Settings.
import Carbon

for id in CommandLine.arguments.dropFirst() {
    let wanted = [kTISPropertyInputSourceID: id] as CFDictionary
    let found = TISCreateInputSourceList(wanted, true)?.takeRetainedValue() as? [TISInputSource] ?? []
    guard let source = found.first, TISEnableInputSource(source) == noErr else {
        print("could not turn on \(id)")
        exit(1)
    }
}
