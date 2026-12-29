/* Task Board – Dashboard-Karte für Home Assistant (ohne externe Abhängigkeiten) */

/* Die Version kommt aus der Adresse, unter der die Karte geladen wurde (?v=<Version>-<Hash>). Damit erkennt sie, dass der
   Browser eine alte Version geladen hat. Der Notfallwert gilt nur, wenn die Adresse keine Version trägt; er muss zu
   FRONTEND_VERSION in const.py passen (ein Test prüft das). */
const FALLBACK_VERSION = "0.12.0";
const CARD_VERSION = new URL(import.meta.url).searchParams.get("v")?.match(/^\d+\.\d+\.\d+/)?.[0] || FALLBACK_VERSION;

/* ===================== Hinweis nach einem Update =====================
   Eine offene Seite (z. B. Wandtablet) behält sonst die alte Karte. Nach jeder (Wieder-)Verbindung wird die Version
   der Integration abgefragt; ist sie neuer, zeigt jede Karte „Neu laden“. Neu geladen wird nur auf Tippen. */
const liveCards = new Set(); // Karten auf der Seite, auch ausgeblendete Mini-Anzeigen
let updateReady = false;
let watchedConnection = null;
let versionTimer = null;

const isNewer = (a, b) => {
  const [x, y] = [a, b].map((v) => String(v || "").split(".").map((n) => parseInt(n, 10) || 0));
  for (let i = 0; i < Math.max(x.length, y.length); i++) if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) > (y[i] || 0);
  return false;
};
/* Startet Home Assistant noch, kennt es den Befehl noch nicht: dann etwas später noch einmal fragen */
const checkVersion = async (connection, tries = 60) => {
  clearTimeout(versionTimer);
  try {
    const { version } = await connection.sendMessagePromise({ type: "task_board/version" });
    if (isNewer(version, CARD_VERSION)) {
      updateReady = true;
      liveCards.forEach((card) => card.showUpdate());
    }
  } catch (e) {
    if (tries > 0) versionTimer = setTimeout(() => checkVersion(connection, tries - 1), 5000);
  }
};
const watchVersion = (connection) => {
  if (!connection || watchedConnection === connection) return;
  watchedConnection = connection;
  connection.addEventListener("ready", () => checkVersion(connection));
  checkVersion(connection);
};

/* Die Leiste steht oben in jeder Karte und bleibt verborgen, bis es eine neue Version gibt */
const updateBar = () => {
  const text = h("span");
  const button = h("button", { type: "button", onclick: () => location.reload() });
  const bar = h("div", { class: "upd", role: "status", hidden: true }, text, button);
  bar.label = (t) => {
    if (!updateReady) return;
    text.textContent = t("update_available");
    button.textContent = t("update_reload");
    bar.hidden = false;
  };
  return bar;
};
const UPDATE_STYLE = `
  .upd { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 6px 10px; padding: 8px 10px; margin-bottom: 10px;
    border-radius: 8px; font-size: 0.875rem; color: var(--primary-text-color); background: color-mix(in srgb, var(--primary-color) 18%, transparent); }
  .upd button { font: inherit; font-weight: 500; border: none; border-radius: 16px; min-height: 32px; padding: 4px 14px; cursor: pointer;
    background: var(--primary-color); color: var(--text-primary-color, #fff); }
`;

/* ===================== Abo auf die Aufgaben =====================
   Nach einem Neustart meldet die Oberfläche alte Abos oft an, bevor die Integration bereit ist, und gibt dann still auf:
   Die Karte bliebe stehen, bis man neu lädt. Darum abonniert sie selbst neu: bei jeder neuen Verbindung und bis es klappt. */
const subscribeBoard = (connection, onData) => {
  let unsub = null;
  let timer = null;
  let stopped = false;
  let attempt = 0;
  const start = async () => {
    clearTimeout(timer);
    const current = ++attempt;
    try {
      const u = await connection.subscribeMessage(onData, { type: "task_board/subscribe" }, { resubscribe: false });
      if (stopped || current !== attempt) u();
      else unsub = u;
    } catch (e) {
      if (!stopped && current === attempt) timer = setTimeout(start, 5000);
    }
  };
  const again = () => { unsub = null; start(); }; // das alte Abo gibt es auf dem Server nicht mehr
  connection.addEventListener("ready", again);
  start();
  return () => {
    stopped = true;
    clearTimeout(timer);
    connection.removeEventListener("ready", again);
    if (unsub) unsub();
  };
};

/* ===================== Texte =====================
   Die Texte liegen in translations/<sprache>.json (de.json, en.json, ...).
   Neue Sprache: Datei kopieren, übersetzen, fertig – siehe CONTRIBUTING.md. */
const TEXTS_URL = "/task_board_static/translations";
const TR = {}; // Sprache -> Texte (null = keine Datei dazu)
const TR_LOADING = {};
const loadTexts = (lang) => {
  if (!(lang in TR_LOADING)) {
    TR_LOADING[lang] = fetch(`${TEXTS_URL}/${encodeURIComponent(lang)}.json`, { cache: "no-cache" })
      .then((r) => (r.ok ? r.json() : null))
      .catch(() => null)
      .then((d) => { TR[lang] = d && typeof d === "object" ? d : null; });
  }
  return TR_LOADING[lang];
};
/* Lädt Englisch (Rückfall) und die gewünschte Sprache; "pt-br" fällt auf "pt" zurück */
const loadLanguage = async (lang) => {
  await loadTexts("en");
  if (lang !== "en") {
    await loadTexts(lang);
    if (!TR[lang] && lang.includes("-")) await loadTexts(lang.split("-")[0]);
  }
};
/* Welche geladene Sprache wird tatsächlich verwendet? */
const usableLang = (lang) => (TR[lang] ? lang : TR[lang.split("-")[0]] ? lang.split("-")[0] : "en");

const ALL_DETAILS = ["due", "repeat", "persons", "category", "notes", "list"];
const ALL_FIELDS = ["date", "time", "repeat", "rotate", "quick_dates", "persons", "priority", "list", "category", "notes"];
/* Kategorien sind eine Unterteilung innerhalb einer Liste und standardmäßig nicht im Formular (per form_fields einschaltbar) */
const DEFAULT_FIELDS = ALL_FIELDS.filter((f) => f !== "category");
const DEFAULTS = {
  language: "auto",
  design: "auto",
  list: "",
  persons: [],
  group_by: "date",
  density: "comfortable",
  person_display: "both",
  picker_display: "both",
  show_completed: true,
  show_counter: false,
  show_person_filter: false,
  show_mine_button: true,
  show_stats: false,
  stats_period: "week",
  details: ALL_DETAILS,
  form_style: "collapsed",
  form_fields: DEFAULT_FIELDS,
  quick_add: true,
};

/* Gewünschte Sprache: Einstellung der Karte/Integration, sonst die von Home Assistant (z. B. "de", "pt-br") */
const pickLang = (setting, hass) =>
  setting && setting !== "auto"
    ? String(setting).toLowerCase()
    : String(hass?.locale?.language || hass?.language || "en").toLowerCase();
const tr = (lang, key, params = {}) => {
  if (!TR.en) return ""; // Texte sind noch nicht geladen
  const l = usableLang(lang);
  let s = TR[l]?.[key] ?? TR.en[key] ?? key;
  for (const [k, v] of Object.entries(params)) s = s.replaceAll(`{${k}}`, v);
  return s;
};

// Beginnt der Listenname mit einem eigenen Symbol? Dann ersetzt es den Ordner. (Wie has_emoji in i18n.py.)
const EMOJI = /^(\p{So}|.\uFE0F?\u20E3)/u;
const listLabel = (name) => (EMOJI.test(name) ? name : `📂 ${name}`);
// Wie slugify in manager.py, damit „list: Haushalt“ auch „🏠 Haushalt“ findet
const slugify = (text) => text.toLowerCase().replace(/ä/g, "ae").replace(/ö/g, "oe").replace(/ü/g, "ue").replace(/ß/g, "ss")
  .normalize("NFKD").replace(/[^\x00-\x7f]/g, "").replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "");
// ID der Liste zu Name oder ID, sonst null. Genauer Name vor ID vor ähnlicher Schreibweise.
const findList = (lists, text) => {
  const want = String(text || "").trim().toLowerCase();
  if (!want) return null;
  const slug = slugify(want);
  const found = lists.find((l) => l.name.toLowerCase() === want) || lists.find((l) => l.id.toLowerCase() === want)
    || (slug && (lists.find((l) => l.id === slug) || lists.find((l) => slugify(l.name) === slug)));
  return found ? found.id : null;
};

const h = (tag, props = {}, ...kids) => {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (k === "class") el.className = v;
    else if (k === "text") el.textContent = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k in el) el[k] = v;
    else el.setAttribute(k, v);
  }
  for (const kid of kids.flat()) if (kid != null && kid !== false) el.append(kid);
  return el;
};

/* ===================== Datum-Helfer ===================== */
const DAY = 86400000;
const parseDay = (s) => {
  const [y, m, d] = s.slice(0, 10).split("-").map(Number);
  return new Date(y, m - 1, d);
};
const today = () => {
  const n = new Date();
  return new Date(n.getFullYear(), n.getMonth(), n.getDate());
};
const ymd = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const addDays = (n, base = today()) => {
  const t = new Date(base.getFullYear(), base.getMonth(), base.getDate());
  t.setDate(t.getDate() + n);
  return ymd(t);
};
const daysFromToday = (due) => Math.round((parseDay(due) - today()) / DAY);
const REPEAT_PRESETS = ["", "day:1", "week:1", "week:2", "month:1", "year:1", "custom"];
const REPEAT_UNIT_LIST = ["day", "week", "month", "year"];
const MINE_KEY = "task-board-only-mine";
const PRIO_ORDER = { high: 0, normal: 1, low: 2 };

/* ===================== Schnelleingabe =====================
   "Wäsche abnehmen morgen 18:00 @Anna #Haushalt !"
   @Name, #Kategorie und ! werden überall erkannt. Datum und Uhrzeit nur am Ende,
   damit Titel wie "Heute Abend kochen" nicht verändert werden. */
const WEEKDAYS = {
  de: ["sonntag", "montag", "dienstag", "mittwoch", "donnerstag", "freitag", "samstag"],
  en: ["sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"],
};
const RELATIVE = { heute: 0, morgen: 1, "übermorgen": 2, uebermorgen: 2, today: 0, tomorrow: 1 };

function matchPerson(name, persons) {
  const n = name.toLowerCase();
  if (!n) return null;
  for (const s of persons) {
    const friendly = (s.attributes?.friendly_name || "").toLowerCase();
    const objectId = s.entity_id.split(".")[1] || "";
    if (friendly === n || friendly.split(/\s+/)[0] === n || objectId === n) return s.entity_id;
  }
  if (n.length >= 2) for (const s of persons) if ((s.attributes?.friendly_name || "").toLowerCase().startsWith(n)) return s.entity_id;
  return null;
}

