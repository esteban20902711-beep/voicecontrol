"""Wrapper Whisper local (faster-whisper), chargé paresseusement."""

import threading

from . import config

_model = None
_lock = threading.Lock()


def get_model():
    global _model
    if _model is None:
        with _lock:
            if _model is None:
                from faster_whisper import WhisperModel

                _model = WhisperModel(config.CFG["model"], device="cpu", compute_type="int8")
    return _model


def transcribe_file(path):
    """Transcrit un fichier audio (webm/opus, wav...) en texte français."""
    segments, _info = get_model().transcribe(
        path,
        language=config.CFG["language"],
        vad_filter=True,
        beam_size=5,
    )
    text = " ".join(seg.text.strip() for seg in segments).strip()
    return text
