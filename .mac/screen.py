"""Look at and change what macOS shows right now.

`defaults write` only changes the saved setting. The running system does not notice, which
is why the bar used to sit 30 pixels too low on every new Mac. These calls change it live,
and unlike System Events they need no permission pop-up.
"""
import ctypes

FRAMEWORKS = "/System/Library/Frameworks"
sky = ctypes.CDLL("/System/Library/PrivateFrameworks/SkyLight.framework/SkyLight")
text = ctypes.CDLL(f"{FRAMEWORKS}/CoreText.framework/CoreText")
core = ctypes.CDLL(f"{FRAMEWORKS}/CoreFoundation.framework/CoreFoundation")

UTF8 = 0x08000100
core.CFStringCreateWithCString.restype = ctypes.c_void_p
core.CFStringCreateWithCString.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_uint32]
core.CFStringGetCString.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_long, ctypes.c_uint32]
text.CTFontCreateWithName.restype = ctypes.c_void_p
text.CTFontCreateWithName.argtypes = [ctypes.c_void_p, ctypes.c_double, ctypes.c_void_p]
text.CTFontCopyFamilyName.restype = ctypes.c_void_p
text.CTFontCopyFamilyName.argtypes = [ctypes.c_void_p]


def menu_bar_hides():
    hides = ctypes.c_bool()
    sky.SLSGetMenuBarAutohideEnabled(sky.SLSMainConnectionID(), ctypes.byref(hides))
    return hides.value


def hide_menu_bar():
    sky.SLSSetMenuBarAutohideEnabled(sky.SLSMainConnectionID(), True)


def is_dark():
    return bool(sky.SLSGetAppearanceThemeLegacy())


def go_dark():
    sky.SLSSetAppearanceThemeLegacy(True)


def font_loads(family):
    """macOS quietly uses Helvetica when it cannot find a font."""
    name = core.CFStringCreateWithCString(None, family.encode(), UTF8)
    used = text.CTFontCopyFamilyName(text.CTFontCreateWithName(name, 14.0, None))
    buffer = ctypes.create_string_buffer(200)
    core.CFStringGetCString(used, buffer, 200, UTF8)
    return buffer.value.decode() == family