function parseQuick(text, persons, base = today(), words = {}) {
  const out = { title: "", date: null, time: null, persons: [], priority: null, category: null };
  const keep = [];
  for (const tok of text.trim().split(/\s+/).filter(Boolean)) {
    if (/^!+$/.test(tok)) { out.priority = "high"; continue; }
    if (/^#[^\s#]+$/.test(tok)) { out.category = tok.slice(1); continue; }
    if (/^@\S+$/.test(tok)) {
      const id = matchPerson(tok.slice(1).replace(/[.,;:]+$/, ""), persons);
      if (id) { if (!out.persons.includes(id)) out.persons.push(id); continue; }
    }
    keep.push(tok);
  }
  const weekdayNames = [...WEEKDAYS.de, ...WEEKDAYS.en, ...(Array.isArray(words.weekdays) ? words.weekdays.map((x) => String(x).toLowerCase()) : [])];
  const relative = { ...RELATIVE, ...(words.relative || {}) };
  while (keep.length > 1) {
    const low = keep[keep.length - 1].toLowerCase().replace(/[,;]+$/, "");
    let m;
    if (!out.time && (m = low.match(/^(\d{1,2}):(\d{2})$/)) && +m[1] < 24 && +m[2] < 60) {
      out.time = `${m[1].padStart(2, "0")}:${m[2]}`;
      keep.pop();
      if (keep.length > 1 && ["um", "at"].includes(keep[keep.length - 1].toLowerCase())) keep.pop();
      continue;
    }
    if (out.date) break;
    let date = null;
    if (low in relative) date = addDays(relative[low], base);
    else if (weekdayNames.includes(low)) {
      const idx = weekdayNames.indexOf(low) % 7;
      date = addDays(((idx - base.getDay() + 7) % 7) || 7, base);
    } else if ((m = low.match(/^(\d{1,2})\.(\d{1,2})\.(\d{4})?$/))) {
      const year = m[3] ? +m[3] : base.getFullYear();
      let d = new Date(year, +m[2] - 1, +m[1]);
      if (d.getMonth() === +m[2] - 1) {
        if (!m[3] && d < base) d = new Date(year + 1, +m[2] - 1, +m[1]);
        date = ymd(d);
      }
    } else if ((m = low.match(/^(\d{4})-(\d{2})-(\d{2})$/)) && parseDay(low).getMonth() === +m[2] - 1) date = low;
    if (!date) break;
    out.date = date;
    keep.pop();
  }
  out.title = keep.join(" ");
  return out;
}

/* ===================== Stil ===================== */
const STYLE = `
  [hidden] { display: none !important; }
  ha-card { padding: 16px; }
  ha-card.compact { padding: 12px; }
  .head { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin: 0 0 12px; min-height: 8px; }
  .head-text { font-size: 1.25rem; font-weight: 500; color: var(--primary-text-color); }
  .head-right { display: flex; align-items: center; gap: 10px; margin-left: auto; }
  .counter { font-size: 0.85rem; color: var(--secondary-text-color); }
  form { display: grid; gap: 8px; margin-bottom: 14px; }
  .row { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
  .extras { display: grid; gap: 8px; }
  input[type=text], input[type=date], input[type=time], input[type=number], select, textarea {
    font: inherit; color: var(--primary-text-color); background: var(--secondary-background-color);
    border: 1px solid var(--divider-color); border-radius: 8px; padding: 9px 12px; min-width: 0; box-sizing: border-box;
  }
  input[type=text] { flex: 1 1 180px; }
  select { flex: 1 1 140px; }
  .rep-row { align-items: center; }
  .rep-custom { display: inline-flex; align-items: center; gap: 6px; flex: 1 1 200px; }
  .rep-custom input.rep-n { flex: 0 0 72px; width: 72px; }
  .rep-custom select.rep-unit { flex: 1 1 90px; }
  .rep-every { color: var(--secondary-text-color); }
  textarea { width: 100%; resize: vertical; min-height: 56px; }
  input:focus-visible, select:focus-visible, textarea:focus-visible, button:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 1px; }
  button {
    font: inherit; cursor: pointer; border-radius: 8px; border: 1px solid var(--divider-color);
    background: none; color: var(--primary-text-color); padding: 8px 14px;
  }
  button.primary { background: var(--primary-color); border-color: var(--primary-color); color: var(--text-primary-color, #fff); }
  button.toggle { padding: 8px 12px; min-height: 36px; color: var(--secondary-text-color); }
  .hint { font-size: 0.85rem; color: var(--secondary-text-color); min-height: 0; }
  .chip {
    display: inline-flex; align-items: center; gap: 6px; padding: 3px 10px 3px 3px;
    border: 1px solid var(--divider-color); border-radius: 999px; font-size: 0.85rem;
    color: var(--primary-text-color); background: none;
  }
  .chip.q, .chip.mine, .chip.cat, .chip.name { padding: 4px 12px; }
  .sub { padding-left: 12px; border-left: 2px solid var(--divider-color); margin-left: 4px; }
  select.prio-select { flex: 0 1 240px; }
  button.chip { min-height: 32px; }
  .chip.avatar-only { padding: 3px; }
  button.chip[aria-pressed=true] { background: var(--primary-color); border-color: var(--primary-color); color: var(--text-primary-color, #fff); }
  .av {
    width: 22px; height: 22px; border-radius: 50%; object-fit: cover; flex: none;
    display: inline-flex; align-items: center; justify-content: center;
    background: var(--secondary-background-color); color: var(--secondary-text-color); font-size: 0.7rem;
  }
  .undo {
    display: flex; align-items: center; justify-content: space-between; gap: 12px; margin: -6px 0 12px;
    padding: 8px 12px; border-radius: 8px; background: var(--secondary-background-color); color: var(--primary-text-color);
  }
  .undo button { border: none; color: var(--primary-color); padding: 4px 8px; font-weight: 500; }
  .filters { margin: -4px 0 12px; }
  .group { margin: 14px 0 2px; font-size: 0.8rem; font-weight: 500; letter-spacing: .04em; text-transform: uppercase; color: var(--secondary-text-color); display: flex; gap: 8px; align-items: baseline; }
  .group.late { color: var(--error-color, #db4437); }
  .group .n { font-weight: 400; opacity: .7; }
  .group:first-child { margin-top: 0; }
  .task { display: flex; gap: 12px; align-items: flex-start; padding: 10px 0; border-bottom: 1px solid var(--divider-color); }
  .compact .task { padding: 6px 0; gap: 10px; }
  .task:last-child { border-bottom: none; }
  .task input[type=checkbox] { width: 20px; height: 20px; margin: 2px 0 0; accent-color: var(--primary-color); cursor: pointer; flex: none; }
  .body { flex: 1; min-width: 0; }
  .title { color: var(--primary-text-color); overflow-wrap: anywhere; }
  .prio { color: var(--error-color, #db4437); font-weight: 700; margin-right: 6px; }
  .low .title { color: var(--secondary-text-color); }
  .note { margin-top: 2px; font-size: 0.85rem; color: var(--secondary-text-color); overflow-wrap: anywhere; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
  .meta { display: flex; gap: 6px 10px; flex-wrap: wrap; align-items: center; margin-top: 4px; font-size: 0.85rem; color: var(--secondary-text-color); }
  .due.soon { color: var(--warning-color, #ff9800); font-weight: 500; }
  .due.late { color: var(--error-color, #db4437); font-weight: 500; }
  .tools { display: flex; gap: 2px; flex: none; }
  .tools button { border: none; padding: 4px 8px; min-width: 36px; min-height: 36px; color: var(--secondary-text-color); }
  .divider { display: flex; align-items: center; gap: 12px; margin: 16px 0 4px; font-size: 0.85rem; color: var(--secondary-text-color); }
  .divider::before, .divider::after { content: ""; flex: 1; border-top: 1px solid var(--divider-color); }
  .divider::before { flex: 0 0 16px; }
  .task.done { opacity: 0.65; }
  .task.done .title { text-decoration: line-through; }
  .empty { color: var(--secondary-text-color); padding: 8px 0; }
  .rot { display: flex; align-items: center; gap: 8px; font-size: 0.9rem; color: var(--primary-text-color); cursor: pointer; }
  .rot input { width: 18px; height: 18px; accent-color: var(--primary-color); margin: 0; }
  .stats { margin-top: 16px; padding-top: 12px; border-top: 1px solid var(--divider-color); }
  .stats-title { font-size: 0.8rem; font-weight: 500; letter-spacing: .04em; text-transform: uppercase; color: var(--secondary-text-color); margin-bottom: 8px; }
  .stats .chip b { margin-left: 2px; }
  .stats-total { margin-top: 6px; font-size: 0.85rem; color: var(--secondary-text-color); }
  .sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }

  /* ---------- Design "Modern": alles unter .modern, "Klassisch" bleibt unberührt ---------- */
  .modern .head-text { font-weight: 600; }
  .pill { flex: none; padding: 4px 12px; border-radius: 16px; font-size: 0.8rem; font-weight: 500; white-space: nowrap; color: var(--c); background: color-mix(in srgb, var(--c) 18%, transparent); }
  .pill.ok { --c: var(--success-color, #43a047); }
  .pill.soon { --c: var(--warning-color, #ffa600); }
  .pill.late { --c: var(--error-color, #db4437); }
  .modern .tasks { container-type: inline-size; }
  .modern .group { margin: 14px 4px 8px; }
  .modern .group:first-child { margin-top: 0; }
  .modern .tile, .modern .tile:last-child {
    --c: var(--disabled-text-color, #9e9e9e); box-sizing: border-box; margin: 0 0 10px; padding: 12px 8px 12px 12px;
    border: 0; border-left: 4px solid var(--c); border-radius: 12px; background: color-mix(in srgb, var(--primary-text-color) 5%, transparent);
  }
  .modern.compact .tile { margin-bottom: 6px; padding-top: 8px; padding-bottom: 8px; }
  .modern .tile.st-ok { --c: var(--success-color, #43a047); }
  .modern .tile.st-soon { --c: var(--warning-color, #ffa600); }
  .modern .tile.st-late { --c: var(--error-color, #db4437); }
  .tick { position: relative; flex: none; width: 24px; height: 24px; color: var(--secondary-text-color); --mdc-icon-size: 22px; display: inline-flex; align-items: center; justify-content: center; }
  .modern .task .tick input[type=checkbox] { position: absolute; inset: -6px; width: 36px; height: 36px; margin: 0; opacity: 0; }
  .tick ha-icon { pointer-events: none; border-radius: 50%; }
  .tick input:focus-visible + ha-icon { outline: 2px solid var(--primary-color); outline-offset: 2px; }
  .modern .divider { display: block; margin: 16px 4px 10px; padding-top: 14px; border-top: 1px solid var(--divider-color); font-size: 0.8rem; font-weight: 500; letter-spacing: .04em; text-transform: uppercase; }
  .modern .divider::before, .modern .divider::after { content: none; }
  .modern .filters { margin: 0 0 12px; }
  .modern .undo { margin: 4px 0 8px; }
  .modern form { margin: 0 0 14px; padding-bottom: 14px; border-bottom: 1px solid var(--divider-color); }
  .acts { display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; margin-bottom: 12px; }
  .acts button, .acts button.chip { flex: 1 1 auto; max-width: 280px; justify-content: center; min-height: 40px; padding: 10px 12px; border: 0; border-radius: 20px; background: var(--secondary-background-color); font-size: 0.85rem; }
  .acts button.chip[aria-pressed=true] { background: var(--primary-color); }
  .modern .task { break-inside: avoid; }
  .modern .group { break-after: avoid; }
  /* Breite Karte: zwei Spalten; die Aufgaben laufen erst die linke hinunter, dann die rechte */
  @container (min-width: 700px) {
    .modern .cols { columns: 2; column-gap: 14px; }
    .modern .cols .group { margin-top: 0; padding-top: 4px; }
  }
`;

class TaskBoardCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = {};
    this._tasks = [];
    this._lists = [];
    this._retention = 3;
    this._allowed = [];
    this._langSetting = "auto";
    this._defaultDays = 1;
    this._selected = new Set();
    this._filter = new Set();
    this._editing = null;
    this._expanded = false;
    this._dateTouched = false;
    this._personSig = "";
    this._appliedLang = null;
    this._designSetting = "classic"; // aus den Einstellungen der Integration
    this._formOpen = false; // nur "Modern": Formular über "Neue Aufgabe" geöffnet
    this._meId = undefined;
    try { this._onlyMine = localStorage.getItem(MINE_KEY) === "1"; } catch (e) { this._onlyMine = false; }
  }

  static getStubConfig() { return {}; }
  static getConfigElement() { return document.createElement("task-board-card-editor"); }

  setConfig(config) {
    this._config = { ...config };
    const c = { ...DEFAULTS, ...this._config };
    for (const k of ["details", "form_fields", "persons"]) if (!Array.isArray(c[k])) c[k] = DEFAULTS[k];
    this._cfg = c;
    this._build();
  }

  getCardSize() { return 3 + Math.min(this._tasks.length, 8); }
  getGridOptions() { return { columns: 12, min_columns: 6 }; }

  set hass(hass) {
    this._hass = hass;
    if (this._meId === undefined) this._updateMe();
    this._renderPersons();
    this._applyLanguage();
    this._ensureSubscribed();
    watchVersion(hass.connection);
  }

  connectedCallback() { liveCards.add(this); this.showUpdate(); this._ensureSubscribed(); }

  showUpdate() { if (this._update && TR.en) this._update.label((key) => this._t(key)); }

  disconnectedCallback() {
    liveCards.delete(this);
    if (this._unsub) { this._unsub(); this._unsub = null; }
    clearTimeout(this._undoTimer);
  }

  _ensureSubscribed() {
    if (this._unsub || !this._hass || !this.isConnected) return;
    this._unsub = subscribeBoard(this._hass.connection, (data) => this._onData(data));
  }

  _onData(data) {
    this._tasks = data.tasks;
    this._retention = data.retention_days;
    this._allowed = data.persons || [];
    this._langSetting = data.language || "auto";
    this._defaultDays = "default_due_days" in data ? data.default_due_days : 1;
    this._statData = data.stats || null;
    this._lists = Array.isArray(data.lists) ? data.lists : [];
    this._designSetting = data.card_design || "classic";
    this._applyDesign();
    this._fillLists();
    this._updateMe();
    if (!this._editing && !this._dateTouched) {
      this._date.value = this._defaultDate();
      this._syncQuick();
    }
    this._personSig = "";
    this._renderPersons();
    this._renderCategories();
    this._applyLanguage();
    this._renderList();
  }

  _call(msg) { return this._hass.callWS(msg).catch((e) => console.error("Task Board:", e)); }

  /* ---------- Sprache ---------- */
  _lang() { return pickLang(this._cfg?.language && this._cfg.language !== "auto" ? this._cfg.language : this._langSetting, this._hass); }
  _t(key, params) { return tr(this._lang(), key, params); }
  _locale() {
    const l = usableLang(this._lang());
    const tag = l === "de" ? "de-DE" : l === "en" ? "en-GB" : l;
    try { return Intl.DateTimeFormat.supportedLocalesOf([tag])[0] || "en-GB"; } catch (e) { return "en-GB"; }
  }
  /* Zusätzliche Wörter der Sprachdatei für die Schnelleingabe (optional: quick_weekdays, quick_relative) */
  _quickWords() {
    const t = TR[usableLang(this._lang())] || {};
    return { weekdays: t.quick_weekdays, relative: t.quick_relative };
  }
  /* Texte der gewählten Sprache laden; danach alles neu beschriften */
  _ensureTexts() {
    const lang = this._lang();
    if (this._loadingFor === lang) return;
    this._loadingFor = lang;
    loadLanguage(lang).then(() => {
      if (this._loadingFor !== lang) return;
      this._appliedLang = null;
      this._applyLanguage();
    });
  }

  /* ---------- Personen ---------- */
  _persons() {
    if (!this._hass) return [];
    // Vorrang: YAML/Editor der Karte > Einstellung der Integration > alle Personen
    const ids = this._cfg.persons.length
      ? this._cfg.persons
      : this._allowed.length
      ? this._allowed
      : Object.keys(this._hass.states).filter((id) => id.startsWith("person."));
    return ids.filter((id) => this._hass.states[id]).map((id) => this._hass.states[id]);
  }

  _updateMe() {
    const uid = this._hass?.user?.id;
    this._meId = uid
      ? Object.values(this._hass.states).find((s) => s.entity_id.startsWith("person.") && s.attributes.user_id === uid)?.entity_id || null
      : null;
    if (this._mineBtn) this._mineBtn.hidden = !this._meId || !this._cfg.show_mine_button;
  }

  _avatar(state) {
    const name = state.attributes.friendly_name || state.entity_id;
    const pic = state.attributes.entity_picture;
    return pic ? h("img", { class: "av", src: pic, alt: "" }) : h("span", { class: "av", text: name.slice(0, 1).toUpperCase() });
  }

  /* Person als Chip: mode = both | avatar | name */
  _personChip(state, mode, tag = "span") {
    const name = state.attributes.friendly_name || state.entity_id;
    const cls = mode === "avatar" ? "chip avatar-only" : mode === "name" ? "chip name" : "chip";
    const attrs = { class: cls };
    if (mode === "avatar") { attrs.title = name; attrs["aria-label"] = name; }
    return h(tag, attrs, mode !== "name" ? this._avatar(state) : null, mode !== "avatar" ? name : null);
  }

  /* ---------- Aufbau ---------- */
  /* Liste dieser Karte (Option "list" = ID oder Name): {id, raw}. id ist null, wenn es die Liste noch nicht gibt
     (sie wird dann beim ersten Eintrag angelegt). null = alle Listen. */
  _scope() {
    const raw = String(this._cfg.list || "").trim();
    if (!raw) return null;
    return { id: this._findList(raw), raw };
  }
  _findList(text) { return findList(this._lists, text); }
  _listsShown() { return this._lists.length > 1 && !this._scope(); } // Chips und Gruppen
  _canPickList() { return this._hasField("list") && !this._scope(); } // Eingabefeld im Formular
  _listName(id) { return this._lists.find((l) => l.id === id)?.name || id; }
  _fillLists() {
    if (!this._listSelect) return;
    this._syncListPicker();
    this._updateListHint();
    this._renderCategories();
  }
  /* Die erste Liste ist die Standardliste, sie entspricht dem leeren Feld */
  _syncListPicker() {
    const [general, ...others] = this._lists.map((l) => l.name);
    const text = this._listInput.value.trim();
    if (general && !this._listInput._new && this._findList(text) === this._lists[0].id) this._listInput.value = "";
    this._syncPicker(this._listSelect, this._listInput, others, general && listLabel(general), this._t("list_option_new"), listLabel);
  }
  /* Auswahlfeld zu einem Textfeld: Der Wert steht immer im Textfeld, sichtbar ist es nur für einen neuen Namen.
     Ohne Auswahlmöglichkeiten (emptyLabel fehlt) bleibt es beim Textfeld. */
  _syncPicker(select, input, names, emptyLabel, newLabel, label = (n) => n) {
    select.hidden = !emptyLabel;
    if (!emptyLabel) { input.hidden = false; return; }
    const sig = JSON.stringify([emptyLabel, newLabel, names]);
    if (select._sig !== sig) {
      select._sig = sig;
      select.replaceChildren(
        h("option", { value: "", text: emptyLabel }),
        ...names.map((n) => h("option", { value: `=${n}`, text: label(n) })),
        h("option", { value: "+", text: newLabel })
      );
    }
    const text = input.value.trim().toLowerCase();
    const match = names.find((n) => n.toLowerCase() === text);
    if (text && !match) input._new = true;
    select.value = input._new ? "+" : match ? `=${match}` : "";
    input.hidden = !input._new;
  }
  _onPick(select, input) {
    input._new = select.value === "+";
    input.value = select.value.startsWith("=") ? select.value.slice(1) : "";
    input.hidden = !input._new;
    if (input._new) input.focus();
  }
  /* Hinweis, wenn der getippte Name noch keine Liste ist */
  _updateListHint() {
    if (!this._listHint) return;
    const text = this._listInput.value.trim();
    const isNew = this._canPickList() && !!text && !this._findList(text);
    this._listHint.hidden = !isNew;
    this._listHint.textContent = isNew ? this._t("list_new", { name: text }) : "";
  }

  _defaultDate() { return this._defaultDays == null ? "" : addDays(this._defaultDays); }
  _hasField(f) { return this._cfg.form_fields.includes(f); }

  _build() {
    const root = this.shadowRoot;
    root.replaceChildren(h("style", { textContent: UPDATE_STYLE + STYLE }));

    this._heading = h("div", { class: "head-text" });
    this._counter = h("span", { class: "counter", hidden: true });
    this._mineBtn = h("button", { type: "button", class: "chip mine", hidden: true, onclick: () => this._toggleMine() });
    this._title = h("input", { type: "text", maxLength: 200, autocomplete: "off", oninput: () => this._updateHint() });
    this._toggle = h("button", { type: "button", class: "toggle", "aria-expanded": "false", onclick: () => this._setExpanded(!this._expanded) });
    this._submit = h("button", { class: "primary", type: "submit" });
    this._cancel = h("button", { type: "button", hidden: true, onclick: () => { this._formOpen = false; this._resetForm(); } });
    this._hint = h("div", { class: "hint", "aria-live": "polite", hidden: true });

    this._date = h("input", { type: "date", value: this._defaultDate(), onchange: () => { this._dateTouched = true; this._syncQuick(); } });
    this._time = h("input", { type: "time" });
    this._repeat = h("select");
    this._repN = h("input", { type: "number", min: 1, max: 365, step: 1, value: 2, class: "rep-n" });
    this._repUnit = h("select", { class: "rep-unit" });
    this._repFrom = h("select", { class: "rep-from" });
    this._repEvery = h("span", { class: "rep-every" });
    this._repCustom = h("span", { class: "rep-custom", hidden: true }, this._repEvery, this._repN, this._repUnit);
    this._repRow = h("div", { class: "row rep-row", hidden: true }, this._repCustom, this._repFrom);
    this._quick = h("div", { class: "row" });
    this._chips = h("div", { class: "row" });
    this._priority = h("select");
    this._category = h("input", { type: "text", maxLength: 40, autocomplete: "off" });
    this._catSelect = h("select", { class: "pick", hidden: true, onchange: () => this._onPick(this._catSelect, this._category) });
    this._notes = h("textarea", { maxLength: 500, rows: 2 });
    this._repeat.addEventListener("change", () => { this._syncRepeat(); this._syncRotate(); });
    this._rotateBox = h("input", { type: "checkbox" });
    this._rotateText = h("span");
    this._rotateRow = h("label", { class: "rot", hidden: true }, this._rotateBox, this._rotateText);
    this._rowDate = h("div", { class: "row" }, this._date, this._time, this._repeat);
    this._listInput = h("input", { type: "text", maxLength: 40, autocomplete: "off", oninput: () => { this._updateListHint(); this._renderCategories(); } });
    this._listSelect = h("select", { class: "pick", hidden: true, onchange: () => { this._onPick(this._listSelect, this._listInput); this._updateListHint(); this._renderCategories(); } });
    this._listHint = h("div", { class: "hint", hidden: true, "aria-live": "polite" });
    this._priority.classList.add("prio-select");
    this._rowMeta = h("div", { class: "row" }, this._priority);
    this._rowList = h("div", { class: "row" }, this._listSelect, this._listInput);
    this._rowCat = h("div", { class: "row sub" }, this._catSelect, this._category); // Unterebene der Liste
    this._extras = h("div", { class: "extras" }, this._rowDate, this._repRow, this._quick, this._chips, this._rotateRow, this._rowMeta, this._rowList, this._listHint, this._rowCat, this._notes);
    this._stats = h("div", { class: "stats", hidden: true });
    this._undo = h("div", { class: "undo", hidden: true, role: "status" });
    this._filters = h("div", { class: "row filters", hidden: true });
    this._listEl = h("div", { class: "tasks" });
    this._pill = h("span", { class: "pill", hidden: true });
    this._newBtn = h("button", { type: "button", class: "new", onclick: () => this._openForm() });
    this._acts = h("div", { class: "acts" });

    const form = h(
      "form",
      {
        onsubmit: (e) => { e.preventDefault(); this._save(); },
        onkeydown: (e) => { if (e.key === "Escape" && (this._editing || this._formOpen)) { e.preventDefault(); this._formOpen = false; this._resetForm(); } },
      },
      h("div", { class: "row" }, this._title, this._toggle, this._submit, this._cancel),
      this._hint,
      this._extras
    );
    this._form = form;
    this._headRight = h("div", { class: "head-right" }, this._counter, this._pill, this._mineBtn);
    this._head = h("div", { class: "head" }, this._heading, this._headRight);
    this._card = h("ha-card", { class: this._cfg.density === "compact" ? "compact" : "" }, this._head, form, this._undo, this._filters, this._listEl, this._stats);
    this._update = updateBar();
    this._card.prepend(this._update);
    root.append(this._card);

    this._personSig = "";
    this._appliedLang = null;
    this._appliedDesign = "classic";
    this._applyDesign();
    this._updateMe();
    this._applyLanguage();
    this._renderPersons();
    this._renderCategories();
    this._applyFormVisibility();
    this._renderList();
  }

  /* Design: pro Karte gewählt (design) oder aus den Einstellungen ("auto") */
  _modern() {
    const own = this._cfg?.design;
    return (own === "classic" || own === "modern" ? own : this._designSetting) === "modern";
  }

  /* "Modern" ordnet dieselben Bausteine um: oben erst die Knöpfe, darunter das Formular. Nur beim Wechsel, damit der Fokus bleibt */
  _applyDesign() {
    if (!this._card) return;
    const design = this._modern() ? "modern" : "classic";
    if (design === this._appliedDesign) return;
    this._appliedDesign = design;
    const modern = design === "modern";
    this._card.classList.toggle("modern", modern);
    if (modern) {
      this._acts.append(this._newBtn, this._mineBtn);
      this._card.append(this._head, this._acts, this._form, this._filters, this._listEl, this._stats, this._undo);
    } else {
      this._headRight.append(this._mineBtn);
      this._card.append(this._head, this._form, this._undo, this._filters, this._listEl, this._stats);
      this._acts.remove();
    }
    this._formOpen = false;
    this._applyFormVisibility();
    this._renderList();
  }

  _openForm() {
    this._formOpen = true;
    this._applyFormVisibility();
    this._title.focus();
  }

  _anyExtra() { return ALL_FIELDS.some((f) => this._hasField(f)); }

  _setExpanded(on) {
    this._expanded = on;
    this._applyFormVisibility();
    if (on) this._title.focus();
  }

  /* Formularfelder je nach Einstellung und Zustand ein-/ausblenden */
  _applyFormVisibility() {
    if (!this._extras) return;
    const style = this._cfg.form_style;
    const open = this._anyExtra() && (style === "expanded" || this._expanded || this._editing);
    this._extras.hidden = !open;
    this._toggle.hidden = !(style === "collapsed" && this._anyExtra() && !this._editing);
    this._toggle.setAttribute("aria-expanded", String(!!open));
    this._toggle.textContent = open ? "▴" : "▾";
    const toggleLabel = this._t(open ? "less" : "more");
    this._toggle.title = toggleLabel;
    this._toggle.setAttribute("aria-label", toggleLabel);
    const has = (f) => this._hasField(f);
    this._date.hidden = !has("date");
    this._time.hidden = !has("time");
    this._repeat.hidden = !has("repeat");
    this._rowDate.hidden = !(has("date") || has("time") || has("repeat"));
    this._syncRepeat();
    this._quick.hidden = !(has("quick_dates") && has("date"));
    this._chips.hidden = !has("persons") || !this._chips.childNodes.length;
    this._priority.hidden = !has("priority");
    this._rowCat.hidden = !has("category");
    this._rowList.hidden = !this._canPickList();
    this._syncListPicker();
    this._rowMeta.hidden = !has("priority");
    this._updateListHint();
    this._renderCategories();
    this._notes.hidden = !has("notes");
    this._syncRotate();
    const modern = this._modern();
    const always = style === "expanded";
    this._form.hidden = modern && !(always || this._formOpen || this._editing);
    if (modern) this._cancel.hidden = !(this._editing || (this._formOpen && !always));
    else this._cancel.hidden = !this._editing;
    this._newBtn.hidden = always || this._formOpen || !!this._editing;
    this._acts.hidden = this._newBtn.hidden && this._mineBtn.hidden;
  }

  /* „Reihum“ gibt es nur mit Wiederholung und mindestens zwei ausgewählten Personen */
  _rotateOn() {
    return this._hasField("rotate") && this._hasField("repeat") && this._hasField("persons") &&
      !!this._repeat.value && this._selected.size >= 2 && this._rotateBox.checked;
  }

  _syncRotate() {
    if (!this._rotateRow) return;
    this._rotateRow.hidden = !(this._hasField("rotate") && this._hasField("repeat") && this._hasField("persons") &&
      !!this._repeat.value && this._selected.size >= 2);
  }

  _repeatLabel(rep) {
    if (!rep) return this._t("repeat_none");
    const key = `${rep.unit}:${rep.every}`;
    const preset = { "day:1": "repeat_day", "week:1": "repeat_week", "week:2": "repeat_week2", "month:1": "repeat_month", "year:1": "repeat_year" }[key];
    const text = preset ? this._t(preset) : this._t(`repeat_every_${rep.unit}`, { n: rep.every });
    return rep.from === "done" ? `${text} · ${this._t("repeat_after_done")}` : text;
  }

  /* Aktuelle Auswahl als {unit, every, from?} oder null (keine Wiederholung) */
  _repeatValue() {
    const v = this._repeat.value;
    if (!v) return null;
    let unit, every;
    if (v === "custom") {
      unit = REPEAT_UNIT_LIST.includes(this._repUnit.value) ? this._repUnit.value : "day";
      every = Math.max(1, Math.min(365, Math.round(Number(this._repN.value)) || 1));
    } else [unit, every] = [v.split(":")[0], Number(v.split(":")[1])];
    return this._repFrom.value === "done" ? { unit, every, from: "done" } : { unit, every };
  }

  /* Eigener Rhythmus und „Zählen ab“ nur zeigen, wenn eine Wiederholung gewählt ist */
  _syncRepeat() {
    if (!this._repRow) return;
    const on = !!this._repeat.value && this._hasField("repeat");
    this._repRow.hidden = !on;
    this._repCustom.hidden = this._repeat.value !== "custom";
  }

  /* Auswahl neu aufbauen (Beschriftungen, Sprache) und auf `rep` setzen */
  _fillRepeat(rep = this._repeatValue()) {
    const key = rep ? `${rep.unit}:${rep.every}` : "";
    const value = !rep ? "" : REPEAT_PRESETS.includes(key) ? key : "custom";
    this._repeat.replaceChildren(
      ...REPEAT_PRESETS.map((v) => {
        const [unit, every] = v.split(":");
        const text = v === "custom" ? this._t("repeat_custom") : this._repeatLabel(unit ? { unit, every: Number(every) } : null);
        return h("option", { value: v, text });
      })
    );
    this._repeat.value = value;
    if (value === "custom") { this._repN.value = rep.every; }
    this._repUnit.replaceChildren(...REPEAT_UNIT_LIST.map((u) => h("option", { value: u, text: this._t(`unit_${u}`) })));
    if (rep && REPEAT_UNIT_LIST.includes(rep.unit)) this._repUnit.value = rep.unit;
    this._repFrom.replaceChildren(h("option", { value: "due", text: this._t("rep_from_due") }), h("option", { value: "done", text: this._t("rep_from_done") }));
    this._repFrom.value = rep && rep.from === "done" ? "done" : "due";
    this._repEvery.textContent = this._t("rep_every");
    this._repN.setAttribute("aria-label", this._t("rep_every_label"));
    this._repUnit.setAttribute("aria-label", this._t("rep_unit_label"));
    this._repFrom.setAttribute("aria-label", this._t("rep_from_label"));
    this._syncRepeat();
  }

  _fillPriority(value = this._priority.value || "normal") {
    this._priority.replaceChildren(
      ...["high", "normal", "low"].map((p) => h("option", { value: p, text: this._t(`prio_${p}`) }))
    );
    this._priority.value = value;
  }

  _applyLanguage() {
    if (!this._title) return;
    const lang = this._lang();
    this._ensureTexts();
    if (!TR.en) return; // noch nicht geladen: nach dem Laden erneut
    this.showUpdate();
    const stamp = `${lang}|${usableLang(lang)}`;
    if (stamp === this._appliedLang) return;
    this._appliedLang = stamp;
    this._card.lang = usableLang(lang);
    const t = (k, p) => this._t(k, p);
    this._heading.textContent = this._cfg.title === undefined ? t("title") : this._cfg.title;
    this._head.hidden = !this._heading.textContent && this._counter.hidden && this._pill.hidden && (this._modern() || this._mineBtn.hidden);
    this._title.placeholder = t("placeholder");
    this._title.setAttribute("aria-label", t("placeholder"));
    this._date.setAttribute("aria-label", t("due_date"));
    this._time.setAttribute("aria-label", t("time"));
    this._repeat.setAttribute("aria-label", t("repeat"));
    this._rotateText.textContent = t("rotate");
    this._priority.setAttribute("aria-label", t("priority"));
    this._listSelect.setAttribute("aria-label", t("list"));
    this._catSelect.setAttribute("aria-label", t("category"));
    this._listInput.setAttribute("aria-label", t("list"));
    this._listInput.placeholder = t("list_ph");
    this._category.placeholder = t("category_ph");
    this._category.setAttribute("aria-label", t("category"));
    this._notes.placeholder = t("notes_ph");
    this._notes.setAttribute("aria-label", t("notes"));
    this._quick.replaceChildren(
      ...[["today", 0], ["tomorrow", 1], ["in_week", 7]].map(([key, days]) =>
        h("button", {
          type: "button", class: "chip q", "data-days": String(days), text: t(key),
          onclick: () => { this._date.value = addDays(days); this._dateTouched = true; this._syncQuick(); },
        })
      )
    );
    this._syncQuick();
    this._fillRepeat();
    this._fillPriority();
    this._submit.textContent = this._editing ? t("save") : t("add");
    this._cancel.textContent = t("cancel");
    this._newBtn.textContent = `＋ ${t("placeholder")}`;
    this._mineBtn.textContent = t("only_mine");
    this._mineBtn.setAttribute("aria-pressed", String(this._onlyMine));
    this._applyFormVisibility();
    this._renderList();
  }

  _syncQuick() {
    for (const b of this._quick.querySelectorAll("button")) {
      b.setAttribute("aria-pressed", String(this._date.value === addDays(Number(b.dataset.days))));
    }
  }

  /* Statusanzeige oben ("Modern"): überfällig vor bald fällig (heute und morgen) */
  _renderPill(tasks) {
    const days = tasks.filter((t) => !t.done && t.due).map((t) => daysFromToday(t.due));
    const late = days.filter((n) => n < 0).length;
    const soon = days.filter((n) => n === 0 || n === 1).length;
    const [cls, text] = late ? ["late", this._t("status_overdue", { n: late })] : soon ? ["soon", this._t("status_soon", { n: soon })] : ["ok", this._t("status_ok")];
    this._pill.className = `pill ${cls}`;
    this._pill.textContent = text;
    this._pill.hidden = !this._modern() || !TR.en;
  }

  _status(task) {
    if (task.done) return "done";
    if (!task.due) return "none";
    const n = daysFromToday(task.due);
    return n < 0 ? "late" : n <= 1 ? "soon" : "ok";
  }

  _toggleMine() {
    this._onlyMine = !this._onlyMine;
    try { localStorage.setItem(MINE_KEY, this._onlyMine ? "1" : "0"); } catch (e) { /* ignorieren */ }
    this._mineBtn.setAttribute("aria-pressed", String(this._onlyMine));
    this._renderList();
  }

  /* Welche Liste ist im Formular gewählt? null = egal (Feld nicht sichtbar) */
  _formListId() {
    const scope = this._scope();
    if (scope) return scope.id || "\u0000new";
    if (!this._canPickList()) return null;
    const text = this._listInput.value.trim();
    return text ? this._findList(text) || "\u0000new" : "general"; // "\u0000new" = Liste gibt es noch nicht
  }

  /* Kategorie-Vorschläge: nur die der gewählten Liste (eine neue Liste hat noch keine) */
  _renderCategories() {
    if (!this._catSelect) return;
    const list = this._formListId();
    const tasks = list === null ? this._tasks : this._tasks.filter((t) => (t.list || "general") === list);
    const cats = [...new Set(tasks.map((t) => t.category).filter(Boolean))].sort();
    this._syncPicker(this._catSelect, this._category, cats, cats.length ? this._t("group_nocat") : "", this._t("cat_option_new"));
  }

  _renderPersons() {
    if (!this._chips) return;
    const persons = this._persons();
    const mode = this._cfg.picker_display;
    const sig = persons.map((p) => p.entity_id + (p.attributes.entity_picture || "")).join("|") + mode;
    if (sig === this._personSig) return;
    this._personSig = sig;
    this._chips.replaceChildren(
      ...persons.map((p) => {
        const chip = this._personChip(p, mode, "button");
        chip.type = "button";
        chip.setAttribute("aria-pressed", String(this._selected.has(p.entity_id)));
        chip.addEventListener("click", (e) => {
          const id = p.entity_id;
          this._selected.has(id) ? this._selected.delete(id) : this._selected.add(id);
          e.currentTarget.setAttribute("aria-pressed", String(this._selected.has(id)));
          this._updateHint();
          this._syncRotate();
        });
        return chip;
      })
    );
    this._applyFormVisibility();
    // Filterleiste
    this._filters.replaceChildren(
      ...persons.map((p) => {
        const chip = this._personChip(p, mode, "button");
        chip.type = "button";
        chip.setAttribute("aria-pressed", String(this._filter.has(p.entity_id)));
        chip.addEventListener("click", (e) => {
          const id = p.entity_id;
          this._filter.has(id) ? this._filter.delete(id) : this._filter.add(id);
          e.currentTarget.setAttribute("aria-pressed", String(this._filter.has(id)));
          this._renderList();
        });
        return chip;
      })
    );
    this._filters.hidden = !this._cfg.show_person_filter || !persons.length;
  }

  /* ---------- Formular ---------- */
  _updateHint() {
    if (this._editing || !this._cfg.quick_add || !this._title.value.trim()) { this._hint.hidden = true; return; }
    const p = parseQuick(this._title.value, this._persons(), undefined, this._quickWords());
    const parts = [];
    if (p.date) parts.push(parseDay(p.date).toLocaleDateString(this._locale(), { weekday: "short", day: "2-digit", month: "2-digit" }));
    if (p.time) parts.push(p.time);
    for (const id of p.persons) parts.push(this._hass.states[id]?.attributes.friendly_name || id);
    if (p.category) parts.push(`#${p.category}`);
    if (p.priority) parts.push("❗");
    this._hint.hidden = !parts.length;
    this._hint.textContent = parts.length ? `${this._t("hint_prefix")} ${parts.join(" · ")}` : "";
  }

  _resetForm() {
    this._editing = null;
    this._expanded = false;
    this._dateTouched = false;
    this._title.value = "";
    this._date.value = this._defaultDate();
    this._time.value = "";
    this._category.value = "";
    this._notes.value = "";
    this._fillRepeat(null);
    this._fillPriority("normal");
    this._rotateBox.checked = false;
    this._listInput.value = "";
    this._listInput._new = this._category._new = false;
    this._selected.clear();
    this._submit.textContent = this._t("add");
    this._cancel.hidden = true;
    this._hint.hidden = true;
    this._syncQuick();
    this._personSig = "";
    this._renderPersons();
    this._applyFormVisibility();
  }

  _edit(task) {
    this._editing = task.id;
    this._formOpen = false;
    this._dateTouched = true;
    this._title.value = task.title;
    this._date.value = task.due ? task.due.slice(0, 10) : "";
    this._time.value = task.due && task.due.length > 10 ? task.due.slice(11, 16) : "";
    this._fillRepeat(task.repeat || null);
    this._fillPriority(task.priority || "normal");
    this._listInput._new = this._category._new = false;
    this._category.value = task.category || "";
    this._listInput.value = task.list ? this._listName(task.list) : "";
    this._notes.value = task.notes || "";
    this._rotateBox.checked = !!(task.rotation && task.rotation.length);
    this._selected = new Set(task.rotation && task.rotation.length ? task.rotation : task.assignees);
    this._submit.textContent = this._t("save");
    this._cancel.hidden = false;
    this._hint.hidden = true;
    this._syncQuick();
    this._personSig = "";
    this._renderPersons();
    this._applyFormVisibility();
    this._title.focus();
  }

  async _save() {
    const raw = this._title.value.trim();
    if (!raw) return this._title.focus();
    const has = (f) => this._hasField(f);
    const dueOf = (date, time) => (date ? (time ? `${date}T${time}` : date) : null);

    if (this._editing) {
      // Nur Felder senden, die im Formular sichtbar sind – alles andere bleibt unverändert
      const payload = { type: "task_board/update", task_id: this._editing, title: raw };
      if (has("date") || has("time")) payload.due = dueOf(this._date.value, has("time") ? this._time.value : "");
      const before = this._tasks.find((t) => t.id === this._editing);
      const hadRotation = !!(before && before.rotation && before.rotation.length);
      if (has("repeat")) {
        payload.repeat = this._repeatValue();
      }
      if (has("persons") && (has("rotate") || !hadRotation)) {
        // Reihum: nur die Reihenfolge senden – wer gerade dran ist, bleibt erhalten
        if (this._rotateOn()) payload.rotation = [...this._selected];
        else {
          payload.assignees = [...this._selected];
          if (has("rotate")) payload.rotation = [];
        }
      }
      if (has("priority")) payload.priority = this._priority.value;
      if (has("category")) payload.category = this._category.value.trim();
      if (this._canPickList()) payload.list = this._listInput.value.trim();
      if (has("notes")) payload.notes = this._notes.value.trim();
      await this._call(payload);
      this._formOpen = false;
    } else {
      const p = this._cfg.quick_add ? parseQuick(raw, this._persons(), undefined, this._quickWords()) : { title: raw, persons: [] };
      const date = p.date || this._date.value;
      const time = p.time || (has("time") ? this._time.value : "");
      await this._call({
        type: "task_board/add",
        title: p.title || raw,
        due: dueOf(date, date ? time : ""),
        assignees: [...new Set([...this._selected, ...p.persons])],
        list: this._scope() ? this._scope().raw : this._canPickList() ? this._listInput.value.trim() : "",
        rotation: this._rotateOn() ? [...new Set([...this._selected, ...p.persons])] : [],
        repeat: has("repeat") ? this._repeatValue() : null,
        priority: p.priority || (has("priority") ? this._priority.value : "normal"),
        category: p.category ?? (has("category") ? this._category.value.trim() : ""),
        notes: has("notes") ? this._notes.value.trim() : "",
      });
    }
    this._resetForm();
  }

  async _delete(task) {
    await this._call({ type: "task_board/delete", task_id: task.id });
    clearTimeout(this._undoTimer);
    this._lastDeleted = task;
    this._undo.replaceChildren(
      h("span", { text: this._t("deleted", { title: task.title }) }),
      h("button", {
        type: "button", text: this._t("undo"),
        onclick: async () => {
          const t = this._lastDeleted;
          this._hideUndo();
          if (t) await this._call({ type: "task_board/restore", task: t });
        },
      })
    );
    this._undo.hidden = false;
    this._undoTimer = setTimeout(() => this._hideUndo(), 8000);
  }

  _hideUndo() {
    clearTimeout(this._undoTimer);
    this._lastDeleted = null;
    this._undo.hidden = true;
  }

  /* ---------- Liste ---------- */
  _dueLabel(task) {
    if (!task.due) return null;
    const day = parseDay(task.due);
    const diff = daysFromToday(task.due);
    const date = day.toLocaleDateString(this._locale(), { weekday: "short", day: "2-digit", month: "2-digit" });
    let text, cls = "";
    if (diff < 0) { text = this._t(diff === -1 ? "overdue_1" : "overdue_n", { n: -diff, date }); cls = "late"; }
    else if (diff === 0) { text = this._t("due_today"); cls = "soon"; }
    else if (diff === 1) { text = this._t("due_tomorrow", { date }); cls = "soon"; }
    else text = this._t("due_in", { n: diff, date });
    if (task.due.length > 10) text += ` · ${task.due.slice(11, 16)}`;
    return { text, cls };
  }

  _removalLabel(task) {
    const days = Math.ceil((new Date(task.done_at).getTime() + this._retention * DAY - Date.now()) / DAY);
    return days <= 1 ? this._t("removed_today") : this._t("removed_in", { n: days });
  }

  _row(task) {
    const d = this._cfg.details;
    const prio = task.priority || "normal";
    const due = !task.done && d.includes("due") && this._dueLabel(task);
    const meta = [];
    if (task.done) meta.push(h("span", { text: this._removalLabel(task) }));
    else if (due) meta.push(h("span", { class: `due ${due.cls}`, text: due.text }));
    if (d.includes("repeat") && task.repeat && !task.done) meta.push(h("span", { text: `↻ ${this._repeatLabel(task.repeat)}` }));
    if (d.includes("category") && task.category) meta.push(h("span", { class: "chip cat", text: `#${task.category}` }));
    if (d.includes("list") && this._listsShown() && (task.list || "general") !== "general") meta.push(h("span", { class: "chip cat", text: listLabel(this._listName(task.list || "general")) }));
    if (d.includes("persons"))
      for (const s of task.assignees.map((id) => this._hass?.states[id]).filter(Boolean))
        meta.push(this._personChip(s, this._cfg.person_display));
    if (d.includes("persons") && task.rotation && task.rotation.length && !task.done) {
      const names = task.rotation.map((id) => this._hass?.states[id]?.attributes.friendly_name || id);
      meta.push(h("span", { class: "rot-tag", text: "🔄", title: this._t("rotation_tip", { names: names.join(" → ") }), "aria-label": this._t("rotation_tip", { names: names.join(" → ") }), role: "img" }));
    }

    const modern = this._modern();
    const box = h("input", {
      type: "checkbox", checked: task.done,
      "aria-label": this._t(task.done ? "mark_open" : "mark_done", { title: task.title }),
      onchange: (e) => this._call({ type: "task_board/set_done", task_id: task.id, done: e.target.checked }),
    });

    return h(
      "div",
      { class: `task${task.done ? " done" : ""}${prio === "low" ? " low" : ""}${modern ? ` tile st-${this._status(task)}` : ""}`, role: "listitem" },
      // "Modern": das graue Symbol ist zugleich das Häkchen
      modern ? h("label", { class: "tick" }, box, h("ha-icon", { icon: task.done ? "mdi:check-circle" : "mdi:checkbox-blank-circle-outline" })) : box,
      h(
        "div", { class: "body" },
        h(
          "div", { class: "title" },
          prio === "high" && !task.done ? h("span", { class: "prio", text: "!", title: this._t("prio_high"), "aria-label": this._t("prio_high") }) : null,
          task.title
        ),
        d.includes("notes") && task.notes ? h("div", { class: "note", text: task.notes }) : null,
        meta.length ? h("div", { class: "meta" }, meta) : null
      ),
      h(
        "div", { class: "tools" },
        task.done ? null : h("button", { type: "button", title: this._t("edit"), "aria-label": this._t("edit_task", { title: task.title }), text: "✎", onclick: () => this._edit(task) }),
        h("button", { type: "button", title: this._t("delete"), "aria-label": this._t("delete_task", { title: task.title }), text: "✕", onclick: () => this._delete(task) })
      )
    );
  }

  _byDue(a, b) {
    return (
      (a.due || "9999").localeCompare(b.due || "9999") ||
      (PRIO_ORDER[a.priority || "normal"] - PRIO_ORDER[b.priority || "normal"]) ||
      (a.created || "").localeCompare(b.created || "")
    );
  }

  /* Gruppen für die offenen Aufgaben: [{key, label, late, tasks}] */
  _groups(open) {
    const sorted = [...open].sort((a, b) => this._byDue(a, b));
    const mode = this._cfg.group_by;
    if (mode === "none") return [{ key: "all", label: "", tasks: sorted }];
    const groups = new Map();
    const put = (key, label, task, late = false) => {
      if (!groups.has(key)) groups.set(key, { key, label, late, tasks: [] });
      groups.get(key).tasks.push(task);
    };
    if (mode === "date") {
      const order = ["overdue", "today", "tomorrow", "week", "later", "nodate"];
      for (const t of sorted) {
        if (!t.due) { put("nodate", this._t("group_nodate"), t); continue; }
        const n = daysFromToday(t.due);
        const key = n < 0 ? "overdue" : n === 0 ? "today" : n === 1 ? "tomorrow" : n <= 7 ? "week" : "later";
        put(key, this._t(`group_${key}`), t, key === "overdue");
      }
      return order.filter((k) => groups.has(k)).map((k) => groups.get(k));
    }
    if (mode === "person") {
      const people = this._persons();
      for (const t of sorted) {
        const ids = t.assignees.filter((id) => this._hass.states[id]);
        if (!ids.length) put("~", this._t("group_unassigned"), t);
        for (const id of ids) put(id, this._hass.states[id].attributes.friendly_name || id, t);
      }
      const order = [...people.map((p) => p.entity_id), ...[...groups.keys()].filter((k) => k !== "~" && !people.some((p) => p.entity_id === k)), "~"];
      return order.filter((k) => groups.has(k)).map((k) => groups.get(k));
    }
    if (mode === "list") {
      for (const t of sorted) put(t.list || "general", listLabel(this._listName(t.list || "general")), t);
      const order = [...this._lists.map((l) => l.id), ...[...groups.keys()].filter((k) => !this._lists.some((l) => l.id === k))];
      return order.filter((k) => groups.has(k)).map((k) => groups.get(k));
    }
    // category
    for (const t of sorted) put(t.category || "~", t.category || this._t("group_nocat"), t);
    return [...groups.values()].sort((a, b) => (a.key === "~") - (b.key === "~") || a.label.localeCompare(b.label));
  }

  _renderList() {
    if (!this._listEl || !this._hass) return;
    const scope = this._scope();
    let base = this._tasks;
    if (scope) base = base.filter((t) => !!scope.id && (t.list || "general") === scope.id);
    let visible = base;
    if (this._onlyMine && this._meId) visible = visible.filter((t) => t.assignees.includes(this._meId));
    if (this._filter.size) visible = visible.filter((t) => t.assignees.some((a) => this._filter.has(a)));
    const open = visible.filter((t) => !t.done);
    const done = visible.filter((t) => t.done).sort((a, b) => (b.done_at || "").localeCompare(a.done_at || ""));

    // Zähler
    const allOpen = base.filter((t) => !t.done).length;
    this._counter.hidden = !this._cfg.show_counter;
    this._counter.textContent = this._t("counter", { n: allOpen });
    this._renderPill(base);
    this._head.hidden = !this._heading.textContent && this._counter.hidden && this._pill.hidden && (this._modern() || this._mineBtn.hidden);
    this._acts.hidden = this._newBtn.hidden && this._mineBtn.hidden;

    const children = [];
    if (!open.length) {
      children.push(h("div", { class: "empty", text: this._t(base.length && !done.length ? "empty_filtered" : "empty") }));
    } else {
      for (const g of this._groups(open)) {
        if (g.label) children.push(h("div", { class: `group${g.late ? " late" : ""}`, role: "heading", "aria-level": "3" }, g.label, h("span", { class: "n", text: String(g.tasks.length), "aria-label": this._t("count_aria", { n: g.tasks.length }) })));
        children.push(h("div", { role: "list", "aria-label": g.label || this._t("title") }, g.tasks.map((t) => this._row(t))));
      }
    }
    if (this._cfg.show_completed && done.length) {
      children.push(h("div", { class: "divider", text: this._t("done"), role: "heading", "aria-level": "3" }), h("div", { role: "list", "aria-label": this._t("done") }, done.map((t) => this._row(t))));
    }
    if (this._modern()) {
      // Offene und erledigte Aufgaben getrennt in Spalten, die Trennlinie dazwischen geht über die ganze Breite
      const cut = children.findIndex((c) => c.classList.contains("divider"));
      const cols = (nodes) => h("div", { class: "cols" }, nodes);
      this._listEl.replaceChildren(...(cut < 0 ? [cols(children)] : [cols(children.slice(0, cut)), children[cut], cols(children.slice(cut + 1))]));
    } else this._listEl.replaceChildren(...children);
    this._renderStats();
  }

  /* Auswertung: wer hat im gewählten Zeitraum wie viel erledigt */
  _renderStats() {
    if (!this._stats) return;
    const period = ["week", "month", "year"].includes(this._cfg.stats_period) ? this._cfg.stats_period : "week";
    const data = this._statData;
    if (!this._cfg.show_stats || !data) { this._stats.hidden = true; return; }
    const rows = this._persons()
      .map((p) => ({ p, n: data.persons?.[p.entity_id]?.[period] ?? 0 }))
      .sort((a, b) => b.n - a.n);
    this._stats.setAttribute("role", "group");
    this._stats.setAttribute("aria-label", this._t(`stats_${period}`));
    this._stats.replaceChildren(
      h("div", { class: "stats-title", text: this._t(`stats_${period}`), "aria-hidden": "true" }),
      h("div", { class: "row" },
        rows.map(({ p, n }) => {
          const chip = this._personChip(p, this._cfg.person_display);
          chip.append(h("b", { text: String(n) }));
          return chip;
        })),
      h("div", { class: "stats-total", text: this._t("stats_total", { n: data.all?.[period] ?? 0 }) })
    );
    this._stats.hidden = false;
  }
}

