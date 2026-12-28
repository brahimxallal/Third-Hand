"""Work with the window of Ableton Live on Windows: close it the way a click on its X does, and open its settings."""

import ctypes
import sys
import time

CONTROL, COMMA, ALT, NOTHING, UP = 0x11, 0xBC, 0x12, 0xE8, 2  # No keyboard has the key NOTHING.


def _user32():
    from ctypes import wintypes
    user = ctypes.WinDLL("user32", use_last_error=True)
    user.GetWindowThreadProcessId.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.DWORD))
    user.GetWindow.argtypes, user.GetWindow.restype = (wintypes.HWND, wintypes.UINT), wintypes.HWND
    user.GetForegroundWindow.restype = wintypes.HWND
    user.GetWindowRect.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.RECT))
    user.PostMessageW.argtypes = (wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
    user.ShowWindow.argtypes = (wintypes.HWND, ctypes.c_int)
    user.keybd_event.argtypes, user.keybd_event.restype = (wintypes.BYTE, wintypes.BYTE, wintypes.DWORD, ctypes.c_size_t), None
    for ask in (user.IsWindowVisible, user.IsWindowEnabled, user.IsIconic, user.SetForegroundWindow):
        ask.argtypes = (wintypes.HWND,)
    return user


def _windows(user, processes):
    """The main windows of these processes, the largest first. One that belongs to another window, like a question, doesn't count."""
    from ctypes import wintypes
    found = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def look(window, _):
        process, place = wintypes.DWORD(), wintypes.RECT()
        user.GetWindowThreadProcessId(window, ctypes.byref(process))
        if process.value in processes and user.IsWindowVisible(window) and not user.GetWindow(window, 4):  # GW_OWNER
            user.GetWindowRect(window, ctypes.byref(place))
            found.append(((place.right - place.left) * (place.bottom - place.top), window))
        return True

    user.EnumWindows(look, 0)
    return [window for _, window in sorted(found, reverse=True)]


def close(processes):
    """Ask each Live to close. Live itself asks about changes that aren't saved, and stays open after Cancel. False if Windows refuses."""
    if sys.platform != "win32":
        return False
    user = _user32()
    windows = [found[0] for process in processes if (found := _windows(user, {process}))]
    # WM_SYSCOMMAND with SC_CLOSE, which is what the X sends. A bare WM_CLOSE also comes from the Task Manager.
    return bool(windows) and all([user.PostMessageW(window, 0x112, 0xF060, 0) for window in windows])


def _to_front(user, window):
    """Windows gives the front only to a program that has just had a key or a click, so Third Hand presses one that does nothing.
    Alt opens that door on every Windows, but may also open a menu."""
    if user.IsIconic(window):
        user.ShowWindow(window, 9)  # SW_RESTORE
    for key in (None, NOTHING, ALT):
        if key:
            user.keybd_event(key, 0, 0, 0)
        user.SetForegroundWindow(window)
        if key:
            user.keybd_event(key, 0, UP, 0)
        for _ in range(10):
            if user.GetForegroundWindow() == window:
                return True
            time.sleep(.03)
    return False


def show_settings(processes):
    """Bring Live to the front and press Ctrl and comma, which opens its settings. False if Live didn't come to the front, or if a
    question in it waits for an answer. Then no key is pressed, because another program would get it."""
    if sys.platform != "win32":
        return False
    user = _user32()
    windows = _windows(user, set(processes))
    if not windows or not user.IsWindowEnabled(windows[0]) or not _to_front(user, windows[0]):
        return False
    time.sleep(.2)
    if user.GetForegroundWindow() != windows[0]:
        return False
    for key, state in ((CONTROL, 0), (COMMA, 0), (COMMA, UP), (CONTROL, UP)):
        user.keybd_event(key, user.MapVirtualKeyW(key, 0), state, 0)
    return True
