"""Parsing des commandes vocales francaises.

Ce module est volontairement sans dependance Windows afin d'etre testable
partout. Il convertit une transcription en une commande structuree :
    {"action": "open", "target": "chrome", "value": None, "message": "..."}
"""

import re
import unicodedata

# ---------------------------------------------------------------------------
# Normalisation
# ---------------------------------------------------------------------------


def normalize(text):
    """Minuscule + suppression des accents, en conservant la longueur."""
    lowered = text.lower()
    nfd = unicodedata.normalize("NFD", lowered)
    return "".join(c for c in nfd if not unicodedata.combining(c))


# ---------------------------------------------------------------------------
# Applications connues : nom parle -> (executable, titre affiche)
# ---------------------------------------------------------------------------

APP_ALIASES = {
    "chrome": ("chrome", "Google Chrome"),
    "google chrome": ("chrome", "Google Chrome"),
    "firefox": ("firefox", "Firefox"),
    "edge": ("msedge", "Microsoft Edge"),
    "notepad": ("notepad", "Bloc-notes"),
    "bloc notes": ("notepad", "Bloc-notes"),
    "bloc-notes": ("notepad", "Bloc-notes"),
    "calculatrice": ("calc", "Calculatrice"),
    "calculatrice windows": ("calc", "Calculatrice"),
    "paint": ("mspaint", "Paint"),
    "peinture": ("mspaint", "Paint"),
    "explorateur": ("explorer", "Explorateur de fichiers"),
    "explorateur de fichiers": ("explorer", "Explorateur de fichiers"),
    "fichiers": ("explorer", "Explorateur de fichiers"),
    "spotify": ("spotify", "Spotify"),
    "vlc": ("vlc", "VLC"),
    "vs code": ("code", "Visual Studio Code"),
    "vscode": ("code", "Visual Studio Code"),
    "visual studio code": ("code", "Visual Studio Code"),
    "code": ("code", "Visual Studio Code"),
    "word": ("winword", "Word"),
    "excel": ("excel", "Excel"),
    "powerpoint": ("powerpnt", "PowerPoint"),
    "cmd": ("cmd", "Invite de commandes"),
    "invite de commandes": ("cmd", "Invite de commandes"),
    "powershell": ("powershell", "PowerShell"),
    "terminal": ("wt", "Terminal"),
    "parametres": ("ms-settings:", "Parametres Windows"),
    "parametres windows": ("ms-settings:", "Parametres Windows"),
    "task manager": ("taskmgr", "Gestionnaire des taches"),
    "gestionnaire des taches": ("taskmgr", "Gestionnaire des taches"),
}

# Mots generiques a ignorer devant un nom d'application (formes sans accents)
_STOP_TOKENS = ("les", "la", "le", "une", "un", "mon", "ma", "mes", "de",
                "application", "app", "programme", "l", "d")

_STOP_RE = re.compile(r"^(%s)(?:[\s']+|\b)\s*" % "|".join(_STOP_TOKENS))

# ---------------------------------------------------------------------------
# Commandes reconnues
# ---------------------------------------------------------------------------

