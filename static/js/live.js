async function post(url, body) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : "{}",
  });
  return res.json();
}

function paint(state) {
  const letter = document.getElementById("pred-letter");
  const status = document.getElementById("pred-status");
  const conf = document.getElementById("pred-conf");
  const bar = document.getElementById("conf-fill");
  const sentence = document.getElementById("sentence");
  const cam = document.getElementById("cam-status");
  const fps = document.getElementById("fps");
  const match = document.getElementById("target-match");
  const stage = document.querySelector(".video-stage");

  if (letter) letter.textContent = state.letter || "—";
  if (status) status.textContent = state.status || "No hand";
  if (conf) conf.textContent = `${Math.round((state.confidence || 0) * 100)}%`;
  if (bar) bar.style.width = `${Math.round((state.confidence || 0) * 100)}%`;
  if (sentence) sentence.textContent = state.sentence || "Start signing to build a sentence.";
  if (cam) cam.textContent = state.camera_ok ? "Camera live" : state.camera_message;
  if (fps) fps.textContent = `${state.fps || 0} fps`;
  if (match) {
    match.hidden = !state.target;
    match.textContent = state.target_match
      ? `Holding target ${state.target}`
      : `Practice ${state.target} — match the pose`;
  }
  if (stage) stage.classList.toggle("match-flash", Boolean(state.target_match));

  fillChips("word-chips", state.word_suggestions || [], (w) => {
    const cur = (state.sentence || "").replace(/\s*\S+$/, "");
    const next = `${cur}${cur && !cur.endsWith(" ") ? " " : ""}${w} `.replace(/^\s+/, "");
    post("/api/apply-text", { text: next }).then(paint);
  });
  fillChips("letter-chips", state.next_letters || [], (ch) => {
    post("/api/apply-text", { text: `${state.sentence || ""}${ch}` }).then(paint);
  });
  fillChips("phrase-chips", state.sentence_suggestions || [], (p) => {
    post("/api/apply-text", { text: p }).then(paint);
  });
}

function fillChips(id, items, onClick) {
  const el = document.getElementById(id);
  if (!el) return;
  el.innerHTML = "";
  if (!items.length) {
    el.innerHTML = '<span class="muted">No suggestions yet</span>';
    return;
  }
  items.forEach((item) => {
    const b = document.createElement("button");
    b.className = "chip";
    b.type = "button";
    b.textContent = item;
    b.addEventListener("click", () => onClick(item));
    el.appendChild(b);
  });
}

async function tick() {
  try {
    const state = await (await fetch("/api/state")).json();
    paint(state);
  } catch (err) {
    const cam = document.getElementById("cam-status");
    if (cam) cam.textContent = "Lost connection to the app";
  }
}

document.getElementById("btn-space")?.addEventListener("click", () => post("/api/space").then(paint));
document.getElementById("btn-back")?.addEventListener("click", () => post("/api/backspace").then(paint));
document.getElementById("btn-clear")?.addEventListener("click", () => post("/api/clear").then(paint));
document.getElementById("btn-save")?.addEventListener("click", () => post("/api/save-history").then(() => tick()));
document.getElementById("btn-speak")?.addEventListener("click", async () => {
  const data = await post("/api/speak");
  if (data.reason === "empty") return;
  if (window.speechSynthesis && data.text) {
    const u = new SpeechSynthesisUtterance(data.text);
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(u);
  }
});

setInterval(tick, 200);
tick();
