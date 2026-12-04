# 🎙️ Voice Control PC

Contrôlez votre PC Windows par commandes vocales **depuis le micro de votre téléphone**.
La reconnaissance vocale (Whisper) tourne **en local sur votre PC** : aucune clé API, rien n'est envoyé sur Internet.

## Principe

```
Téléphone (page web, micro) ──HTTPS/WSS──► PC (serveur Python)
                                            ├─ Whisper : transcription locale
                                            └─ Exécution : applications, volume,
                                               médias, système, clavier, souris
```

- Le PC héberge un petit serveur local et affiche une **page web**.
- Sur le téléphone, vous ouvrez cette page, autorisez le micro, et parlez.
- La détection de parole se fait sur le téléphone ; chaque phrase est envoyée au PC,
  transcrite par Whisper, puis exécutée comme commande.

## Installation (Windows)

1. Installez [Python 3.9+](https://www.python.org/downloads/) (cochez « Add Python to PATH »).
2. Double-cliquez sur **`install.bat`** (crée l'environnement et installe les dépendances, plusieurs minutes).
3. Autorisez le serveur dans le **pare-feu Windows** si Windows demande (réseaux privés).
4. Double-cliquez sur **`start.bat`**.
   - Au premier démarrage, le modèle Whisper est téléchargé (~500 Mo pour `small`).
   - L'adresse à ouvrir sur le téléphone s'affiche (avec un QR code dans le terminal).

## Utilisation

1. Sur le téléphone (même réseau Wi-Fi que le PC), ouvrez `https://IP_DU_PC:8443`.
2. Acceptez l'avertissement de certificat : **Avancé → Continuer** (le certificat est auto-signé, c'est normal).
3. Autorisez l'accès au micro, appuyez sur **Démarrer l'écoute**, et parlez.
4. Ajustez la sensibilité du micro avec le curseur si besoin.

> Sur le PC lui-même : `https://localhost:8443`.

## Commandes vocales (français)

| Famille | Exemples |
|---|---|
| Applications | « ouvre chrome », « lance spotify », « ferme le bloc-notes », « ouvre la calculatrice » |
| Volume | « monte le volume de 20 », « baisse le volume », « mets le volume à 50 », « coupe le son », « remets le son », « volume maximum » |
| Médias | « lecture », « pause », « piste suivante », « piste précédente », « arrête la musique » |
| Système | « verrouille la session », « mets le pc en veille », « éteins le pc », « redémarre l'ordinateur », « annule l'arrêt » |
| Texte | « écris Bonjour comment ça va » (colle le texte), « appuie sur entrée », « échap », « tabulation », « efface » |
| Souris | « clique », « double-clique », « clic droit », « souris gauche de 300 », « descend la page », « monte la page » |
| Aide | « aide » |

Appuyez simplement sur le bouton pour couper le micro.

## Configuration (optionnel)

Créez un fichier `config.json` à côté de `main.py` :

```json
{
  "port": 8443,
  "model": "small",
  "language": "fr",
  "volume_step": 10
}
```

- `model` : `tiny` (rapide, ~75 Mo), `base` (~150 Mo), `small` (recommandé, ~500 Mo), `medium` (~1,5 Go, plus précis, plus lent).
- Ou en ligne de commande : `python main.py --model base --port 9000`.

## Applications reconnues

chrome, firefox, edge, notepad/bloc-notes, calculatrice, paint, explorateur,
spotify, vlc, vscode, word, excel, powerpoint, cmd, powershell, terminal,
paramètres, gestionnaire des tâches.

## Dépannage

- **Le téléphone n'ouvre pas la page** : PC et téléphone sur le même Wi-Fi, port 8443 autorisé dans le pare-feu Windows (règle entrante TCP 8443).
- **Avertissement certificat** : normal (certificat auto-signé). Acceptez une fois par navigateur.
- **Rien ne se passe quand je parle** : augmentez la sensibilité (curseur vers la gauche), parlez distinctement, vérifiez que le PC n'est pas en veille.
- **Transcription médiocre** : essayez `--model medium`, parlez à ~30 cm du téléphone.
- **Les actions clavier/souris ne font rien** : elles ne fonctionnent que sur la session Windows active.

## Structure du projet

```
main.py               Point d'entrée (HTTPS + affichage URL/QR)
server/
  app.py              FastAPI : page web + WebSocket audio
  transcribe.py       Whisper local (faster-whisper)
  commands.py         Parsing des commandes vocales françaises (testable)
  actions.py          Exécution sous Windows (pyautogui, pycaw, ctypes)
  certs.py            Certificat auto-signé
  config.py           Configuration
web/                  Page mobile (HTML/CSS/JS, détection de parole côté téléphone)
tests/                Tests du moteur de commandes
install.bat           Installation
start.bat             Démarrage
```

## Sécurité

Le serveur écoute uniquement sur votre réseau local et n'expose rien sur Internet.
N'ouvrez pas le port 8443 sur votre box/routeur : quiconque sur le réseau local pourrait
alors exécuter des commandes sur votre PC.