/* ===================== Visueller Karten-Editor =====================
   Drei Formulare (Allgemein, Darstellung, Eingabeformular), alle in einer Karte. */
class TaskBoardCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = { ...config };
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  _lang() { return pickLang("auto", this._hass); }

  _sections(lang) {
    const listOptions = [{ value: "", label: tr(lang, "opt_list_all") }, ...(this._lists || []).map((l) => ({ value: l.id, label: listLabel(l.name) }))];
    const select = (options, extra = {}) => ({ select: { mode: "dropdown", options, ...extra } });
    const multi = (options) => ({ select: { multiple: true, mode: "list", options } });
    const o = (values, prefix) => values.map((v) => ({ value: v, label: tr(lang, `${prefix}_${v}`) }));
    return [
      {
        key: "ed_sec_general", open: true,
        schema: [
          { name: "title", selector: { text: {} } },
          { name: "language", selector: select([{ value: "auto", label: tr(lang, "opt_auto") }, { value: "de", label: "Deutsch" }, { value: "en", label: "English" }], { custom_value: true }) },
          { name: "list", selector: select(listOptions, { custom_value: true }) },
          { name: "persons", selector: { entity: { domain: "person", multiple: true } } },
        ],
      },
      {
        key: "ed_sec_display", open: true,
        schema: [
          { name: "design", selector: select(o(["auto", "classic", "modern"], "opt_design")) },
          { name: "group_by", selector: select(o(["date", "person", "category", "list", "none"], "opt_group")) },
          { name: "person_display", selector: select(o(["both", "avatar", "name"], "opt_pd")) },
          { name: "density", selector: select(o(["comfortable", "compact"], "opt_density")) },
          { name: "details", selector: multi(o(ALL_DETAILS, "opt_detail")) },
          { name: "show_completed", selector: { boolean: {} } },
          { name: "show_counter", selector: { boolean: {} } },
          { name: "show_person_filter", selector: { boolean: {} } },
          { name: "show_mine_button", selector: { boolean: {} } },
          { name: "show_stats", selector: { boolean: {} } },
          { name: "stats_period", selector: select(o(["week", "month", "year"], "opt_period")) },
        ],
      },
      {
        key: "ed_sec_form", open: false,
        schema: [
          { name: "form_style", selector: select(o(["collapsed", "expanded"], "opt_form")) },
          { name: "form_fields", selector: multi(o(ALL_FIELDS, "opt_field")) },
          { name: "picker_display", selector: select(o(["both", "avatar", "name"], "opt_pd")) },
          { name: "quick_add", selector: { boolean: {} } },
        ],
      },
    ];
  }

  _render() {
    if (!this._config || !this._hass) return;
    const lang = this._lang();
    if (this._loadedFor !== lang) {
      this._loadedFor = lang;
      loadLanguage(lang).then(() => this._render());
    }
    if (!this._listsRequested) {
      this._listsRequested = true;
      Promise.resolve(this._hass.callWS?.({ type: "task_board/lists" }))
        .then((r) => { this._lists = r?.lists || []; this._render(); })
        .catch(() => {});
    }
    if (!TR.en) return;
    const data = { ...DEFAULTS, ...this._config };
    if (!this._wrap) {
      this._wrap = h("div");
      this.append(this._wrap);
      this._forms = [];
      this._sectionDefs = this._sections(lang);
      for (const sec of this._sectionDefs) {
        const form = document.createElement("ha-form");
        form.addEventListener("value-changed", (ev) => this._changed(ev));
        const summary = h("summary", { style: "cursor:pointer;font-weight:500;padding:8px 0;color:var(--primary-text-color)" });
        const details = h("details", { open: sec.open, style: "margin-bottom:8px" }, summary, form);
        this._wrap.append(details);
        this._forms.push({ sec, form, summary });
      }
    }
    // Beschriftungen bei jedem Render aktualisieren (Sprache kann wechseln)
    const sections = this._sections(lang);
    sections.forEach((sec, i) => {
      const { form, summary } = this._forms[i];
      summary.textContent = tr(lang, sec.key);
      form.hass = this._hass;
      form.data = data;
      form.schema = sec.schema;
      form.computeLabel = (schema) => tr(lang, `ed_${schema.name}`);
    });
  }

  _changed(ev) {
    ev.stopPropagation();
    const value = { ...this._config, ...ev.detail.value };
    // Standardwerte und leere Felder nicht in die YAML schreiben
    for (const k of Object.keys(value)) {
      if (k === "type") continue;
      if (k in DEFAULTS && JSON.stringify(value[k]) === JSON.stringify(DEFAULTS[k])) delete value[k];
      else if (value[k] === "" || value[k] === undefined) delete value[k];
    }
    this._config = value;
    this._render(); // Formulare sofort mit dem neuen Stand versorgen
    this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: value }, bubbles: true, composed: true }));
  }
}

