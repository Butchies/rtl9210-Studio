"use strict";
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];

/* ---------- Design, Start, Abschied, Dialoge ---------- */
const THEMES = { ocean: ["Ozean", "#38bdf8", "#22d3ee"], neon: ["Neon Lila", "#a46bff", "#ff6fc4"], sunset: ["Sunset", "#ff7a45", "#ff4f9a"], emerald: ["Smaragd", "#2fd38f", "#a3e635"], gold: ["Gold Lounge", "#f5b544", "#ffdf8a"], mono: ["Mitternacht", "#e5e5e5", "#9ca3af"], light: ["Hell (Blau-Weiß)", "#0b63e5", "#38bdf8"] };
function setTheme(t, save) {
  if (!THEMES[t]) t = "ocean";
  document.body.dataset.theme = t;
  try { localStorage.setItem("rtl-theme", t); } catch (e) { }
  $$("#themes button").forEach(b => b.setAttribute("aria-pressed", b.dataset.t === t));
  if (save) api("/api/settings", { theme: t }).catch(() => { });
}
(function themes() {
  const box = $("#themes"); if (!box) return;
  box.innerHTML = Object.entries(THEMES).map(([k, v]) => `<button type="button" data-t="${k}" title="${v[0]}" aria-label="Design ${v[0]}" style="--c1:${v[1]};--c2:${v[2]}"></button>`).join("");
  $$("#themes button").forEach(b => b.onclick = () => setTheme(b.dataset.t, true));
  let t = "ocean"; try { t = localStorage.getItem("rtl-theme") || t; } catch (e) { }
  setTheme(t, false);
})();
(function splash() {
  const sp = $("#splash"); if (!sp) return;
  const quick = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const leave = () => { if (sp.classList.contains("leave")) return; sp.classList.add("leave"); setTimeout(() => sp.remove(), 950); };
  sp.addEventListener("click", leave);
  setTimeout(leave, quick ? 400 : 2600);
})();
function dlg(msg, ok, cancel) {
  return new Promise(res => {
    const bg = document.createElement("div"); bg.className = "dlgbg";
    bg.innerHTML = `<div class="dlg" role="dialog" aria-modal="true"><p></p><div class="row"></div></div>`;
    bg.querySelector("p").textContent = msg;
    const row = bg.querySelector(".row"), done = v => { bg.remove(); res(v); };
    if (cancel) { const c = document.createElement("button"); c.className = "btn sec"; c.textContent = cancel; c.onclick = () => done(false); row.appendChild(c); }
    const o = document.createElement("button"); o.className = "btn"; o.textContent = ok; o.onclick = () => done(true); row.appendChild(o);
    bg.addEventListener("keydown", e => { if (e.key === "Escape") done(false); });
    document.body.appendChild(bg); o.focus();
  });
}
const ask = m => dlg(m, "Ja", "Abbrechen"), say = m => dlg(m, "OK", null);

const TOKEN = document.querySelector('meta[name=token]').content;
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function api(path, body) {
  const opt = body === undefined ? {} : { method: "POST", headers: { "X-RTL-Token": TOKEN, "Content-Type": "application/json" }, body: JSON.stringify(body) };
  const r = await fetch(path, opt);
  const j = await r.json();
  if (!r.ok || j.ok === false) throw new Error(j.fehler || ("Fehler " + r.status));
  return j;
}
async function job(id, onLog) {
  for (;;) {
    const { job: j } = await api("/api/job?id=" + id);
    onLog(j);
    if (j.state !== "läuft") return j;
    await sleep(500);
  }
}

