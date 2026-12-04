"""Point d'entrée : Voice Control PC.

Lance un serveur HTTPS local. Ouvrez la page affichée sur votre téléphone,
autorisez le micro, et parlez : les commandes sont transcrites avec Whisper
(en local) puis exécutées sur le PC.
"""

import argparse
import os
import sys

import uvicorn

from server import certs
from server.config import CFG

BANNER = r"""
 __   __  ___   _   _ _  _____ ___ ___    ___ _  _   _   _
 \ \ / / /_\ \ / \ | | ||_   _|_ _| __| / __| || | /_\ | |
  \ V / / _ \ / / \| '__/  | |  | || _| | (__| __ |/ _ \| |__
   \_/ /_/ \_\_/|\_|_|     |___|___|_|   \___|_||_/_/ \_\____|
        Contrôle vocal du PC depuis votre téléphone
"""


def main():
    parser = argparse.ArgumentParser(description="Contrôle vocal du PC depuis le téléphone")
    parser.add_argument("--port", type=int, default=CFG["port"], help="Port HTTPS (défaut: %(default)s)")
    parser.add_argument("--model", default=CFG["model"],
                        help="Taille du modèle Whisper: tiny, base, small, medium (défaut: %(default)s)")
    args = parser.parse_args()

    if args.model != CFG["model"]:
        CFG["model"] = args.model

    cert_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "certs")
    certs.ensure_certificate(cert_dir)
    ip = certs.local_ip()

    print(BANNER)
    print("  Modèle Whisper : {0} (téléchargé au premier démarrage)".format(CFG["model"]))
    print()
    print("  Sur votre téléphone, ouvrez :")
    print()
    print("      https://{0}:{1}".format(ip, args.port))
    print()
    print("  Acceptez l'avertissement de certificat (Avancé > Continuer),")
    print("  autorisez le micro, puis appuyez sur le bouton d'écoute.")
    print()
    print("  Sur ce PC : https://localhost:{0}".format(args.port))
    print()

    try:
        import qrcode

        qr = qrcode.QRCode(border=1)
        qr.add_data("https://{0}:{1}".format(ip, args.port))
        qr.print_ascii(invert=True)
    except Exception:
        pass

    ssl_ctx = certs.ssl_context(cert_dir)
    uvicorn.run(
        "server.app:app",
        host="0.0.0.0",
        port=args.port,
        ssl_certfile=ssl_ctx.certfile,
        ssl_keyfile=ssl_ctx.keyfile,
        log_level="info",
    )


if __name__ == "__main__":
    sys.exit(main())