_PATTERNS = [
    # Media : a tester avant "ferme"/"arrête" qui entrent en conflit
    ("media_next", r"\b(piste\s+)?suivante?\b|\bnext\b|\bavance\s+(?:la\s+)?(musique|piste|chanson)\b"),
    ("media_prev", r"\b(piste\s+)?precedente?\b|\bprevious\b|\brecule\s+(?:la\s+)?(musique|piste|chanson)\b"),
    ("media_playpause", r"\b(play|pause)\b|\blecture\b|\bmets\s+(?:la\s+)?(musique|lecture)\b|\barrete?\s+(?:la\s+)?(musique|lecture|chanson)\b|\breprends?(?:\s+la\s+(musique|lecture))?\b"),
    # Volume
    ("volume_set", r"\b(?:mets?\s+(?:le\s+)?volume\s+(?:a|à|=)|volume\s+(?:a|=))\s*(\d{1,3})\b"),
    ("volume_max", r"\bvolume\s+(?:au\s+)?maximum\b|\bson\s+au\s+maximum\b"),
    ("volume_mute", r"\bcoupe\s+(?:le\s+)?son\b|\bmute\b|\bmuet\b|\bsans\s+son\b"),
    ("volume_unmute", r"\bremets?\s+(?:le\s+)?son\b|\bdemute\b|\breme(ts|t)\s+(?:le\s+)?son\b"),
    ("volume_up", r"\b(?:monte|augmente)\s+(?:le\s+)?volume(?:\s+(?:de\s+)?(\d{1,3})\s*(?:%|pour\s*cent(?:s)?)?)?"),
    ("volume_down", r"\b(?:baisse|diminue|abaisse)\s+(?:le\s+)?volume(?:\s+(?:de\s+)?(\d{1,3})\s*(?:%|pour\s*cent(?:s)?)?)?"),
    # Systeme
    ("system_abort_shutdown", r"\bannule\s+(?:l')?(arret|extinction|redemarrage)\b"),
    ("system_shutdown", r"\beteins?\b.*\b(pc|ordinateur|machine)\b|\beteindre\s+(?:le\s+)?(pc|ordinateur)\b|\bshutdown\b"),
    ("system_restart", r"\bredemarre?\b.*\b(pc|ordinateur|machine)\b|\breboot\b"),
    ("system_lock", r"\bverrouille\s*(?:la\s+session|le\s+pc|l'ordinateur|l'ecran)?\b|\block\b|\bverrouillage\b"),
    ("system_sleep", r"\bmets?\s+(?:le\s+)?(pc|ordinateur|machine)?\s*(?:en\s+)?veille\b|\bveille\b|\bsleep\b"),
    # Souris
    ("mouse_double_click", r"\bdouble\s*-?\s*(clique|clic|click)\b"),
    ("mouse_right_click", r"\bclic\s+droit\b|\bclique\s+a\s+droite\b|\bclique\s+droit\b"),
    ("mouse_click", r"\bclique\b|\bclic\b|\bclick\b"),
    ("mouse_move", r"\b(?:souris|curseur)\s+(?:plus\s+)?(haut|bas|gauche|droite)(?:\s+(?:de\s+)?(\d{1,4}))?\b|\bva\s+(?:a\s+)?(haut|bas|gauche|droite)\b"),
    ("scroll_down", r"\bdescend(?:s)?\s+(?:la\s+)?(page|fenetre|ecran)\b|\bscroll\s+down\b"),
    ("scroll_up", r"\bmonte\s+(?:dans\s+)?(?:la\s+)?(page|fenetre|ecran)\b|\bscroll\s+up\b"),
    # Clavier
    ("key_enter", r"\b(?:appuie\s+)?sur\s+entree\b|\btouche\s+entree\b|\bentree\b|\bvalide\b"),
    ("key_escape", r"\b(?:appuie\s+)?sur\s+echap\b|\bechap\b|\besc\b|\bannule\s+(?:la\s+)?(fenetre|boite)\b"),
    ("key_tab", r"\b(?:appuie\s+)?sur\s+tab\b|\btabulation\b|\btab\b"),
    ("key_space", r"\b(?:appuie\s+)?sur\s+(?:la\s+)?(?:barre\s+)?espace\b|\bespace\b"),
    ("key_backspace", r"\b(?:efface|supprime|retour\s+arriere|backspace)\b"),
    # Texte
    ("type_text", r"\b(?:ecris?|tape|taper)\s+(.+)$"),
    # Applications : apres les conflits
    ("close", r"\b(?:ferme|fermer|quitte|quitter)\s+(.+)$"),
    ("open", r"\b(?:ouvre|ouvrir|lance|lancer|demarre|demarrer|start)\s+(.+)$"),
    # Aide
    ("help", r"\baide\b|\baide-moi\b|\bhelp\b|\bliste\s+des\s+commandes\b|\bque\s+sais[- ]tu\s+faire\b"),
]


def _resolve_app(raw):
    raw = raw.strip().strip(".,!?")
    raw = re.sub(r"\s+", " ", raw)
    while raw:
        stripped = _STOP_RE.sub("", raw)
        if stripped == raw or not stripped:
            break
        raw = stripped
    raw = raw.strip()
    return APP_ALIASES.get(raw)


def parse_command(text):
    """Convertit une transcription en commande structuree.

    Retourne un dict avec les cles : action, target, value, message.
    action == "unknown" si rien ne correspond.
    """
    if not text or not text.strip():
        return {"action": "empty", "target": None, "value": None, "message": ""}

    norm = normalize(text)

    for action, pattern in _PATTERNS:
        m = re.search(pattern, norm)
        if not m:
            continue

        if action == "open" or action == "close":
            raw = text[m.start(1):m.end(1)]
            app = _resolve_app(raw)
            if app is None:
                continue  # essayer un autre motif (ex: "ferme la fenetre" -> rien)
            exe, label = app
            msg = "Ouverture de {0}".format(label) if action == "open" else "Fermeture de {0}".format(label)
            return {"action": action, "target": exe, "value": None, "message": msg}

        if action == "type_text":
            raw = text[m.start(1):m.end(1)].strip().strip(".,!?")
            if not raw:
                continue
            return {"action": "type_text", "target": None, "value": raw, "message": "Ecriture : {0}".format(raw)}

        if action in ("volume_up", "volume_down"):
            value = m.group(1)
            sign = "+" if action == "volume_up" else "-"
            return {"action": action, "target": None, "value": value,
                    "message": "Volume {0}{1}".format(sign, value if value else "")}

        if action == "volume_set":
            value = min(int(m.group(1)), 100)
            return {"action": action, "target": None, "value": value, "message": "Volume a {0}%".format(value)}

        if action == "mouse_move":
            groups = m.groups()
            direction = groups[0] or groups[2]
            distance = int(groups[1]) if groups[1] else 200
            return {"action": action, "target": direction, "value": distance, "message": "Souris {0} ({1}px)".format(direction, distance)}

        return {"action": action, "target": None, "value": None, "message": action.replace("_", " ")}

    return {"action": "unknown", "target": None, "value": None, "message": "Commande non reconnue"}

HELP_LINES = [
    "ouvre chrome / ferme notepad / lance spotify",
    "monte le volume de 20 / baisse le volume / volume a 50 / coupe le son",
    "lecture / pause / piste suivante / piste precedente",
    "verrouille / mets en veille / eteins le pc / annule l'arret",
    "ecris bonjour / entree / echap / tab / efface",
    "clique / double-clic / clic droit / souris gauche de 300",
    "descend la page / monte la page / aide",
]
