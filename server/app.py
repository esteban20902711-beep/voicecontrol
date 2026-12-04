"""Application FastAPI : page web mobile + WebSocket audio."""

import asyncio
import os
import tempfile

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse

from . import actions, commands, transcribe

WEB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "web")

app = FastAPI(title="Voice Control PC")


@app.get("/")
async def index():
    return FileResponse(os.path.join(WEB_DIR, "index.html"))


@app.get("/app.js")
async def app_js():
    return FileResponse(os.path.join(WEB_DIR, "app.js"), media_type="application/javascript")


@app.get("/style.css")
async def style_css():
    return FileResponse(os.path.join(WEB_DIR, "style.css"), media_type="text/css")


@app.get("/api/health")
async def health():
    return JSONResponse({"status": "ok"})


def _process_audio_sync(data: bytes):
    """Transcrit puis exécute la commande. Appelé hors de la boucle asyncio."""
    tmp = tempfile.NamedTemporaryFile(suffix=".webm", delete=False)
    try:
        tmp.write(data)
        tmp.close()
        text = transcribe.transcribe_file(tmp.name)
    finally:
        try:
            os.unlink(tmp.name)
        except OSError:
            pass

    if not text:
        return {"transcript": "", "message": "Aucune parole détectée", "ok": False}

    cmd = commands.parse_command(text)
    ok, message = actions.execute(cmd)
    return {"transcript": text, "action": cmd["action"], "message": message, "ok": ok}


@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await ws.accept()
    await ws.send_json({"type": "info", "message": "Connecté au PC"})
    loop = asyncio.get_running_loop()
    try:
        while True:
            message = await ws.receive()
            if message["type"] == "websocket.disconnect":
                break
            data = message.get("bytes")
            if not data:
                continue
            result = await loop.run_in_executor(None, _process_audio_sync, data)
            await ws.send_json({"type": "result", **result})
    except WebSocketDisconnect:
        pass
    except Exception:
        try:
            await ws.close()
        except Exception:
            pass