/* ===================== Mini-Anzeige (Badge) =====================
   Winzige, rein anzeigende Karte: "3 offen · 1 überfällig". Optional mit Tippen-Aktion (z. B. die große Karte öffnen). */
const BADGE_DEFAULTS = { title: undefined, list: "", person: "", show: "both", icon: "mdi:clipboard-check-outline", items: 3, show_persons: true, days: 0, show_undated: true, hide_when_empty: false, language: "auto", design: "auto" };

const BADGE_STYLE = `
  :host([hidden]) { display: none !important; }
  [hidden] { display: none !important; }
  ha-card { display: flex; align-items: center; padding: 0 14px; min-height: 52px; box-sizing: border-box; }
  ha-card > div { flex: 1 1 auto; min-width: 0; }
  .badge { display: flex; align-items: center; gap: 12px; width: 100%; min-height: 44px; font: inherit; color: var(--primary-text-color);
    background: none; border: none; padding: 0; margin: 0; text-align: left; }
  button.badge { cursor: pointer; border-radius: 8px; }
  button.badge:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
  .ico { width: 34px; height: 34px; flex: none; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center;
    background: var(--secondary-background-color); color: var(--primary-color); --mdc-icon-size: 20px; }
  .ico.late { background: var(--error-color, #db4437); color: #fff; }
  .txt { display: flex; flex-direction: column; flex: 1 1 auto; min-width: 0; line-height: 1.25; }
  .label { font-size: 0.75rem; color: var(--secondary-text-color); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .main { display: flex; flex-wrap: wrap; gap: 0 10px; font-weight: 500; }
  .late { color: var(--error-color, #db4437); }
  .next { display: flex; flex-direction: column; gap: 2px; margin-top: 4px; font-weight: 400; font-size: 0.875rem; }
  .row { display: flex; align-items: center; gap: 8px; min-width: 0; }
  .row .t { flex: 1 1 auto; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .row .t.hi::before { content: "! "; color: var(--error-color, #db4437); font-weight: 700; }
  .row .d { flex: none; color: var(--secondary-text-color); white-space: nowrap; font-size: 0.8125rem; }
  .row .d.late { color: var(--error-color, #db4437); }
  .row .d.soon { color: var(--warning-color, #ffa600); }
  .row img, .row .ini { width: 20px; height: 20px; border-radius: 50%; flex: none; object-fit: cover; background: var(--secondary-background-color); font-size: 0.625rem; display: inline-flex; align-items: center; justify-content: center; }
  .row .who { display: inline-flex; flex: none; gap: 3px; width: var(--who-w, auto); }
  .row .d { text-align: right; }
  @supports (grid-template-columns: subgrid) {
    .next { display: grid; grid-template-columns: minmax(0, 1fr) auto auto; column-gap: 8px; row-gap: 3px; }
    .next.nowho { grid-template-columns: minmax(0, 1fr) auto; }
    .row { display: grid; grid-template-columns: subgrid; grid-column: 1 / -1; }
    .row .who { width: auto; }
  }
  ha-card { padding-top: 6px; padding-bottom: 6px; }
  .badge { align-items: flex-start; }
  ha-card { flex-wrap: wrap; }
  .upd { flex: 1 1 100%; margin: 4px 0; }
  .ico { margin-top: 5px; }

  /* Design "Modern": Zahlen als Statusfelder, jede Aufgabe als Kachel mit grauem Symbol und farbigem Rand */
  .modern { padding-top: 10px; padding-bottom: 10px; }
  .modern .ico:not(.late) { color: var(--secondary-text-color); }
  .modern .main { gap: 6px; margin-top: 2px; }
  .modern .main > span { --c: var(--success-color, #43a047); padding: 2px 10px; border-radius: 12px; font-size: 0.8rem; color: var(--c); background: color-mix(in srgb, var(--c) 18%, transparent); }
  .modern .main > span.late { --c: var(--error-color, #db4437); }
  .modern .next { row-gap: 6px; margin-top: 8px; }
  .modern .row { --c: var(--disabled-text-color, #9e9e9e); padding: 6px 10px 6px 8px; border-left: 4px solid var(--c); border-radius: 8px; background: color-mix(in srgb, var(--primary-text-color) 5%, transparent); }
  .modern .row.st-ok { --c: var(--success-color, #43a047); }
  .modern .row.st-soon { --c: var(--warning-color, #ffa600); }
  .modern .row.st-late { --c: var(--error-color, #db4437); }
  .modern .row .t::before, .modern .row .t.hi::before { content: ""; display: inline-block; width: 8px; height: 8px; margin-right: 8px; border: 2px solid var(--secondary-text-color); border-radius: 50%; }
  .modern .row .t.hi::after { content: " !"; color: var(--error-color, #db4437); font-weight: 700; }
`;

