"""Every macOS setting: (where, name, value). Change a value here, then run `mac up settings`."""
from helpers import HOME

ALL_APPS = "NSGlobalDomain"
DOCK = "com.apple.dock"
FINDER = "com.apple.finder"
TILING = "com.apple.WindowManager"
TRACKPAD = "com.apple.AppleMultitouchTrackpad"
BLUETOOTH_TRACKPAD = "com.apple.driver.AppleBluetoothMultitouch.trackpad"
MOUSE = "com.apple.AppleMultitouchMouse"
BLUETOOTH_MOUSE = "com.apple.driver.AppleBluetoothMultitouch.mouse"

SETTINGS = [
    # Look
    (ALL_APPS, "AppleInterfaceStyle", "Dark"),
    (ALL_APPS, "_HIHideMenuBar", True),                    # sketchybar takes its place
    (ALL_APPS, "AppleMenuBarVisibleInFullscreen", False),
    (ALL_APPS, "SLSMenuBarUseBlurredAppearance", True),    # also clicked in steps/settings.py, or nothing happens

    # Keyboard
    (ALL_APPS, "KeyRepeat", 2),
    (ALL_APPS, "InitialKeyRepeat", 15),
    (ALL_APPS, "ApplePressAndHoldEnabled", False),         # holding a key repeats it
    (ALL_APPS, "AppleKeyboardUIMode", 2),                  # Tab reaches every control
    (ALL_APPS, "NSAutomaticCapitalizationEnabled", False),
    (ALL_APPS, "NSAutomaticPeriodSubstitutionEnabled", False),
    (ALL_APPS, "NSAutomaticQuoteSubstitutionEnabled", False),
    (ALL_APPS, "NSAutomaticDashSubstitutionEnabled", False),
    ("com.apple.HIToolbox", "AppleFnUsageType", 1),        # Fn switches input source

    # Mouse and trackpad
    (ALL_APPS, "com.apple.swipescrolldirection", False),   # natural scrolling off
    (ALL_APPS, "com.apple.mouse.scaling", 0.6875),         # mouse speed
    (ALL_APPS, "com.apple.trackpad.forceClick", False),
    (TRACKPAD, "Clicking", True),                          # tap to click
    (BLUETOOTH_TRACKPAD, "Clicking", True),
    (MOUSE, "MouseButtonMode", "TwoButton"),
    (BLUETOOTH_MOUSE, "MouseButtonMode", "TwoButton"),

    # Sound
    (ALL_APPS, "com.apple.sound.uiaudio.enabled", 0),
    (ALL_APPS, "com.apple.sound.beep.feedback", 0),

    # Dock
    (DOCK, "orientation", "right"),
    (DOCK, "autohide", True),
    (DOCK, "autohide-delay", 10000.0),                     # so it never shows
    (DOCK, "tilesize", 65),
    (DOCK, "mru-spaces", False),                           # keep spaces in order, for AeroSpace
    (DOCK, "expose-group-apps", True),
    (DOCK, "wvous-tl-corner", 1),                          # hot corners: 1 is off
    (DOCK, "wvous-bl-corner", 1),
    (DOCK, "wvous-br-corner", 1),
    (DOCK, "wvous-tr-corner", 12),                         # 12 is Notification Centre
    (ALL_APPS, "AppleSpacesSwitchOnActivate", False),

    # Window tiling off, AeroSpace does it
    (TILING, "EnableTilingByEdgeDrag", False),
    (TILING, "EnableTopTilingByEdgeDrag", False),
    (TILING, "EnableTilingOptionAccelerator", False),

    # Finder
    (ALL_APPS, "AppleShowAllExtensions", True),
    (FINDER, "AppleShowAllFiles", True),
    (FINDER, "ShowPathbar", True),
    (FINDER, "FXPreferredViewStyle", "Nlsv"),              # list view
    (FINDER, "FXDefaultSearchScope", "SCcf"),              # search the current folder
    (FINDER, "_FXSortFoldersFirst", True),
    (FINDER, "ShowRemovableMediaOnDesktop", False),
    (FINDER, "ShowMountedServersOnDesktop", False),
    (FINDER, "NewWindowTarget", "PfLo"),                   # new windows open Downloads
    (FINDER, "NewWindowTargetPath", f"file://{HOME}/Downloads/"),

    # Menu bar items
    ("com.apple.menuextra.clock", "ShowSeconds", True),
    ("com.apple.controlcenter", "AutoHideMenuBarOption", 0),  # macOS 27: always hide the menu bar
    ("com.apple.TextInputMenu", "visible", True),
    ("com.apple.Siri", "StatusMenuVisible", False),
]

# macOS keeps these separately for each Mac.
SETTINGS_THIS_MAC = [
    ("com.apple.controlcenter", "Bluetooth", 2),
    ("com.apple.controlcenter", "ScreenMirroring", 16),
]

# The only apps in the Dock, in this order.
DOCK_APPS = [
    "/Applications/Rex.app",
    "/Applications/Google Chrome.app",
    "/System/Applications/Messages.app",
    "/System/Applications/System Settings.app",
    "/Applications/kitty.app",
]
