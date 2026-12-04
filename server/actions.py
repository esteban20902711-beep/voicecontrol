"""Execution des commandes sous Windows.

Toutes les dependances Windows (pyautogui, pycaw...) sont importees
lazily et uniquement si os.name == "nt", ce qui permet d'importer ce
module sur d'autres systemes (tests, CI) sans plantage.
"""

import ctypes
import os
import subprocess
import time

from . import commands

IS_WINDOWS = os.name == "nt"

# Duree de grace entre l'arret programme et son annulation possible
SHUTDOWN_DELAY_SECONDS = 10


def _win():
    if not IS_WINDOWS:
        raise RuntimeError("Cette action ne fonctionne que sous Windows")


def _pyautogui():
    _win()
    import pyautogui

    pyautogui.FAILSAFE = False
    return pyautogui


def _pyperclip():
    _win()
    import pyperclip

    return pyperclip


def _endpoint_volume():
    _win()
    from ctypes import POINTER, cast

    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

    device = AudioUtilities.GetSpeakers()
    interface = device.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    return cast(interface, POINTER(IAudioEndpointVolume))


def _current_volume(volume):
    try:
        return round(volume.GetMasterVolumeLevelScalar() * 100)
    except OSError:
        return None


# ---------------------------------------------------------------------------
# Actions
# ---------------------------------------------------------------------------


def action_open(target):
    if target.endswith(":") or target in ("explorer",):
        subprocess.Popen(["cmd", "/c", "start", "", target if target.endswith(":") else "."],
                         shell=False,
                         creationflags=subprocess.CREATE_NO_WINDOW if IS_WINDOWS else 0)
        return
    subprocess.Popen(["cmd", "/c", "start", "", target],
                     shell=False,
                     creationflags=subprocess.CREATE_NO_WINDOW if IS_WINDOWS else 0)


def action_close(target):
    _win()
    if target == "chrome":
        target = "chrome.exe"
    elif target == "firefox":
        target = "firefox.exe"
    elif target == "msedge":
        target = "msedge.exe"
    elif target == "notepad":
        target = "notepad.exe"
    elif target == "calc":
        target = "calculator.exe"
    elif target == "mspaint":
        target = "mspaint.exe"
    elif target == "spotify":
        target = "spotify.exe"
    elif target == "vlc":
        target = "vlc.exe"
    elif target == "code":
        target = "code.exe"
    elif target == "winword":
        target = "winword.exe"
    elif target == "excel":
        target = "excel.exe"
    elif target == "powerpnt":
        target = "powerpnt.exe"
    elif target == "taskmgr":
        target = "taskmgr.exe"
    else:
        target = target + ".exe" if not target.endswith(".exe") else target
    subprocess.run(["taskkill", "/IM", target, "/F"], capture_output=True)


def action_volume_up(value):
    volume = _endpoint_volume()
    step = int(value) if value else None
    current = _current_volume(volume)
    if current is None:
        return "Volume augmente"
    new = min(100, current + (step if step else 10))
    volume.SetMasterVolumeLevelScalar(new / 100.0, None)
    return "Volume : {0}%".format(new)


def action_volume_down(value):
    volume = _endpoint_volume()
    step = int(value) if value else None
    current = _current_volume(volume)
    if current is None:
        return "Volume baisse"
    new = max(0, current - (step if step else 10))
    volume.SetMasterVolumeLevelScalar(new / 100.0, None)
    return "Volume : {0}%".format(new)


def action_volume_set(value):
    volume = _endpoint_volume()
    volume.SetMasterVolumeLevelScalar(int(value) / 100.0, None)
    return "Volume : {0}%".format(value)


def action_volume_max():
    volume = _endpoint_volume()
    volume.SetMasterVolumeLevelScalar(1.0, None)
    return "Volume : 100%"


def action_volume_mute():
    volume = _endpoint_volume()
    volume.SetMute(1, None)
    return "Son coupe"


def action_volume_unmute():
    volume = _endpoint_volume()
    volume.SetMute(0, None)
    return "Son active"


def action_media_playpause():
    _pyautogui().press("playpause")
    return "Lecture / Pause"


def action_media_next():
    _pyautogui().press("nexttrack")
    return "Piste suivante"


def action_media_prev():
    _pyautogui().press("prevtrack")
    return "Piste precedente"


def action_system_lock():
    _win()
    ctypes.windll.user32.LockWorkStation()
    return "Session verrouillee"