/* ---------- Navigation ---------- */
const ico = { home: '<path d="M3 11l9-8 9 8v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>', firmware: '<rect x="5" y="5" width="14" height="14" rx="2"/><path d="M9 1v4M15 1v4M9 19v4M15 19v4M1 9h4M1 15h4M19 9h4M19 15h4"/>', config: '<path d="M4 6h10M18 6h2M4 12h4M12 12h8M4 18h12"/><circle cx="16" cy="6" r="2"/><circle cx="10" cy="12" r="2"/><circle cx="18" cy="18" r="2"/>', backup: '<path d="M12 3v12M7 10l5 5 5-5M4 20h16"/>', unbrick: '<path d="M14 6l4 4-9 9H5v-4zM12 8l4 4"/>', trim: '<path d="M4 17l5-5 4 4 7-8M15 8h5v5"/>', drivers: '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>', updates: '<path d="M20 12a8 8 0 1 1-3-6.2M20 4v5h-5"/>', assist: '<path d="M9 11l3 3 8-8M20 12v7a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h9"/>', docs: '<path d="M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3zM5 17a3 3 0 0 1 3-3h11"/>' };
const pages = [["home", "Übersicht", "Dein USB-NVMe-Gehäuse auf einen Blick"], ["assist", "Assistent", "Geführt durch alles, mit allen Funktionen"], ["firmware", "Firmware", "Version wählen und das Flashen vorbereiten"], ["config", "Konfiguration", "Die .cfg-Variablen bearbeiten"], ["backup", "Sicherung", "Dumps und eigene Konfigurationen"], ["unbrick", "Unbrick", "Geführte Rettung für Gehäuse ohne Erkennung"], ["trim", "Linux TRIM", "udev-Regel für TRIM über USB"], ["drivers", "Treiber", "USB-Treiber prüfen und Geräte neu einlesen"], ["updates", "Updates", "Automatisch bei neuem GitHub-Release"], ["docs", "Anleitung", "Schritt für Schritt, alles auf Deutsch"]];
const loaded = {};
pages.forEach(([id, t]) => {
  const b = document.createElement("button"); b.dataset.id = id;
  b.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${ico[id]}</svg>${esc(t)}`;
  b.onclick = () => go(id); $("#nav").appendChild(b);
});
function go(id) {
  const p = pages.find(x => x[0] === id);
  $$(".pg").forEach(e => e.classList.toggle("on", e.id === "p-" + id));
  $$("#nav button").forEach(b => b.setAttribute("aria-current", b.dataset.id === id));
  $("#hTitle").textContent = p[1]; $("#hSub").textContent = p[2]; $("#pages").scrollTop = 0;
  if (init[id] && (!loaded[id] || id === "backup")) { loaded[id] = id !== "backup"; init[id](); }
}
$$("[data-go]").forEach(b => b.onclick = () => go(b.dataset.go));

function pill(txt, kind) { return `<span class="pill ${kind}">${esc(txt)}</span>`; }
function fail(el, e) { el.textContent = "Fehler: " + e.message; }

/* ---------- Start ---------- */
let INFO = null;
(async function start() {
  INFO = await api("/api/info");
  if (INFO.settings && INFO.settings.theme) setTheme(INFO.settings.theme, false);
  $("#fwRepoName").textContent = INFO.fw_repo; $("#fwRepo2").textContent = INFO.fw_repo;
  go("home"); scan(); refreshChecks(); pollUpdates(); sysLoad();
  setInterval(() => fetch("/api/ping").catch(() => { }), 15000); fetch("/api/ping");
})().catch(e => { document.body.insertAdjacentHTML("afterbegin", `<p style="padding:20px">Der Programm-Server antwortet nicht: ${esc(e.message)}</p>`); });
$("#quitBtn").onclick = async () => {
  if (!await ask("RTL9210 Studio beenden?")) return;
  const g = $("#goodbye"); g.classList.add("on"); await sleep(matchMedia("(prefers-reduced-motion: reduce)").matches ? 300 : 1400);
  try { await api("/api/quit", {}); } catch (e) { }
  g.innerHTML = '<div><b>Bis bald!</b><p>Du kannst dieses Fenster schließen.</p></div>';
};

/* ---------- Übersicht ---------- */
async function scan() {
  const b = $("#scanBtn"); b.disabled = true; b.textContent = "Suche läuft ...";
  try {
    const r = await api("/api/devices");
    S.dev = (r.devices || [])[0] || null; S.fam = S.dev ? (S.dev.familie || "") : "";
    if (!r.ok) $("#devBox").innerHTML = `<dl class="kv"><dt>Status</dt><dd>${esc(r.meldung)}</dd></dl>`;
    else if (!r.devices.length) $("#devBox").innerHTML = `<dl class="kv"><dt>Status</dt><dd>${pill("kein Gerät", "warn")}</dd></dl><p class="note" style="margin:8px 0 0">Kein Realtek-Gehäuse gefunden. Anschließen und erneut suchen.</p>`;
    else $("#devBox").innerHTML = r.devices.map(d => `<dl class="kv"><dt>Status</dt><dd>${pill(d.status === "OK" ? "verbunden" : d.status || "verbunden", "ok")}</dd><dt>Chip</dt><dd>${esc(d.chip)}</dd><dt>Name</dt><dd>${esc(d.name)}</dd>${d.pid ? `<dt>VID:PID</dt><dd>${esc(d.vid)}:${esc(d.pid)}</dd>` : ""}${d.serial ? `<dt>Seriennr.</dt><dd>${esc(d.serial)}</dd>` : ""}</dl>`).join("<hr>") + `<p class="note" style="margin:8px 0 0">Die Firmware-Version liest das Realtek-Werkzeug aus.</p>`;
  } catch (e) { $("#devBox").innerHTML = `<dl class="kv"><dt>Status</dt><dd>${esc(e.message)}</dd></dl>`; }
  b.disabled = false; b.textContent = "Erneut suchen";
}
$("#scanBtn").onclick = scan;
async function refreshChecks() {
  const d = await api("/api/dump/list");
  $("#checks").innerHTML = (d.items.length ? pill("Sicherung vorhanden: ja (" + d.items.length + ")", "ok") : pill("Sicherung vorhanden: nein", "warn")) +
    pill("Erst das Laufwerk entfernen, dann flashen", "info");
}
function banner(html) { const b = $("#updBanner"); b.hidden = !html; b.innerHTML = html || ""; }

/* ---------- Firmware ---------- */
const S = { dev: null, fam: "", fw: null, prepared: null };
let FW = [], fwChosen = null, cfgAll = [], tool = null, workDir = null;

var init = {};
init.firmware = async function () {
  try {
    const r = await api("/api/firmware?familie=" + encodeURIComponent(S.fam)); FW = r.items; $("#fwSrc").textContent = r.quelle;
    const chips = [...new Set(FW.map(f => f.chip))];
    $("#fwChip").innerHTML = '<option value="">alle</option>' + chips.map(c => `<option>${esc(c)}</option>`).join("");
    drawFw();
    const c = await api("/api/configs"); cfgAll = c.items; drawCfgSel();
    const own = await api("/api/cfg/own"); cfgAll = [...own.items.map(n => n), ...cfgAll];
    drawCfgSel();
  } catch (e) { $("#fwSrc").textContent = e.message; }
  fillDumpSel();
};
async function fillDumpSel() {
  const d = await api("/api/dump/list");
  $("#fwDump").innerHTML = '<option value="">nicht ändern</option>' + d.items.map(n => `<option>${esc(n)}</option>`).join("");
}
function drawFw() {
  const f = $("#fwChip").value;
  $("#fwBody").innerHTML = FW.filter(x => !f || x.chip === f).map((x, i) => `<tr><td>${esc(x.chip)}</td><td style="font-family:var(--f-m)">${esc(x.version)}</td><td>${x.fit !== "unk" ? pill(x.fit === "ok" ? (x.empfohlen ? "empfohlen für dein Gerät" : "passt") : "passt nicht", x.fit === "ok" ? "ok" : "bad") + " " : ""}${x.hint ? pill(x.hint, x.level) : ""}</td><td><button class="btn sec" data-f="${esc(x.file)}">Wählen</button></td></tr>`).join("");
  $$("#fwBody button").forEach(b => b.onclick = () => { fwChosen = FW.find(x => x.file === b.dataset.f); $("#fwSel").innerHTML = `Gewählt: <b>${esc(fwChosen.chip)} ${esc(fwChosen.version)}</b> ${fwChosen.hint ? pill(fwChosen.hint, fwChosen.level) : ""}`; updGo(); });
}
$("#fwChip").onchange = drawFw;
function drawCfgSel() {
  const q = $("#fwCfgSearch").value.toLowerCase();
  $("#fwCfg").innerHTML = cfgAll.filter(n => n.toLowerCase().includes(q)).map(n => `<option>${esc(n)}</option>`).join("");
}
$("#fwCfgSearch").oninput = drawCfgSel;
function updGo() { $("#fwGo").disabled = !(fwChosen && $("#fwBackup").checked && $("#fwBare").checked); }
$("#fwBackup").onchange = $("#fwBare").onchange = updGo;
$("#fwGo").onclick = async () => {
  const log = $("#fwLog"), bar = $("#fwBar"); log.textContent = ""; bar.style.width = "0";
  $("#fwGo").disabled = true;
  try {
    let serial = "";
    const dn = $("#fwDump").value;
    if (dn) serial = (await api("/api/dump/get?name=" + encodeURIComponent(dn))).serial || "";
    const { job: id } = await api("/api/flash/prepare", { firmware: fwChosen.file, cfg: $("#fwCfg").value || "", serial, comment_ips: $("#fwIps").checked, backup_ok: $("#fwBackup").checked, translate: false, familie: S.fam, force_chip: fwChosen.fit === "bad" && await ask("Diese Firmware passt nicht zu deinem Chip (" + S.fam + "). Das kann das Gehäuse unbrauchbar machen. Wirklich fortfahren?"), force: fwChosen.version.startsWith("1.32.87") && await ask("Diese Version ist laut Repo instabil. Trotzdem fortfahren?") });
    const j = await job(id, j => { log.textContent = j.log.join("\n"); log.scrollTop = 1e9; bar.style.width = (j.progress * 100) + "%"; });
    if (j.state === "fertig") { tool = j.result.tool; workDir = j.result.dir; $("#fwLaunch").disabled = false; $("#fwFolder").disabled = false; }
  } catch (e) { log.textContent += "\nFehler: " + e.message; }
  updGo();
};
$("#fwLaunch").onclick = async () => { try { await api("/api/flash/launch", { tool }); $("#fwLog").textContent += "\nWerkzeug gestartet. Dort Konfiguration prüfen und auf Flash/Update klicken."; } catch (e) { $("#fwLog").textContent += "\nFehler: " + e.message; } };
$("#fwFolder").onclick = () => api("/api/folder/open", { pfad: workDir }).catch(e => say(e.message));

/* ---------- Konfiguration ---------- */
let cfgVars = [], cfgInfo = {};
init.config = async function () {
  const [a, b, v] = await Promise.all([api("/api/configs"), api("/api/cfg/own"), api("/api/cfg/vars")]);
  cfgInfo = v.vars;
  $("#cfgList").innerHTML = [...b.items.map(n => `<option value="${esc(n)}">Eigene: ${esc(n)}</option>`), ...a.items.map(n => `<option value="${esc(n)}">${esc(n)}</option>`)].join("");
};
$("#cfgLoad").onclick = async () => {
  try {
    const r = await api("/api/cfg/load?name=" + encodeURIComponent($("#cfgList").value));
    cfgVars = r.vars; $("#cfgText").value = r.text; $("#cfgName").value = $("#cfgList").value; drawCfg();
    $("#cfgMsg").textContent = "Geladen (" + r.quelle + ").";
  } catch (e) { fail($("#cfgMsg"), e); }
};
function drawCfg() {
  const q = $("#cfgSearch").value.toLowerCase();
  $("#cfgBody").innerHTML = cfgVars.map((c, i) => c.key.toLowerCase().includes(q) ? `<tr><td><input type="checkbox" data-a="${i}" ${c.active ? "checked" : ""} aria-label="${esc(c.key)} aktiv"></td><td style="font-family:var(--f-m)">${esc(c.key)}</td><td><input type="text" data-v="${i}" value="${esc(c.value)}" aria-label="${esc(c.key)}" style="width:150px"></td><td>${esc((cfgInfo[c.key] || {}).text || "")}</td></tr>` : "").join("");
  $$("#cfgBody [data-a]").forEach(e => e.onchange = () => cfgVars[e.dataset.a].active = e.checked);
  $$("#cfgBody [data-v]").forEach(e => e.oninput = () => cfgVars[e.dataset.v].value = e.value);
}
$("#cfgSearch").oninput = drawCfg;
function setVar(k, v) { const c = cfgVars.find(x => x.key === k); if (c) { c.value = v; c.active = true; } else cfgVars.push({ key: k, value: v, active: true }); }
$("#cfgLow").onclick = () => { if (!cfgVars.length) { $("#cfgMsg").textContent = "Erst eine Konfiguration laden."; return; } setVar("U2_MAXPWR", "0xfa"); setVar("U3_MAXPWR", "0x70"); setVar("LATE_INIT_DISK", "0x1"); drawCfg(); $("#cfgMsg").textContent = "Low-Power-Profil gesetzt: U2_MAXPWR 0xfa, U3_MAXPWR 0x70, LATE_INIT_DISK 0x1. Mit Übernehmen in den Text schreiben."; };
$("#cfgApply").onclick = async () => { try { const r = await api("/api/cfg/apply", { text: $("#cfgText").value, vars: cfgVars }); $("#cfgText").value = r.text; $("#cfgMsg").textContent = "Änderungen im Text übernommen."; } catch (e) { fail($("#cfgMsg"), e); } };
$("#cfgSave").onclick = async () => { try { const r = await api("/api/cfg/save", { name: $("#cfgName").value, text: $("#cfgText").value }); $("#cfgMsg").textContent = "Gespeichert: " + r.pfad; } catch (e) { fail($("#cfgMsg"), e); } };

/* ---------- Sicherung ---------- */
init.backup = async function () {
  const [d, o] = await Promise.all([api("/api/dump/list"), api("/api/cfg/own")]);
  $("#dumpList").innerHTML = d.items.length ? d.items.map(n => `<li>${esc(n)} <button class="btn sec" data-t="${esc(n)}" style="padding:3px 10px">in cfg umwandeln</button></li>`).join("") : "<li>Noch keine Dumps.</li>";
  $$("#dumpList [data-t]").forEach(b => b.onclick = async () => { try { const r = await api("/api/dump/tocfg", { name: b.dataset.t }); $("#dumpMsg").textContent = "Umgewandelt: " + r.gespeichert.join(", "); init.backup(); } catch (e) { fail($("#dumpMsg"), e); } });
  $("#ownList").innerHTML = o.items.length ? o.items.map(n => `<li>${esc(n)}</li>`).join("") : "<li>Noch keine eigenen Dateien.</li>";
  if (!loaded.repoDumps) {
    loaded.repoDumps = true;
    api("/api/repo/dumps").then(r => {
      $("#repoDumps").innerHTML = r.items.map(n => `<li>${esc(n)} <button class="btn sec" data-r="${esc(n)}" style="padding:2px 9px">als Vorlage</button></li>`).join("");
      $$("#repoDumps [data-r]").forEach(b => b.onclick = async () => { try { const x = await api("/api/repo/dump/tocfg", { name: b.dataset.r }); $("#dumpMsg").textContent = "Vorlage angelegt: " + x.gespeichert.join(", "); init.backup(); } catch (e) { fail($("#dumpMsg"), e); } });
    }).catch(() => { });
  }
  refreshChecks();
};
$("#dumpImport").onclick = async () => {
  const f = $("#dumpFile").files[0]; if (!f) { $("#dumpMsg").textContent = "Bitte eine Datei wählen."; return; }
  try { const text = await f.text(); const r = await api("/api/dump/import", { text, label: $("#dumpLabel").value || f.name.replace(/\.[^.]+$/, "") }); $("#dumpMsg").textContent = "Importiert als " + r.name + (r.serial ? " (SERIAL " + r.serial + ")" : ""); init.backup(); } catch (e) { fail($("#dumpMsg"), e); }
};
$("#openData").onclick = () => api("/api/folder/open", { pfad: INFO.daten }).catch(e => say(e.message));

/* ---------- Unbrick ---------- */
const ub = ["Gehäuse vom Computer trennen und das Laufwerk entfernen.", "Gehäuse öffnen und den SPI-Flash-Chip finden: meist ein 8-poliger Chip mit 2 x 3 mm. Aufschrift zum Beispiel P25Q40SH, FM25Q04A oder PUYA P25D40H.", "Datenblatt des Chips suchen und die Pins CS# und VCC (oder CS# und Hardware-Reset) bestimmen. Meist ist VCC Pin 8 und CS# Pin 1.", "CS# und VCC kurzschließen. Besser: einen SPI-Programmer wie den CH341A benutzen. Dann entfallen die nächsten Schritte, du flashst die Firmware direkt.", "Realtek-Werkzeug (UTHSB_MPtool) starten.", "Gehäuse anschließen und den Kurzschluss halten, 10 bis 15 Sekunden oder bis Computer oder Werkzeug das Gerät erkennen.", "Im Werkzeug auf Flash/Update klicken und warten, bis der Vorgang fertig ist."];
init.unbrick = function () {
  $("#ubSteps").innerHTML = ub.map((s, i) => `<li><label><input type="checkbox" data-i="${i}"><span>${esc(s)}</span></label></li>`).join("");
  const act = { 0: [["Gerät suchen", "scan"]], 4: [["Realtek-Werkzeug starten", "tool"], ["Zum Assistenten (vorbereiten)", "assist"]], 5: [["Gerät suchen", "scan"], ["Hardware neu einlesen", "drv"]], 6: [["Gerät suchen", "scan"]] };
  $$("#ubSteps li").forEach((li, i) => (act[i] || []).forEach(([t, k]) => {
    const b = document.createElement("button"); b.className = "btn sec"; b.style.margin = "8px 8px 0 0"; b.textContent = t;
    const out = document.createElement("div"); out.className = "note"; li.appendChild(b); li.appendChild(out);
    b.onclick = async () => {
      try {
        if (k === "scan") { const r = await api("/api/devices"); out.textContent = r.devices.length ? "Gefunden: " + r.devices.map(d => d.name + " (" + d.chip + ")").join(", ") : "Kein Realtek-Gerät gefunden."; }
        else if (k === "tool") { if (!S.prepared) { out.textContent = "Erst im Assistenten die Firmware vorbereiten."; return; } await api("/api/flash/launch", { tool: S.prepared.tool }); out.textContent = "Werkzeug gestartet."; }
        else if (k === "drv") { out.textContent = (await api("/api/drivers/repair", { id: null })).text; }
        else go("assist");
      } catch (e) { out.textContent = "Fehler: " + e.message; }
    };
  }));
  $$("#ubSteps input").forEach(c => c.onchange = () => { c.closest("li").classList.toggle("done", c.checked); const n = $$("#ubSteps input:checked").length; $("#ubMsg").textContent = n === ub.length ? "Alle Schritte erledigt. Gerät neu verbinden und prüfen." : n + " von " + ub.length + " Schritten erledigt."; });
};

/* ---------- TRIM ---------- */
init.trim = async function () {
  try { const r = await api("/api/trim/rule?product=RTL9210CN"); $("#prodList").innerHTML = r.vorschlaege.map(p => `<option value="${esc(p)}">`).join(""); if (r.vorschlaege[0]) $("#prod").value = r.vorschlaege[0]; $("#trimApply").disabled = !r.linux; $("#trimCheck").disabled = !r.linux; } catch (e) { }
};
$("#trimBtn").onclick = async () => { try { const r = await api("/api/trim/rule?product=" + encodeURIComponent($("#prod").value)); $("#trimOut").textContent = "# " + r.datei + "\n" + r.rule + "\n# danach:\nudevadm control --reload-rules\nudevadm trigger\nlsblk -D"; } catch (e) { $("#trimOut").textContent = "Fehler: " + e.message; } };
$("#trimApply").onclick = async () => { try { const r = await api("/api/trim/apply", { product: $("#prod").value }); $("#trimOut").textContent = r.meldung; } catch (e) { $("#trimOut").textContent = "Fehler: " + e.message; } };
$("#trimCheck").onclick = async () => { const r = await api("/api/trim/check"); const l = $("#trimLsblk"); l.style.display = "block"; l.textContent = r.text + "\nNullen bei DISC-GRAN und DISC-MAX bedeuten: kein TRIM."; };

/* ---------- Treiber ---------- */
init.drivers = function () { drvScan(); if (INFO && INFO.windows && !INFO.admin) $("#elevBtn").hidden = false; };
$("#elevBtn").onclick = async () => { try { await api("/api/system/elevate", {}); document.body.innerHTML = '<p style="padding:30px;font:18px sans-serif">Das Programm startet neu mit Administratorrechten ...</p>'; } catch (e) { say(e.message); } };
async function drvScan() {
  $("#drvGrid").innerHTML = '<div class="card">Prüfe ...</div>';
  try {
    const r = await api("/api/drivers");
    if (!r.items.length) { $("#drvGrid").innerHTML = `<div class="card"><h3>Hinweis</h3><p style="margin:0">${esc(r.meldung)}</p></div>`; return; }
    $("#drvGrid").innerHTML = r.items.map(d => `<div class="card"><h3>${esc(d.Name || "Gerät")}</h3><dl class="kv"><dt>Status</dt><dd>${pill(d.Status || "?", d.Status === "OK" ? "ok" : "warn")}</dd><dt>Klasse</dt><dd>${esc(d.Class || "")}</dd><dt>Treiber</dt><dd>${esc(d.Service || "")}</dd></dl><p class="note" style="margin:8px 0">${esc(d.Id)}</p><button class="btn sec" data-id="${esc(d.Id)}">Gerät neu starten</button></div>`).join("");
    $$("#drvGrid [data-id]").forEach(b => b.onclick = () => repair(b.dataset.id));
  } catch (e) { $("#drvGrid").innerHTML = `<div class="card">${esc(e.message)}</div>`; }
}
async function repair(id) {
  const l = $("#drvLog"); l.style.display = "block"; l.textContent = "Läuft ...";
  try { l.textContent = (await api("/api/drivers/repair", { id })).text; }
  catch (e) { l.textContent = "Fehler: " + e.message; if (/Administrator/.test(e.message) && INFO && INFO.windows) $("#elevBtn").hidden = false; }
}
$("#drvScan").onclick = drvScan; $("#drvRepairAll").onclick = () => repair(null);

/* ---------- Updates ---------- */
let UPD = null;
function showUpd(st) {
  if (!st) return;
  const a = st.app, f = st.fw; UPD = a;
  if (a) {
    $("#curV").textContent = a.current; $("#newV").textContent = a.latest || "unbekannt";
    $("#upMsg").innerHTML = a.state === "neu" ? pill("Neues Release " + a.latest, "warn") + (a.asset ? "" : " Im Release fehlt die Setup-Datei.") : esc(a.meldung || (a.state === "aktuell" ? "Du hast die neueste Version." : ""));
    $("#upInstall").disabled = !(a.state === "neu" && a.asset); $("#upInstall").className = a.state === "neu" && a.asset ? "btn" : "btn sec";
    banner(a.state === "neu" ? `Neue Version <b>${esc(a.latest)}</b> ist da. <a href="#" id="bnGo">Zu den Updates</a>` : "");
    const g = $("#bnGo"); if (g) g.onclick = e => { e.preventDefault(); go("updates"); };
  }
  if (f) $("#fwUpd").innerHTML = f.state === "neu" ? pill(f.meldung, "warn") : esc(f.meldung || "");
  if (f && f.state === "neu") banner(($("#updBanner").innerHTML ? $("#updBanner").innerHTML + "<br>" : "") + esc(f.meldung));
}
async function pollUpdates() { try { showUpd(await api("/api/updates/state")); } catch (e) { } }
init.updates = async function () {
  const s = INFO.settings; $("#updRepo").value = s.update_repo || "";
  $("#optAuto").checked = s.auto_check; $("#optFw").checked = s.watch_fw; $("#optSilent").checked = s.silent; $("#optDe").checked = s.translate;
  $("#curV").textContent = INFO.version; pollUpdates();
  [["#optAuto", "auto_check"], ["#optFw", "watch_fw"], ["#optSilent", "silent"], ["#optDe", "translate"]].forEach(([sel, k]) => $(sel).onchange = async e => { INFO.settings = (await api("/api/settings", { [k]: e.target.checked })).settings; });
};
$("#updSaveRepo").onclick = async () => { try { INFO.settings = (await api("/api/settings", { update_repo: $("#updRepo").value.trim() })).settings; $("#upMsg").textContent = "Repo gespeichert."; } catch (e) { fail($("#upMsg"), e); } };
$("#upCheck").onclick = async () => { const B = $("#upBar"); B.style.width = "40%"; $("#upMsg").textContent = "Frage GitHub ab ..."; try { showUpd(await api("/api/updates/check", {})); } catch (e) { fail($("#upMsg"), e); } B.style.width = "100%"; setTimeout(() => B.style.width = "0", 800); };
$("#upInstall").onclick = async () => {
  if (!await ask("Update jetzt herunterladen und installieren? Das Programm schließt sich dabei.")) return;
  try { const { job: id } = await api("/api/updates/install", {}); await job(id, j => { $("#upBar").style.width = (j.progress * 100) + "%"; $("#upMsg").textContent = j.log[j.log.length - 1] || ""; }); } catch (e) { fail($("#upMsg"), e); }
};
$("#fwSeen").onclick = async () => { await api("/api/updates/fwseen", {}); $("#fwUpd").textContent = "Als gesehen markiert."; banner(""); };

/* ---------- Anleitung ---------- */
function md(src) {
  const L = src.replace(/\r/g, "").split("\n"); let o = "", i = 0;
  const inl = t => esc(t).replace(/`([^`]+)`/g, "<code>$1</code>").replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>").replace(/__([^_]+)__/g, "<b>$1</b>").replace(/\[([^\]]+)\]\((https?:[^)\s]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>').replace(/\[([^\]]+)\]\([^)]*\)/g, "$1");
  while (i < L.length) {
    const l = L[i];
    if (l.startsWith("```")) { let c = ""; i++; while (i < L.length && !L[i].startsWith("```")) c += L[i++] + "\n"; i++; o += `<pre>${esc(c)}</pre>`; continue; }
    let m;
    if ((m = l.match(/^(#{1,4})\s+(.*)/))) { o += `<h${m[1].length + 1}>${inl(m[2])}</h${m[1].length + 1}>`; i++; continue; }
    if (l.startsWith("|")) { const rows = []; while (i < L.length && L[i].startsWith("|")) rows.push(L[i++]); const cells = r => r.replace(/^\||\|$/g, "").split("|").map(x => x.trim()); o += '<div class="tw"><table><thead><tr>' + cells(rows[0]).map(c => `<th>${inl(c)}</th>`).join("") + "</tr></thead><tbody>" + rows.slice(2).map(r => "<tr>" + cells(r).map(c => `<td>${inl(c)}</td>`).join("") + "</tr>").join("") + "</tbody></table></div>"; continue; }
    if (/^\s*([-*]|\d+\.)\s+/.test(l)) { const ord = /^\s*\d+\./.test(l); let it = ""; while (i < L.length && /^\s*([-*]|\d+\.)\s+/.test(L[i])) it += `<li>${inl(L[i++].replace(/^\s*([-*]|\d+\.)\s+/, ""))}</li>`; o += ord ? `<ol>${it}</ol>` : `<ul>${it}</ul>`; continue; }
    if (l.trim() === "") { i++; continue; }
    let p = l; i++; while (i < L.length && L[i].trim() && !/^(#|```|\||\s*([-*]|\d+\.)\s)/.test(L[i])) p += " " + L[i++]; o += `<p>${inl(p)}</p>`;
  }
  return o;
}
async function showDoc(k) { try { const r = await api("/api/docs/" + k); $("#docBox").innerHTML = md(r.text); } catch (e) { $("#docBox").textContent = e.message; } }
init.docs = () => showDoc("manual");
$$("[data-doc]").forEach(b => b.onclick = () => { $$("[data-doc]").forEach(x => x.className = "btn sec"); b.className = "btn"; showDoc(b.dataset.doc); });

/* Links in den Standardbrowser, nicht im Programmfenster öffnen */
document.addEventListener("click", e => {
  const a = e.target.closest("a[href^='http']");
  if (!a) return;
  e.preventDefault();
  api("/api/open-url", { url: a.href }).catch(() => { });
});

window.addEventListener("pywebviewready", () => document.documentElement.classList.add("native"));

/* ---------- Systemprüfung ---------- */
const LV = { ok: ["in Ordnung", "ok"], warn: ["Hinweis", "warn"], bad: ["fehlt", "bad"] };
function sysDraw(items) {
  $("#sysList").innerHTML = items.map(i => `<li>${pill(LV[i.level][0], LV[i.level][1])}<b>${esc(i.name)}</b><span>${esc(i.detail)}</span>${i.fix ? `<button class="btn" data-fix="${esc(i.fix)}" style="padding:4px 12px">${i.fix === "ordner" ? "Ordner öffnen" : "Jetzt einrichten"}</button>` : "<span></span>"}</li>`).join("");
  $$("#sysList [data-fix]").forEach(b => b.onclick = () => sysFix(b));
  const bad = items.filter(i => i.level === "bad"), warn = items.filter(i => i.level === "warn");
  const bn = $("#sysBanner");
  if (bad.length) { bn.hidden = false; bn.innerHTML = `<b>Systemprüfung:</b> ${bad.length} wichtige${bad.length > 1 ? "" : "r"} Punkt${bad.length > 1 ? "e fehlen" : " fehlt"}: ${bad.map(x => esc(x.name)).join(", ")}. Details weiter unten.`; }
  else bn.hidden = true;
  const ok = items.every(i => i.level === "ok");
  $("#sysCard h3").firstChild.textContent = ok ? "Systemprüfung: alles installiert " : "Systemprüfung ";
}
async function sysLoad() { try { sysDraw((await api("/api/system")).items); } catch (e) { $("#sysList").innerHTML = `<li>${esc(e.message)}</li>`; } }
async function sysFix(btn) {
  btn.disabled = true;
  try {
    const r = await api("/api/system/fix", { id: btn.dataset.fix });
    if (r.job) await job(r.job, j => { btn.textContent = j.log.length ? j.log[j.log.length - 1].slice(0, 40) : "läuft ..."; });
  } catch (e) { say(e.message); }
  sysDraw((await api("/api/system/recheck", {})).items);
}
$("#sysRe").onclick = async () => { $("#sysList").innerHTML = "<li>Prüfe ...</li>"; sysDraw((await api("/api/system/recheck", {})).items); };


/* ---------- Assistent ---------- */
const AS = { fw: [], cfg: [], ok: {} };
function asFw() { return AS.fw.find(f => f.file === $("#as4Fw").value) || null; }
function asRefresh() {
  const f = asFw();
  const d = {
    1: !!S.dev,
    2: !INFO.windows || INFO.admin,
    3: AS.dumps > 0,
    4: !!f && f.fit !== "bad",
    5: $("#as5Ok").checked,
    6: !!S.prepared,
    7: $("#as7Ok").checked && !!S.prepared,
    8: !!AS.after,
  };
  const blocking = d[1] && d[3] && d[4] && d[5];
  $("#as6Go").disabled = !blocking;
  $("#as6Why").textContent = blocking ? "" : "Erst nötig: " + [!d[1] && "Gerät erkennen", !d[3] && "Sicherung importieren", !d[4] && "passende Firmware wählen", !d[5] && "SSD entfernen bestätigen"].filter(Boolean).join(", ") + ".";
  let n = 0, cur = 0;
  for (let i = 1; i <= 8; i++) {
    const li = $("#as" + i); li.classList.toggle("done", !!d[i]); if (d[i]) n++;
    if (!d[i] && !cur && !(i === 2)) cur = i;
  }
  for (let i = 1; i <= 8; i++) { const li = $("#as" + i); li.classList.toggle("cur", i === cur); li.classList.toggle("lock", cur && i > cur + 1); }
  $("#asProg").textContent = n + " von 8 Schritten erledigt";
}
async function asScan(infoSel) {
  const el = $(infoSel); el.textContent = "Suche läuft ...";
  try {
    const r = await api("/api/devices"); S.dev = (r.devices || [])[0] || null; S.fam = S.dev ? (S.dev.familie || "") : "";
    el.innerHTML = S.dev ? `${pill("gefunden", "ok")} <b>${esc(S.dev.name)}</b>, Chip <b>${esc(S.dev.chip)}</b>${S.fam ? ", Familie " + esc(S.fam) : ", Familie nicht sicher erkannt"}` : `${pill("kein Gerät", "warn")} Kein Realtek-Gehäuse gefunden. Anschließen und erneut suchen.`;
  } catch (e) { el.textContent = "Fehler: " + e.message; }
  return !!S.dev;
}
async function asLoadFw() {
  const r = await api("/api/firmware?familie=" + encodeURIComponent(S.fam)); AS.fw = r.items;
  const all = $("#as4All").checked, keep = $("#as4Fw").value;
  const list = AS.fw.filter(f => all || S.fam === "" || f.fit !== "bad");
  $("#as4Fw").innerHTML = list.map(f => `<option value="${esc(f.file)}">${esc(f.chip)} ${esc(f.version)}${f.empfohlen ? "  (empfohlen)" : ""}${f.fit === "bad" ? "  (passt nicht)" : ""}</option>`).join("");
  const rec = list.find(f => f.empfohlen); $("#as4Fw").value = keep && list.some(f => f.file === keep) ? keep : (rec || list[0] || {}).file || "";
  const f = asFw();
  $("#as4Info").innerHTML = (S.fam ? `Dein Chip: <b>${esc(S.fam)}</b>. ` : "Chip nicht erkannt, prüfe selbst. ") + (rec ? `Empfohlen: <b>${esc(rec.chip)} ${esc(rec.version)}</b>. ` : S.fam ? "Für diesen Chip ist im Repo keine bestätigte Firmware. " : "") + (f ? pill(f.fit === "ok" ? "passt zu deinem Gerät" : f.fit === "bad" ? "passt nicht, nicht flashen" : "Passung unbekannt", f.fit === "ok" ? "ok" : f.fit === "bad" ? "bad" : "warn") + (f.hint ? " " + pill(f.hint, f.level) : "") : "");
  asRefresh();
}
async function asLoadCfg() {
  const q = $("#as4CfgQ").value.toLowerCase();
  if (!AS.cfg.length) { const [a, b] = await Promise.all([api("/api/configs"), api("/api/cfg/own")]); AS.cfg = [...b.items, ...a.items]; }
  $("#as4Cfg").innerHTML = AS.cfg.filter(n => n.toLowerCase().includes(q)).map(n => `<option>${esc(n)}</option>`).join("");
}
async function asDumps() {
  const d = await api("/api/dump/list"); AS.dumps = d.items.length;
  $("#as3Info").innerHTML = d.items.length ? pill("Sicherung vorhanden (" + d.items.length + ")", "ok") + " " + esc(d.items.join(", ")) : pill("noch keine Sicherung", "warn");
  $("#as4Dump").innerHTML = '<option value="">nicht ändern</option>' + d.items.map(n => `<option>${esc(n)}</option>`).join("");
  asRefresh();
}
init.assist = async function () {
  $("#as2Info").innerHTML = INFO.windows ? (INFO.admin ? pill("Administratorrechte: ja", "ok") : pill("Administratorrechte: nein", "warn") + " Für Treiberfunktionen nötig.") : "Unter Linux ist nichts weiter nötig.";
  $("#as2Elev").hidden = !(INFO.windows && !INFO.admin); $("#as2Drv").hidden = !INFO.windows;
  await asScan("#as1Info"); await asDumps(); await asLoadFw(); await asLoadCfg(); asRefresh();
};
$("#as1Scan").onclick = async () => { $("#as1Scan").disabled = true; await asScan("#as1Info"); $("#as1Scan").disabled = false; await asLoadFw(); };
$("#as2Elev").onclick = () => $("#elevBtn").onclick();
$("#as2Drv").onclick = () => go("drivers");
$("#as3Folder").onclick = () => api("/api/folder/open", { pfad: INFO.daten }).catch(e => say(e.message));
$("#as3Imp").onclick = async () => {
  const f = $("#as3File").files[0]; if (!f) { $("#as3Info").textContent = "Bitte zuerst die Dump-Datei wählen."; return; }
  try { const text = await f.text(); await api("/api/dump/import", { text, label: $("#as3Label").value || f.name.replace(/\.[^.]+$/, "") }); await asDumps(); refreshChecks(); } catch (e) { $("#as3Info").textContent = "Fehler: " + e.message; }
};
$("#as4All").onchange = asLoadFw; $("#as4Fw").onchange = asLoadFw; $("#as4CfgQ").oninput = asLoadCfg;
$("#as5Ok").onchange = asRefresh; $("#as7Ok").onchange = asRefresh;
$("#as6Go").onclick = async () => {
  const f = asFw(), log = $("#as6Log"), bar = $("#as6Bar"); log.textContent = ""; bar.style.width = "0"; $("#as6Go").disabled = true;
  try {
    let force_chip = false;
    if (f.fit === "bad") { force_chip = await ask("Diese Firmware passt nicht zu deinem Chip. Das kann das Gehäuse unbrauchbar machen. Wirklich?"); if (!force_chip) throw new Error("Abgebrochen."); }
    let serial = ""; const dn = $("#as4Dump").value;
    if (dn) serial = (await api("/api/dump/get?name=" + encodeURIComponent(dn))).serial || "";
    const { job: id } = await api("/api/flash/prepare", { firmware: f.file, cfg: $("#as4Cfg").value || "", serial, comment_ips: $("#as4Ips").checked, backup_ok: true, translate: false, familie: S.fam, force_chip, force: f.version.startsWith("1.32.87") && await ask("Diese Version ist laut Repo instabil. Trotzdem fortfahren?") });
    const j = await job(id, j => { log.textContent = j.log.join("\n"); log.scrollTop = 1e9; bar.style.width = (j.progress * 100) + "%"; });
    if (j.state === "fertig") { S.prepared = j.result; tool = j.result.tool; workDir = j.result.dir; $("#as6Launch").disabled = false; $("#as6Folder").disabled = false; }
  } catch (e) { log.textContent += "\nFehler: " + e.message; }
  asRefresh();
};
$("#as6Launch").onclick = async () => { try { await api("/api/flash/launch", { tool: S.prepared.tool }); $("#as6Log").textContent += "\nWerkzeug gestartet. Weiter mit Schritt 7."; } catch (e) { $("#as6Log").textContent += "\nFehler: " + e.message; } };
$("#as6Folder").onclick = () => api("/api/folder/open", { pfad: S.prepared.dir }).catch(e => say(e.message));
$("#as8Scan").onclick = async () => { AS.after = await asScan("#as8Info"); asRefresh(); };
$("#as8Drv").onclick = async () => { $("#as8Info").textContent = "Läuft ..."; try { const r = await api("/api/drivers/repair", { id: null }); $("#as8Info").textContent = r.text; } catch (e) { $("#as8Info").textContent = "Fehler: " + e.message; } };