class TaskBoardBadge extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._cfg = { ...BADGE_DEFAULTS };
    this._tasks = [];
    this._lists = [];
    this._langSetting = "auto";
    this._designSetting = "classic";
    this._loaded = false; // erst nach den ersten Daten darf "nichts zu tun" gelten
    /* Ausgeblendet im DOM bleiben: sonst nimmt HA die Karte heraus, die Daten-Verbindung endet
       und sie käme bei neuen Aufgaben nie wieder (neuere HA-Versionen kennen diese Eigenschaft) */
    this.connectedWhileHidden = true;
  }

  static getStubConfig() { return {}; }
  static getConfigElement() { return document.createElement("task-board-badge-editor"); }

  setConfig(config) {
    this._cfg = { ...BADGE_DEFAULTS, ...config };
    this._build();
  }

  getCardSize() { return 1 + Math.ceil(this._itemCount() / 2); }
  getGridOptions() { return { columns: 6, rows: "auto", min_columns: 3, min_rows: 1 }; }

  set hass(hass) {
    this._hass = hass;
    this._ensureSubscribed();
    watchVersion(hass.connection);
    this._ensureTexts();
    this._render();
  }

  /* Im Bearbeiten-Modus setzt HA preview = true: dann bleibt eine leere Anzeige sichtbar */
  set preview(v) { this._preview = !!v; this._render(); }
  get preview() { return !!this._preview; }

  connectedCallback() { liveCards.add(this); this._ensureSubscribed(); }

  showUpdate() { this._render(); }

  /* Selbst ausgeblendet: Verbindung halten (ältere HA-Versionen nehmen ausgeblendete Karten aus dem DOM),
     damit die Karte zurückkommt, sobald es wieder etwas zu tun gibt */
  disconnectedCallback() { if (!this.hidden) liveCards.delete(this); if (this._unsub && !this.hidden) { this._unsub(); this._unsub = null; } }

  _ensureSubscribed() {
    if (this._unsub || !this._hass || !(this.isConnected || this.hidden)) return;
    this._unsub = subscribeBoard(this._hass.connection, (data) => {
      this._tasks = data.tasks || [];
      this._lists = Array.isArray(data.lists) ? data.lists : [];
      this._langSetting = data.language || "auto";
      this._designSetting = data.card_design || "classic";
      this._loaded = true;
      this._render();
      // Wieder sichtbar und nicht mehr im DOM: Verbindung jetzt beenden
      if (!this.hidden && !this.isConnected && this._unsub) { this._unsub(); this._unsub = null; }
    });
  }

  _lang() { return pickLang(this._cfg.language && this._cfg.language !== "auto" ? this._cfg.language : this._langSetting, this._hass); }
  _t(key, params) { return tr(this._lang(), key, params); }
  _ensureTexts() {
    const lang = this._lang();
    if (this._loadingFor === lang) return;
    this._loadingFor = lang;
    loadLanguage(lang).then(() => { if (this._loadingFor === lang) this._render(); });
  }

  _meId() {
    const uid = this._hass?.user?.id;
    if (!uid) return null;
    return Object.values(this._hass.states).find((s) => s.entity_id.startsWith("person.") && s.attributes.user_id === uid)?.entity_id || null;
  }

  /* Offene und überfällige Aufgaben für diese Anzeige (Liste und Person aus der Konfiguration) */
  _counts() {
    let tasks = this._tasks.filter((t) => !t.done);
    if (String(this._cfg.list || "").trim()) {
      const id = findList(this._lists, this._cfg.list);
      tasks = id ? tasks.filter((t) => (t.list || "general") === id) : [];
    }
    const person = this._cfg.person === "me" ? this._meId() : this._cfg.person;
    if (this._cfg.person && person) tasks = tasks.filter((t) => t.assignees.includes(person));
    const late = (t) => !!t.due && daysFromToday(t.due) < 0;
    const days = this._dayLimit();
    // Zeitfenster: Überfälliges und alles bis heute + `days` Tage; Aufgaben ohne Datum nach Einstellung
    if (days) tasks = tasks.filter((t) => (t.due ? daysFromToday(t.due) <= days : this._cfg.show_undated !== false));
    const next = [...tasks].filter((t) => this._cfg.show !== "overdue" || late(t))
      .sort((a, b) => (a.due || "9999").localeCompare(b.due || "9999") || (PRIO_ORDER[a.priority || "normal"] - PRIO_ORDER[b.priority || "normal"]) || (a.created || "").localeCompare(b.created || ""));
    return { open: tasks.length, overdue: tasks.filter(late).length, next: next.slice(0, this._itemCount()) };
  }

  /* 0 = kein Zeitfenster */
  _dayLimit() {
    const n = Math.round(Number(this._cfg.days));
    return Number.isFinite(n) && n > 0 ? Math.min(n, 3650) : 0;
  }

  _itemCount() {
    const n = Math.round(Number(this._cfg.items));
    return Number.isFinite(n) ? Math.min(10, Math.max(0, n)) : BADGE_DEFAULTS.items;
  }

  _locale() {
    const l = usableLang(this._lang());
    const tag = l === "de" ? "de-DE" : l === "en" ? "en-GB" : l;
    try { return Intl.DateTimeFormat.supportedLocalesOf([tag])[0] || "en-GB"; } catch (e) { return "en-GB"; }
  }

  /* Kurze Fälligkeit für die Zeilen: "Heute 18:00", "Morgen", "Sa 19.12.", überfällig = rot */
  _due(task) {
    if (!task.due) return null;
    const diff = daysFromToday(task.due);
    const time = task.due.length > 10 ? ` ${task.due.slice(11, 16)}` : "";
    const date = parseDay(task.due).toLocaleDateString(this._locale(), { weekday: "short", day: "2-digit", month: "2-digit" });
    if (diff < 0) return { text: date, cls: "late", full: this._t(diff === -1 ? "overdue_1" : "overdue_n", { n: -diff, date }) };
    if (diff === 0) return { text: this._t("today") + time, cls: "soon", full: this._t("due_today") + time };
    if (diff === 1) return { text: this._t("badge_tomorrow") + time, cls: "soon", full: this._t("due_tomorrow", { date }) + time };
    return { text: date + time, cls: "", full: this._t("due_in", { n: diff, date }) + time };
  }

  _people(task) {
    if (this._cfg.show_persons === false) return [];
    return (task.assignees || []).map((id) => this._hass?.states[id]).filter(Boolean).slice(0, 3);
  }

  /* Immer ein Feld (auch leer), damit Bilder und Datum in allen Zeilen untereinander stehen */
  _who(task) {
    const states = this._people(task);
    return h("span", { class: "who" }, states.map((st) => {
      const name = st.attributes.friendly_name || st.entity_id;
      return st.attributes.entity_picture
        ? h("img", { src: st.attributes.entity_picture, alt: name, title: name })
        : h("span", { class: "ini", title: name, role: "img", "aria-label": name, text: name.slice(0, 1).toUpperCase() });
    }));
  }

  _build() {
    const root = this.shadowRoot;
    this._body = h("div");
    this._update = updateBar();
    this._card = h("ha-card", {}, this._update, this._body);
    root.replaceChildren(h("style", { textContent: UPDATE_STYLE + BADGE_STYLE }), this._card);
    this._render();
  }

  /* Ausblenden: HA (hui-card) achtet auf `hidden` und das Ereignis card-visibility-changed,
     damit im Abschnitts-Layout keine leere Lücke bleibt */
  _setHidden(hide) {
    if (this.hidden === hide) return;
    this.hidden = hide;
    this.dispatchEvent(new CustomEvent("card-visibility-changed", { bubbles: true, composed: true, detail: { value: !hide } }));
  }

  _tapAction() {
    const a = this._cfg.tap_action;
    return a && typeof a === "object" && a.action && a.action !== "none" ? a : null;
  }

  _fireTap() {
    this.dispatchEvent(new CustomEvent("hass-action", {
      bubbles: true, composed: true,
      detail: { config: { tap_action: this._tapAction(), entity: this._cfg.entity }, action: "tap" },
    }));
  }

  _render() {
    if (!this._body || !this._hass || !TR.en) return;
    const { open, overdue, next } = this._counts();
    this._update.label((key) => this._t(key));
    const show = this._cfg.show;
    // Nichts zu tun: auf Wunsch ganz ausblenden (im Karten-Editor bleibt die Vorschau sichtbar)
    this._setHidden(!updateReady && this._cfg.hide_when_empty === true && this._loaded && !this.preview && !(show === "overdue" ? overdue : open));
    const parts = [];
    if (show === "overdue") {
      parts.push(overdue ? h("span", { class: "late", text: this._t("badge_overdue", { n: overdue }) }) : h("span", { text: this._t("badge_no_overdue") }));
    } else if (!open) {
      const d = this._dayLimit();
      parts.push(h("span", { text: d ? this._t("badge_none_range", { n: d }) : this._t("badge_all_done") }));
    } else {
      parts.push(h("span", { text: this._t("badge_open", { n: open }) }));
      if (show !== "open" && overdue) parts.push(h("span", { class: "late", text: this._t("badge_overdue", { n: overdue }) }));
    }
    const late = show === "overdue" ? overdue > 0 : overdue > 0 && show !== "open";
    const label = this._cfg.title !== undefined ? this._cfg.title : this._cfg.person === "me" ? this._t("badge_mine") : this._t("title");
    const summary = [label, ...parts.map((p) => p.textContent)].filter(Boolean).join(": ").replace(/: /, ": ");
    const tap = this._tapAction();
    const widest = Math.max(0, ...next.map((t) => this._people(t).length));
    const rows = next.map((t) => {
      const due = this._due(t);
      const state = !due ? "none" : due.cls === "late" ? "late" : due.cls === "soon" ? "soon" : "ok";
      return h("span", { class: `row st-${state}`, role: "listitem" },
        h("span", { class: `t${t.priority === "high" ? " hi" : ""}`, text: t.title }),
        widest ? this._who(t) : null,
        h("span", { class: `d ${due ? due.cls : ""}`, text: due ? due.text : "" }));
    });
    const spoken = next.map((t) => { const d = this._due(t); return d ? `${t.title} (${d.full})` : t.title; });
    const summaryFull = spoken.length ? `${summary}. ${spoken.join(", ")}` : summary;
    const inner = [
      h("span", { class: `ico${late ? " late" : ""}` }, h("ha-icon", { icon: this._cfg.icon || BADGE_DEFAULTS.icon })),
      h("span", { class: "txt" }, label ? h("span", { class: "label", text: label }) : null, h("span", { class: "main" }, parts),
        rows.length ? h("span", { class: `next${widest ? "" : " nowho"}`, role: "list", style: `--who-w: ${widest * 20 + (widest - 1) * 3}px` }, rows) : null),
    ];
    const el = tap
      ? h("button", { type: "button", class: "badge", "aria-label": summaryFull, onclick: () => this._fireTap() }, inner)
      : h("div", { class: "badge", role: "group", "aria-label": summary }, inner);
    this._body.replaceChildren(el);
    const own = this._cfg.design;
    this._card.classList.toggle("modern", (own === "classic" || own === "modern" ? own : this._designSetting) === "modern");
    this._card.lang = usableLang(this._lang());
  }
}

