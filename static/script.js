const dropzone = document.getElementById("dropzone");
const fileInput = document.getElementById("fileInput");
const dirInput = document.getElementById("dirInput");
const messages = document.getElementById("messages");
const form = document.getElementById("askForm");
const questionEl = document.getElementById("question");
const sendBtn = document.getElementById("sendBtn");
const uploadLog = document.getElementById("uploadLog");

async function refreshStats() {
  try {
    const r = await fetch("/api/stats");
    const d = await r.json();
    document.getElementById("statDocs").textContent = d.documents;
    document.getElementById("statChunks").textContent = d.chunks;
  } catch {}
}
refreshStats();

// ---- Загрузка файлов ----
document.getElementById("pickBtn").onclick = () => fileInput.click();
document.getElementById("pickDirBtn").onclick = () => dirInput.click();
fileInput.onchange = e => uploadFiles([...e.target.files]);
dirInput.onchange = e => uploadFiles([...e.target.files]);

["dragover", "dragenter"].forEach(ev =>
  dropzone.addEventListener(ev, e => { e.preventDefault(); dropzone.classList.add("hover"); })
);
["dragleave", "drop"].forEach(ev =>
  dropzone.addEventListener(ev, e => { e.preventDefault(); dropzone.classList.remove("hover"); })
);
dropzone.addEventListener("drop", async e => {
  const items = e.dataTransfer.items;
  const files = [];

  // обход папок через webkitGetAsEntry
  async function walk(entry, path = "") {
    if (entry.isFile) {
      await new Promise(res => entry.file(f => { f._relPath = path + f.name; files.push(f); res(); }));
    } else if (entry.isDirectory) {
      const reader = entry.createReader();
      const entries = await new Promise(res => reader.readEntries(res));
      for (const en of entries) await walk(en, path + entry.name + "/");
    }
  }
  if (items) {
    const entries = [...items].map(i => i.webkitGetAsEntry()).filter(Boolean);
    for (const en of entries) await walk(en);
  } else {
    files.push(...e.dataTransfer.files);
  }
  uploadFiles(files);
});

async function uploadFiles(files) {
  const valid = files.filter(f => /\.(pdf|docx|txt|md)$/i.test(f.name));
  if (!valid.length) {
    log("Нет подходящих файлов (PDF/DOCX/TXT/MD)", "err");
    return;
  }
  log(`Загрузка ${valid.length} файл(ов)…`);

  const fd = new FormData();
  valid.forEach(f => fd.append("files", f, f._relPath || f.name));

  try {
    const r = await fetch("/api/upload", { method: "POST", body: fd });
    const d = await r.json();
    if (d.error) return log(d.error, "err");
    log(`✓ Добавлено ${d.chunks_added} фрагментов (всего: ${d.total_chunks})`, "ok");
    if (d.skipped.length) log(`⚠ Пропущено: ${d.skipped.join(", ")}`, "err");
    refreshStats();
  } catch (err) {
    log("Ошибка загрузки: " + err.message, "err");
  }
}

function log(msg, cls = "") {
  const p = document.createElement("div");
  p.className = cls;
  p.textContent = msg;
  uploadLog.prepend(p);
}

// ---- Очистка базы ----
document.getElementById("clearBtn").onclick = async () => {
  if (!confirm("Удалить все документы и индекс?")) return;
  await fetch("/api/clear", { method: "POST" });
  log("База очищена", "ok");
  refreshStats();
};

// ---- Чат ----
function addMsg(role, html) {
  const div = document.createElement("div");
  div.className = "msg " + role;
  div.innerHTML = `<div class="bubble">${html}</div>`;
  messages.appendChild(div);
  messages.scrollTop = messages.scrollHeight;
  return div.querySelector(".bubble");
}

function escapeHtml(s) {
  return s.replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
}

form.addEventListener("submit", async e => {
  e.preventDefault();
  const q = questionEl.value.trim();
  if (!q) return;

  addMsg("user", escapeHtml(q));
  questionEl.value = "";
  sendBtn.disabled = true;

  const bubble = addMsg("bot", '<span class="typing">Думаю</span>');

  try {
    const r = await fetch("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: q }),
    });
    const d = await r.json();
    if (d.error) {
      bubble.textContent = "Ошибка: " + d.error;
    } else {
      let html = escapeHtml(d.answer);
      if (d.sources && d.sources.length) {
        html += `<details class="sources"><summary>Источники (${d.sources.length})</summary><ul>` +
          d.sources.map(s =>
            `<li><code>${escapeHtml(s.file)}#${s.id}</code> · score ${s.score}</li>`
          ).join("") + "</ul></details>";
      }
      bubble.innerHTML = html;
    }
  } catch (err) {
    bubble.textContent = "Ошибка запроса: " + err.message;
  } finally {
    sendBtn.disabled = false;
    messages.scrollTop = messages.scrollHeight;
  }
});

questionEl.addEventListener("keydown", e => {
  if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); form.requestSubmit(); }
});
