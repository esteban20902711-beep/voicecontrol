import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from server import commands  # noqa: E402


def action_of(text):
    return commands.parse_command(text)["action"]


# --- Applications ----------------------------------------------------------


def test_open_chrome():
    cmd = commands.parse_command("ouvre chrome")
    assert cmd["action"] == "open"
    assert cmd["target"] == "chrome"


def test_open_with_filler():
    cmd = commands.parse_command("lance l'application spotify")
    assert cmd["action"] == "open"
    assert cmd["target"] == "spotify"


def test_open_accents():
    cmd = commands.parse_command("démarré la calculatrice")
    assert cmd["action"] == "open"
    assert cmd["target"] == "calc"


def test_close_notepad():
    cmd = commands.parse_command("ferme le bloc-notes")
    assert cmd["action"] == "close"
    assert cmd["target"] == "notepad"


def test_open_unknown_app_falls_through():
    assert commands.parse_command("ouvre zzzxyz")["action"] == "unknown"


# --- Volume ----------------------------------------------------------------


def test_volume_up_default():
    cmd = commands.parse_command("monte le volume")
    assert cmd["action"] == "volume_up"
    assert cmd["value"] is None


def test_volume_up_amount():
    cmd = commands.parse_command("monte le volume de 20")
    assert cmd["action"] == "volume_up"
    assert cmd["value"] == "20"


def test_volume_down():
    assert action_of("baisse le volume") == "volume_down"


def test_volume_set():
    cmd = commands.parse_command("mets le volume à 50")
    assert cmd["action"] == "volume_set"
    assert cmd["value"] == 50


def test_mute_unmute():
    assert action_of("coupe le son") == "volume_mute"
    assert action_of("remets le son") == "volume_unmute"


# --- Medias ----------------------------------------------------------------


def test_media():
    assert action_of("piste suivante") == "media_next"
    assert action_of("piste précédente") == "media_prev"
    assert action_of("pause") == "media_playpause"
    assert action_of("arrête la musique") == "media_playpause"


# --- Systeme ---------------------------------------------------------------


def test_system():
    assert action_of("verrouille la session") == "system_lock"
    assert action_of("mets le pc en veille") == "system_sleep"
    assert action_of("éteins le pc") == "system_shutdown"
    assert action_of("redémarre l'ordinateur") == "system_restart"
    assert action_of("annule l'arrêt") == "system_abort_shutdown"


# --- Clavier / souris ------------------------------------------------------


def test_type_text_keeps_case_and_accents():
    cmd = commands.parse_command("écris Bonjour École")
    assert cmd["action"] == "type_text"
    assert cmd["value"] == "Bonjour École"


def test_keys():
    assert action_of("appuie sur entrée") == "key_enter"
    assert action_of("échap") == "key_escape"
    assert action_of("tabulation") == "key_tab"
    assert action_of("efface") == "key_backspace"


def test_mouse():
    assert action_of("clique") == "mouse_click"
    assert action_of("double-clique") == "mouse_double_click"
    assert action_of("clic droit") == "mouse_right_click"
    cmd = commands.parse_command("souris gauche de 300")
    assert cmd["action"] == "mouse_move"
    assert cmd["target"] == "gauche"
    assert cmd["value"] == 300


def test_scroll():
    assert action_of("descend la page") == "scroll_down"
    assert action_of("monte la page") == "scroll_up"


def test_volume_wins_over_scroll():
    assert action_of("monte le volume") == "volume_up"


# --- Divers ----------------------------------------------------------------


def test_help():
    assert action_of("aide") == "help"


def test_unknown_and_empty():
    assert action_of("blabla incomprehensible") == "unknown"
    assert action_of("") == "empty"
    assert action_of("   ") == "empty"
