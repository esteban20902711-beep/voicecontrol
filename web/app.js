/* Voice Control PC — capture micro + détection de parole + envoi WebSocket */

"use strict";

const els = {
  connState: document.getElementById("connState"),
  toggleBtn: document.getElementById("toggleBtn"),
  btnIcon: document.getElementById("btnIcon"),
  btnLabel: document.getElementById("btnLabel"),
  vadFill: document.getElementById("vadFill"),
  threshold: document.getElementById("threshold"),
  status: document.getElementById("status"),
  log: document.getElementById("log"),
};

let ws = null;
let listening = false;
let speaking = false;
let speechStartedAt = 0;
let silenceSince = 0;

let mediaStream = null;
let audioCtx = null;
let analyser = null;
let vadTimer = null;
let recorder = null;
let chunks = [];

const RMS_THRESHOLD_SCALE = 50; // slider (5-90) -> seuil RMS /100 * scale /1000
const MIN_SPEECH_MS = 350;
const SILENCE_MS = 900;
const POLL_MS = 40;

function setConn(state, text) {
  els.connState.textContent = text;
  els.connState.className = state === "ok" ? "ok" : state === "err" ? "err" : "";
}

function setStatus(text, cls) {
  els.status.textContent = text;
  els.status.className = cls || "";
}

function addLog(ok, transcript, message) {
  const li = document.createElement("li");
  li.className = ok ? "ok" : "err";
  const t = document.createElement("span");
  t.className = "transcript";
  t.textContent = "🗣️ " + (transcript || "—");
  li.appendChild(t);
  li.appendChild(document.createTextNode((ok ? "✅ " : "⚠️ ") + message));
  els.log.prepend(li);
  while (els.log.children.length > 30) els.log.removeChild(els.log.lastChild);
}

// ---------------------------------------------------------------- WebSocket

function connect() {
  const proto = location.protocol === "https:" ? "wss:" : "ws:";
  ws = new WebSocket(proto + "//" + location.host + "/ws");

  ws.onopen = () => {
    setConn("ok", "Connecté au PC");
    els.toggleBtn.disabled = false;
  };
  ws.onclose = () => {
    setConn("err", "Déconnecté — rechargement…");
    els.toggleBtn.disabled = true;
    if (listening) stopListening();
    setTimeout(() => location.reload(), 2500);
  };
  ws.onerror = () => setConn("err", "Erreur de connexion");
  ws.onmessage = (evt) => {
    let msg;
    try { msg = JSON.parse(evt.data); } catch { return; }
    if (msg.type === "info") { setConn("ok", msg.message); return; }
    if (msg.type === "result") {
      setStatus(msg.ok ? msg.message : msg.message, msg.ok ? "ok" : "err");
      addLog(msg.ok, msg.transcript, msg.message);
    }
  };
}

// ---------------------------------------------------------------- VAD + envoi

function rmsLevel() {
  const buf = new Uint8Array(analyser.fftSize);
  analyser.getByteTimeDomainData(buf);
  let sum = 0;
  for (let i = 0; i < buf.length; i++) {
    const v = (buf[i] - 128) / 128;
    sum += v * v;
  }
  return Math.sqrt(sum / buf.length);
}

function threshold() {
  // Slider 5-90 : plus haut = moins sensible
  return (100 - Number(els.threshold.value)) / 2000;
}

function startRecorder() {
  const mime = MediaRecorder.isTypeSupported("audio/webm;codecs=opus")
    ? "audio/webm;codecs=opus"
    : MediaRecorder.isTypeSupported("audio/webm") ? "audio/webm" : "";
  recorder = mime ? new MediaRecorder(mediaStream, { mimeType: mime }) : new MediaRecorder(mediaStream);
  chunks = [];
  recorder.ondataavailable = (e) => { if (e.data.size > 0) chunks.push(e.data); };
  recorder.onstop = () => {
    const blob = new Blob(chunks, { type: recorder.mimeType || "audio/webm" });
    if (blob.size > 800 && ws && ws.readyState === WebSocket.OPEN) {
      ws.send(blob);
    }
    if (listening) startRecorder();
  };
  recorder.start();
}

function startListening() {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    setStatus("Micro non supporté par ce navigateur", "err");
    return;
  }
  navigator.mediaDevices.getUserMedia({
    audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true },
  }).then((stream) => {
    mediaStream = stream;
    audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    const source = audioCtx.createMediaStreamSource(stream);
    analyser = audioCtx.createAnalyser();
    analyser.fftSize = 1024;
    source.connect(analyser);

    listening = true;
    speaking = false;
    silenceSince = 0;
    startRecorder();

    els.toggleBtn.classList.add("active");
    els.btnIcon.textContent = "⏹";
    els.btnLabel.textContent = "Arrêter l'écoute";
    setStatus("Écoute active — parlez !", "busy");

    vadTimer = setInterval(vadTick, POLL_MS);
  }).catch((err) => {
    setStatus("Accès micro refusé : " + err.name, "err");
  });
}

function stopListening() {
  listening = false;
  clearInterval(vadTimer);
  vadTimer = null;
  if (recorder && recorder.state !== "inactive") recorder.stop();
  if (audioCtx) { audioCtx.close(); audioCtx = null; }
  if (mediaStream) {
    mediaStream.getTracks().forEach((t) => t.stop());
    mediaStream = null;
  }
  els.vadFill.style.width = "0%";
  els.toggleBtn.classList.remove("active");
  els.btnIcon.textContent = "⏻";
  els.btnLabel.textContent = "Démarrer l'écoute";
  setStatus("Écoute arrêtée", "");
}

function vadTick() {
  const rms = rmsLevel();
  const level = Math.min(100, rms * 3000);
  els.vadFill.style.width = level.toFixed(0) + "%";

  const now = performance.now();
  const th = threshold();

  if (!speaking) {
    if (rms > th) {
      speaking = true;
      speechStartedAt = now;
      setStatus("🎙️ Je vous écoute…", "busy");
    }
  } else {
    if (rms > th) {
      silenceSince = 0;
    } else {
      if (!silenceSince) silenceSince = now;
      if (now - silenceSince >= SILENCE_MS) {
        speaking = false;
        silenceSince = 0;
        if (now - speechStartedAt >= MIN_SPEECH_MS) {
          setStatus("🧠 Transcription en cours…", "busy");
          if (recorder && recorder.state === "recording") recorder.stop();
        }
      }
    }
  }
}

// ---------------------------------------------------------------- Démarrage

els.toggleBtn.addEventListener("click", () => {
  if (listening) stopListening(); else startListening();
});

connect();