class TaskBoardBadgeEditor extends HTMLElement {
  setConfig(config) { this._config = { ...config }; this._render(); }
  set hass(hass) { this._hass = hass; this._render(); }
  _lang() { return pickLang("auto", this._hass); }

  _schema(lang) {
    const select = (options, extra = {}) => ({ select: { mode: "dropdown", options, ...extra } });
    const persons = Object.keys(this._hass.states).filter((id) => id.startsWith("person.")).map((id) => ({ value: id, label: this._hass.states[id].attributes.friendly_name || id }));
    return [
      { name: "title", selector: { text: {} } },
      { name: "design", selector: select(["auto", "classic", "modern"].map((v) => ({ value: v, label: tr(lang, `opt_design_${v}`) }))) },
      { name: "list", selector: select([{ value: "", label: tr(lang, "opt_list_all") }, ...(this._lists || []).map((l) => ({ value: l.id, label: listLabel(l.name) }))], { custom_value: true }) },
      { name: "person", selector: select([{ value: "", label: tr(lang, "opt_person_all") }, { value: "me", label: tr(lang, "opt_person_me") }, ...persons]) },
      { name: "show", selector: select(["both", "open", "overdue"].map((v) => ({ value: v, label: tr(lang, `opt_show_${v}`) }))) },
      { name: "days", selector: { number: { min: 0, max: 365, step: 1, mode: "box" } } },
      { name: "show_undated", selector: { boolean: {} } },
      { name: "items", selector: { number: { min: 0, max: 10, step: 1, mode: "box" } } },
      { name: "show_persons", selector: { boolean: {} } },
      { name: "hide_when_empty", selector: { boolean: {} } },
      { name: "icon", selector: { icon: {} } },
      { name: "tap_action", selector: { ui_action: {} } },
    ];
  }