def action_system_sleep():
    _win()
    subprocess.Popen(
        ["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"],
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    return "Mise en veille"


def action_system_shutdown():
    subprocess.Popen(
        ["shutdown", "/s", "/t", str(SHUTDOWN_DELAY_SECONDS)],
        creationflags=subprocess.CREATE_NO_WINDOW if IS_WINDOWS else 0,
    )
    return "PC : extinction dans {0}s (dites 'annule l'arret' pour annuler)".format(SHUTDOWN_DELAY_SECONDS)


def action_system_restart():
    subprocess.Popen(
        ["shutdown", "/r", "/t", str(SHUTDOWN_DELAY_SECONDS)],
        creationflags=subprocess.CREATE_NO_WINDOW if IS_WINDOWS else 0,
    )
    return "PC : redemarrage dans {0}s (dites 'annule l'arret' pour annuler)".format(SHUTDOWN_DELAY_SECONDS)


def action_system_abort_shutdown():
    subprocess.Popen(
        ["shutdown", "/a"],
        creationflags=subprocess.CREATE_NO_WINDOW if IS_WINDOWS else 0,
    )
    return "Arret annule"


def action_type_text(text):
    _win()
    _pyperclip().copy(text)
    gui = _pyautogui()
    gui.hotkey("ctrl", "v")
    time.sleep(0.1)
    return "Texte colle : {0}".format(text)


def _press(key, label):
    _pyautogui().press(key)
    return label


def action_key_enter():
    return _press("enter", "Entree")


def action_key_escape():
    return _press("esc", "Echap")


def action_key_tab():
    return _press("tab", "Tab")


def action_key_space():
    return _press("space", "Espace")


def action_key_backspace():
    gui = _pyautogui()
    gui.keyDown("ctrl")
    gui.press("backspace")
    gui.keyUp("ctrl")
    return "Mot efface"


def action_mouse_click():
    _pyautogui().click()
    return "Clic"


def action_mouse_double_click():
    _pyautogui().doubleClick()
    return "Double-clic"


def action_mouse_right_click():
    _pyautogui().rightClick()
    return "Clic droit"


def action_mouse_move(direction, distance):
    delta = int(distance)
    moves = {"haut": (0, -delta), "bas": (0, delta), "gauche": (-delta, 0), "droite": (delta, 0)}
    dx, dy = moves[direction]
    _pyautogui().moveRel(dx, dy, duration=0.15)
    return "Souris {0} de {1}px".format(direction, delta)


def action_scroll_down():
    _pyautogui().scroll(-600)
    return "Defilement bas"


def action_scroll_up():
    _pyautogui().scroll(600)
    return "Defilement haut"


def action_help():
    return "Commandes : " + " | ".join(commands.HELP_LINES)


# ---------------------------------------------------------------------------
# Dispatch
# ---------------------------------------------------------------------------

_HANDLERS = {
    "open": lambda cmd: action_open(cmd["target"]),
    "close": lambda cmd: action_close(cmd["target"]),
    "volume_up": lambda cmd: action_volume_up(cmd["value"]),
    "volume_down": lambda cmd: action_volume_down(cmd["value"]),
    "volume_set": lambda cmd: action_volume_set(cmd["value"]),
    "volume_max": lambda cmd: action_volume_max(),
    "volume_mute": lambda cmd: action_volume_mute(),
    "volume_unmute": lambda cmd: action_volume_unmute(),
    "media_playpause": lambda cmd: action_media_playpause(),
    "media_next": lambda cmd: action_media_next(),
    "media_prev": lambda cmd: action_media_prev(),
    "system_lock": lambda cmd: action_system_lock(),
    "system_sleep": lambda cmd: action_system_sleep(),
    "system_shutdown": lambda cmd: action_system_shutdown(),
    "system_restart": lambda cmd: action_system_restart(),
    "system_abort_shutdown": lambda cmd: action_system_abort_shutdown(),
    "type_text": lambda cmd: action_type_text(cmd["value"]),
    "key_enter": lambda cmd: action_key_enter(),
    "key_escape": lambda cmd: action_key_escape(),
    "key_tab": lambda cmd: action_key_tab(),
    "key_space": lambda cmd: action_key_space(),
    "key_backspace": lambda cmd: action_key_backspace(),
    "mouse_click": lambda cmd: action_mouse_click(),
    "mouse_double_click": lambda cmd: action_mouse_double_click(),
    "mouse_right_click": lambda cmd: action_mouse_right_click(),
    "mouse_move": lambda cmd: action_mouse_move(cmd["target"], cmd["value"]),
    "scroll_down": lambda cmd: action_scroll_down(),
    "scroll_up": lambda cmd: action_scroll_up(),
    "help": lambda cmd: action_help(),
}


def execute(cmd):
    """Execute une commande parsee. Retourne (succes, message)."""
    action = cmd.get("action")
    if action in ("unknown", "empty"):
        return False, cmd.get("message") or "Commande non reconnue"
    handler = _HANDLERS.get(action)
    if handler is None:
        return False, "Action inconnue : {0}".format(action)
    try:
        message = handler(cmd)
    except Exception as exc:  # pragma: no cover - depend du materiel Windows
        return False, "Erreur : {0}".format(exc)
    return True, message or cmd.get("message") or action.replace("_", " ")