  _render() {
    if (!this._config || !this._hass) return;
    const lang = this._lang();
    if (this._loadedFor !== lang) { this._loadedFor = lang; loadLanguage(lang).then(() => this._render()); }
    if (!this._listsRequested) {
      this._listsRequested = true;
      Promise.resolve(this._hass.callWS?.({ type: "task_board/lists" })).then((r) => { this._lists = r?.lists || []; this._render(); }).catch(() => {});
    }
    if (!TR.en) return;
    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.addEventListener("value-changed", (ev) => this._changed(ev));
      this.append(this._form);
    }
    this._form.hass = this._hass;
    this._form.data = { ...BADGE_DEFAULTS, ...this._config };
    this._form.schema = this._schema(lang);
    this._form.computeLabel = (schema) => tr(lang, `ed_badge_${schema.name}`);
  }

  _changed(ev) {
    ev.stopPropagation();
    const value = { ...this._config, ...ev.detail.value };
    for (const k of Object.keys(value)) {
      if (k === "type") continue;
      if (k in BADGE_DEFAULTS && k !== "title" && JSON.stringify(value[k]) === JSON.stringify(BADGE_DEFAULTS[k])) delete value[k];
      else if (value[k] === undefined || (value[k] === "" && k !== "title") || (k === "tap_action" && (!value[k] || value[k].action === "none"))) delete value[k];
    }
    this._config = value;
    this._render();
    this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: value }, bubbles: true, composed: true }));
  }
}

/* Erst anmelden, wenn die Oberfläche von Home Assistant steht: Sie ersetzt beim Start window.customElements durch ein eigenes
   Verzeichnis. War diese Datei schneller, ginge eine frühere Anmeldung verloren und das Dashboard zeigte "Konfigurationsfehler". */
const register = () => {
  /* Ist die Karte zusätzlich von Hand als Ressource eingetragen, kommt sie zweimal: dann zählt nur die erste */
  if (customElements.get("task-board-card")) return;
  customElements.define("task-board-card", TaskBoardCard);
  customElements.define("task-board-card-editor", TaskBoardCardEditor);
  customElements.define("task-board-badge", TaskBoardBadge);
  customElements.define("task-board-badge-editor", TaskBoardBadgeEditor);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: "task-board-card",
    name: "Task Board",
    description: "Task list with due dates, people, repeating tasks and reminders",
    preview: false,
  });
  /* Mini-Anzeige: Name und Beschreibung in der Kartenauswahl in der Browsersprache, mit Suchwörtern (mini, Übersicht, Info …) */
  const _deUi = String((typeof navigator !== "undefined" && navigator.language) || "").toLowerCase().startsWith("de");
  window.customCards.push({
    type: "task-board-badge",
    name: _deUi ? "Task Board Mini-Anzeige" : "Task Board mini display",
    description: _deUi
      ? "Winzige Info-Anzeige (nur lesen): offene und überfällige Aufgaben, Zähler, nächste Aufgaben. Mini, Übersicht"
      : "Tiny read-only info display: open and overdue tasks, counter, next tasks. Mini, overview, badge",
    preview: true,
  });
};
/* Ohne <home-assistant> (z. B. Cast) gibt es nichts abzuwarten */
if (document.querySelector("home-assistant")) customElements.whenDefined("home-assistant").then(register);
else register();
