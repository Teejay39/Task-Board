/* Task Board – Dashboard-Karte für Home Assistant (ohne externe Abhängigkeiten) */

/* ===================== Texte (Deutsch / Englisch) =====================
   Neue Sprache hinzufügen: Block kopieren, Sprachkürzel ändern, übersetzen. */
const I18N = {
  de: {
    title: "Aufgaben", placeholder: "Neue Aufgabe", add: "Hinzufügen", save: "Speichern", cancel: "Abbrechen",
    more: "Weitere Optionen", less: "Weniger Optionen",
    due_date: "Fällig am", time: "Uhrzeit", today: "Heute", tomorrow: "Morgen", in_week: "In 1 Woche",
    repeat: "Wiederholen", repeat_none: "Nicht wiederholen", repeat_day: "Täglich", repeat_week: "Wöchentlich",
    repeat_week2: "Alle 2 Wochen", repeat_month: "Monatlich",
    repeat_every_day: "Alle {n} Tage", repeat_every_week: "Alle {n} Wochen", repeat_every_month: "Alle {n} Monate",
    priority: "Priorität", prio_low: "Niedrige Priorität", prio_normal: "Normale Priorität", prio_high: "Hohe Priorität",
    category: "Kategorie", category_ph: "Kategorie (z. B. Haushalt)", notes: "Notiz", notes_ph: "Notiz hinzufügen …",
    only_mine: "Nur meine", counter: "{n} offen",
    rotate: "Reihum (nach jeder Runde ist die nächste Person dran)", rotation_tip: "Reihum: {names}",
    stats_week: "Erledigt in den letzten 7 Tagen", stats_month: "Erledigt in den letzten 30 Tagen", stats_year: "Erledigt in den letzten 12 Monaten",
    stats_total: "Zusammen: {n}",
    group_overdue: "Überfällig", group_today: "Heute", group_tomorrow: "Morgen", group_week: "Diese Woche",
    group_later: "Später", group_nodate: "Ohne Datum", group_nocat: "Ohne Kategorie", group_unassigned: "Nicht zugewiesen",
    empty: "Nichts zu tun.", empty_filtered: "Keine passenden Aufgaben.", done: "Erledigt",
    due_today: "Heute fällig", due_tomorrow: "Morgen fällig ({date})", due_in: "In {n} Tagen ({date})",
    overdue_1: "Seit gestern überfällig ({date})", overdue_n: "Seit {n} Tagen überfällig ({date})",
    removed_today: "Wird heute entfernt", removed_in: "Wird in {n} Tagen entfernt",
    edit: "Bearbeiten", delete: "Löschen", deleted: "„{title}“ gelöscht", undo: "Rückgängig",
    mark_done: "„{title}“ als erledigt markieren", mark_open: "„{title}“ wieder öffnen",
    hint_prefix: "Erkannt:",
    /* Karten-Editor */
    ed_sec_general: "Allgemein", ed_sec_display: "Darstellung", ed_sec_form: "Eingabeformular",
    ed_title: "Titel (leer lassen für Standard)", ed_persons: "Personen zur Auswahl (leer = Einstellung der Integration)",
    ed_language: "Sprache", ed_group_by: "Liste gruppieren nach", ed_density: "Abstände",
    ed_person_display: "Personen in der Liste anzeigen als", ed_picker_display: "Personen im Formular anzeigen als",
    ed_show_completed: "Erledigte Aufgaben anzeigen", ed_show_counter: "Anzahl offener Aufgaben anzeigen",
    ed_show_person_filter: "Filter nach Person anzeigen", ed_show_mine_button: "Schalter „Nur meine“ anzeigen",
    ed_details: "Angezeigte Angaben pro Aufgabe", ed_form_style: "Formular", ed_form_fields: "Felder im Formular",
    ed_quick_add: "Schnelleingabe (z. B. „Müll morgen @Julia !“)",
    ed_show_stats: "Auswertung anzeigen (wer wie viel erledigt hat)", ed_stats_period: "Zeitraum der Auswertung",
    opt_period_week: "7 Tage", opt_period_month: "30 Tage", opt_period_year: "12 Monate",
    opt_auto: "Automatisch (wie Home Assistant)",
    opt_group_none: "Nicht gruppieren", opt_group_date: "Fälligkeit", opt_group_person: "Person", opt_group_category: "Kategorie",
    opt_density_comfortable: "Normal", opt_density_compact: "Kompakt",
    opt_pd_both: "Bild und Name", opt_pd_avatar: "Nur Bild", opt_pd_name: "Nur Name",
    opt_form_collapsed: "Eingeklappt (nur Titel)", opt_form_expanded: "Immer ausgeklappt",
    opt_detail_due: "Fälligkeit", opt_detail_repeat: "Wiederholung", opt_detail_persons: "Personen",
    opt_detail_category: "Kategorie", opt_detail_notes: "Notiz",
    opt_field_date: "Datum", opt_field_time: "Uhrzeit", opt_field_repeat: "Wiederholung", opt_field_quick_dates: "Schnellauswahl Datum",
    opt_field_persons: "Personen", opt_field_priority: "Priorität", opt_field_category: "Kategorie", opt_field_notes: "Notiz",
    opt_field_rotate: "Reihum",
  },
  en: {
    title: "Tasks", placeholder: "New task", add: "Add", save: "Save", cancel: "Cancel",
    more: "More options", less: "Fewer options",
    due_date: "Due date", time: "Time", today: "Today", tomorrow: "Tomorrow", in_week: "In 1 week",
    repeat: "Repeat", repeat_none: "Don't repeat", repeat_day: "Daily", repeat_week: "Weekly",
    repeat_week2: "Every 2 weeks", repeat_month: "Monthly",
    repeat_every_day: "Every {n} days", repeat_every_week: "Every {n} weeks", repeat_every_month: "Every {n} months",
    priority: "Priority", prio_low: "Low priority", prio_normal: "Normal priority", prio_high: "High priority",
    category: "Category", category_ph: "Category (e.g. Household)", notes: "Notes", notes_ph: "Add a note …",
    only_mine: "Only mine", counter: "{n} open",
    rotate: "In turns (the next person is up after each round)", rotation_tip: "In turns: {names}",
    stats_week: "Completed in the last 7 days", stats_month: "Completed in the last 30 days", stats_year: "Completed in the last 12 months",
    stats_total: "Together: {n}",
    group_overdue: "Overdue", group_today: "Today", group_tomorrow: "Tomorrow", group_week: "This week",
    group_later: "Later", group_nodate: "No date", group_nocat: "No category", group_unassigned: "Unassigned",
    empty: "Nothing to do.", empty_filtered: "No matching tasks.", done: "Done",
    due_today: "Due today", due_tomorrow: "Due tomorrow ({date})", due_in: "In {n} days ({date})",
    overdue_1: "Overdue since yesterday ({date})", overdue_n: "Overdue for {n} days ({date})",
    removed_today: "Removed today", removed_in: "Removed in {n} days",
    edit: "Edit", delete: "Delete", deleted: "“{title}” deleted", undo: "Undo",
    mark_done: "Mark “{title}” as done", mark_open: "Reopen “{title}”",
    hint_prefix: "Detected:",
    ed_sec_general: "General", ed_sec_display: "Appearance", ed_sec_form: "Input form",
    ed_title: "Title (leave empty for default)", ed_persons: "People to choose from (empty = integration setting)",
    ed_language: "Language", ed_group_by: "Group the list by", ed_density: "Spacing",
    ed_person_display: "Show people in the list as", ed_picker_display: "Show people in the form as",
    ed_show_completed: "Show completed tasks", ed_show_counter: "Show number of open tasks",
    ed_show_person_filter: "Show filter by person", ed_show_mine_button: "Show “Only mine” switch",
    ed_details: "Details shown per task", ed_form_style: "Form", ed_form_fields: "Fields in the form",
    ed_quick_add: "Quick entry (e.g. “Trash tomorrow @Julia !”)",
    ed_show_stats: "Show statistics (who completed how much)", ed_stats_period: "Statistics period",
    opt_period_week: "7 days", opt_period_month: "30 days", opt_period_year: "12 months",
    opt_auto: "Automatic (same as Home Assistant)",
    opt_group_none: "Don't group", opt_group_date: "Due date", opt_group_person: "Person", opt_group_category: "Category",
    opt_density_comfortable: "Normal", opt_density_compact: "Compact",
    opt_pd_both: "Picture and name", opt_pd_avatar: "Picture only", opt_pd_name: "Name only",
    opt_form_collapsed: "Collapsed (title only)", opt_form_expanded: "Always expanded",
    opt_detail_due: "Due date", opt_detail_repeat: "Repeat", opt_detail_persons: "People",
    opt_detail_category: "Category", opt_detail_notes: "Notes",
    opt_field_date: "Date", opt_field_time: "Time", opt_field_repeat: "Repeat", opt_field_quick_dates: "Quick date buttons",
    opt_field_persons: "People", opt_field_priority: "Priority", opt_field_category: "Category", opt_field_notes: "Notes",
    opt_field_rotate: "In turns",
  },
};

const ALL_DETAILS = ["due", "repeat", "persons", "category", "notes"];
const ALL_FIELDS = ["date", "time", "repeat", "rotate", "quick_dates", "persons", "priority", "category", "notes"];
const DEFAULTS = {
  language: "auto",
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
  form_fields: ALL_FIELDS,
  quick_add: true,
};

const pickLang = (setting, hass) =>
  setting === "de" || setting === "en"
    ? setting
    : (hass?.locale?.language || hass?.language || "en").startsWith("de") ? "de" : "en";
const tr = (lang, key, params = {}) => {
  let s = (I18N[lang] || I18N.en)[key] ?? I18N.en[key] ?? key;
  for (const [k, v] of Object.entries(params)) s = s.replaceAll(`{${k}}`, v);
  return s;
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
const REPEAT_PRESETS = ["", "day:1", "week:1", "week:2", "month:1"];
const MINE_KEY = "task-board-only-mine";
const PRIO_ORDER = { high: 0, normal: 1, low: 2 };

/* ===================== Schnelleingabe =====================
   "Wäsche abnehmen morgen 18:00 @Julia #Haushalt !"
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

function parseQuick(text, persons, base = today()) {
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
  const weekdayNames = [...WEEKDAYS.de, ...WEEKDAYS.en];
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
    if (low in RELATIVE) date = addDays(RELATIVE[low], base);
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
  input[type=text], input[type=date], input[type=time], select, textarea {
    font: inherit; color: var(--primary-text-color); background: var(--secondary-background-color);
    border: 1px solid var(--divider-color); border-radius: 8px; padding: 9px 12px; min-width: 0; box-sizing: border-box;
  }
  input[type=text] { flex: 1 1 180px; }
  select { flex: 1 1 140px; }
  textarea { width: 100%; resize: vertical; min-height: 56px; }
  input:focus-visible, select:focus-visible, textarea:focus-visible, button:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 1px; }
  button {
    font: inherit; cursor: pointer; border-radius: 8px; border: 1px solid var(--divider-color);
    background: none; color: var(--primary-text-color); padding: 8px 14px;
  }
  button.primary { background: var(--primary-color); border-color: var(--primary-color); color: var(--text-primary-color, #fff); }
  button.toggle { padding: 8px 12px; color: var(--secondary-text-color); }
  .hint { font-size: 0.85rem; color: var(--secondary-text-color); min-height: 0; }
  .chip {
    display: inline-flex; align-items: center; gap: 6px; padding: 3px 10px 3px 3px;
    border: 1px solid var(--divider-color); border-radius: 999px; font-size: 0.85rem;
    color: var(--primary-text-color); background: none;
  }
  .chip.q, .chip.mine, .chip.cat, .chip.name { padding: 4px 12px; }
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
  .tools button { border: none; padding: 4px 8px; color: var(--secondary-text-color); }
  .divider { display: flex; align-items: center; gap: 12px; margin: 16px 0 4px; font-size: 0.85rem; color: var(--secondary-text-color); }
  .divider::before, .divider::after { content: ""; flex: 1; border-top: 1px solid var(--divider-color); }
  .divider::before { flex: 0 0 16px; }
  .task.done { opacity: 0.5; }
  .task.done .title { text-decoration: line-through; }
  .empty { color: var(--secondary-text-color); padding: 8px 0; }
  .rot { display: flex; align-items: center; gap: 8px; font-size: 0.9rem; color: var(--primary-text-color); cursor: pointer; }
  .rot input { width: 18px; height: 18px; accent-color: var(--primary-color); margin: 0; }
  .stats { margin-top: 16px; padding-top: 12px; border-top: 1px solid var(--divider-color); }
  .stats-title { font-size: 0.8rem; font-weight: 500; letter-spacing: .04em; text-transform: uppercase; color: var(--secondary-text-color); margin-bottom: 8px; }
  .stats .chip b { margin-left: 2px; }
  .stats-total { font-size: 0.85rem; color: var(--secondary-text-color); }
  .sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
`;

class TaskBoardCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = {};
    this._tasks = [];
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
  }

  connectedCallback() { this._ensureSubscribed(); }

  disconnectedCallback() {
    if (this._unsub) { this._unsub(); this._unsub = null; }
    clearTimeout(this._undoTimer);
  }

  async _ensureSubscribed() {
    if (this._unsub || this._subscribing || !this._hass || !this.isConnected) return;
    this._subscribing = true;
    try {
      this._unsub = await this._hass.connection.subscribeMessage((data) => this._onData(data), { type: "task_board/subscribe" });
    } catch (e) {
      console.error("Task Board: subscribe failed", e);
    } finally {
      this._subscribing = false;
    }
  }

  _onData(data) {
    this._tasks = data.tasks;
    this._retention = data.retention_days;
    this._allowed = data.persons || [];
    this._langSetting = data.language || "auto";
    this._defaultDays = "default_due_days" in data ? data.default_due_days : 1;
    this._statData = data.stats || null;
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
  _locale() { return this._lang() === "de" ? "de-DE" : "en-GB"; }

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
  _defaultDate() { return this._defaultDays == null ? "" : addDays(this._defaultDays); }
  _hasField(f) { return this._cfg.form_fields.includes(f); }

  _build() {
    const root = this.shadowRoot;
    root.replaceChildren(h("style", { textContent: STYLE }));

    this._heading = h("div", { class: "head-text" });
    this._counter = h("span", { class: "counter", hidden: true });
    this._mineBtn = h("button", { type: "button", class: "chip mine", hidden: true, onclick: () => this._toggleMine() });
    this._title = h("input", { type: "text", maxLength: 200, autocomplete: "off", oninput: () => this._updateHint() });
    this._toggle = h("button", { type: "button", class: "toggle", "aria-expanded": "false", onclick: () => this._setExpanded(!this._expanded) });
    this._submit = h("button", { class: "primary", type: "submit" });
    this._cancel = h("button", { type: "button", hidden: true, onclick: () => this._resetForm() });
    this._hint = h("div", { class: "hint", "aria-live": "polite", hidden: true });

    this._date = h("input", { type: "date", value: this._defaultDate(), onchange: () => { this._dateTouched = true; this._syncQuick(); } });
    this._time = h("input", { type: "time" });
    this._repeat = h("select");
    this._quick = h("div", { class: "row" });
    this._chips = h("div", { class: "row" });
    this._priority = h("select");
    this._category = h("input", { type: "text", maxLength: 40, autocomplete: "off" });
    this._category.setAttribute("list", "tb-cats"); // "list" ist schreibgeschützt, daher als Attribut
    this._catList = h("datalist", { id: "tb-cats" });
    this._notes = h("textarea", { maxLength: 500, rows: 2 });
    this._repeat.addEventListener("change", () => this._syncRotate());
    this._rotateBox = h("input", { type: "checkbox" });
    this._rotateText = h("span");
    this._rotateRow = h("label", { class: "rot", hidden: true }, this._rotateBox, this._rotateText);
    this._rowDate = h("div", { class: "row" }, this._date, this._time, this._repeat);
    this._rowMeta = h("div", { class: "row" }, this._priority, this._category, this._catList);
    this._extras = h("div", { class: "extras" }, this._rowDate, this._quick, this._chips, this._rotateRow, this._rowMeta, this._notes);
    this._stats = h("div", { class: "stats", hidden: true });
    this._undo = h("div", { class: "undo", hidden: true, role: "status" });
    this._filters = h("div", { class: "row filters", hidden: true });
    this._listEl = h("div");

    const form = h(
      "form",
      { onsubmit: (e) => { e.preventDefault(); this._save(); } },
      h("div", { class: "row" }, this._title, this._toggle, this._submit, this._cancel),
      this._hint,
      this._extras
    );
    this._head = h("div", { class: "head" }, this._heading, h("div", { class: "head-right" }, this._counter, this._mineBtn));
    root.append(h("ha-card", { class: this._cfg.density === "compact" ? "compact" : "" }, this._head, form, this._undo, this._filters, this._listEl, this._stats));

    this._personSig = "";
    this._appliedLang = null;
    this._updateMe();
    this._applyLanguage();
    this._renderPersons();
    this._renderCategories();
    this._applyFormVisibility();
    this._renderList();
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
    this._quick.hidden = !(has("quick_dates") && has("date"));
    this._chips.hidden = !has("persons") || !this._chips.childNodes.length;
    this._priority.hidden = !has("priority");
    this._category.hidden = !has("category");
    this._rowMeta.hidden = !(has("priority") || has("category"));
    this._notes.hidden = !has("notes");
    this._syncRotate();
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
    const preset = { "day:1": "repeat_day", "week:1": "repeat_week", "week:2": "repeat_week2", "month:1": "repeat_month" }[key];
    return preset ? this._t(preset) : this._t(`repeat_every_${rep.unit}`, { n: rep.every });
  }

  _fillRepeat(value = this._repeat.value) {
    const options = REPEAT_PRESETS.includes(value) ? REPEAT_PRESETS : [...REPEAT_PRESETS, value];
    this._repeat.replaceChildren(
      ...options.map((v) => {
        const [unit, every] = v.split(":");
        return h("option", { value: v, text: this._repeatLabel(unit ? { unit, every: Number(every) } : null) });
      })
    );
    this._repeat.value = value;
  }

  _fillPriority(value = this._priority.value || "normal") {
    this._priority.replaceChildren(
      ...["high", "normal", "low"].map((p) => h("option", { value: p, text: this._t(`prio_${p}`) }))
    );
    this._priority.value = value;
  }

  _applyLanguage() {
    const lang = this._lang();
    if (lang === this._appliedLang || !this._title) return;
    this._appliedLang = lang;
    const t = (k, p) => this._t(k, p);
    this._heading.textContent = this._cfg.title === undefined ? t("title") : this._cfg.title;
    this._head.hidden = !this._heading.textContent && this._counter.hidden && this._mineBtn.hidden;
    this._title.placeholder = t("placeholder");
    this._title.setAttribute("aria-label", t("placeholder"));
    this._date.setAttribute("aria-label", t("due_date"));
    this._time.setAttribute("aria-label", t("time"));
    this._repeat.setAttribute("aria-label", t("repeat"));
    this._rotateText.textContent = t("rotate");
    this._priority.setAttribute("aria-label", t("priority"));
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

  _toggleMine() {
    this._onlyMine = !this._onlyMine;
    try { localStorage.setItem(MINE_KEY, this._onlyMine ? "1" : "0"); } catch (e) { /* ignorieren */ }
    this._mineBtn.setAttribute("aria-pressed", String(this._onlyMine));
    this._renderList();
  }

  _renderCategories() {
    if (!this._catList) return;
    const cats = [...new Set(this._tasks.map((t) => t.category).filter(Boolean))].sort();
    this._catList.replaceChildren(...cats.map((c) => h("option", { value: c })));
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
    const p = parseQuick(this._title.value, this._persons());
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
    this._fillRepeat("");
    this._fillPriority("normal");
    this._rotateBox.checked = false;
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
    this._dateTouched = true;
    this._title.value = task.title;
    this._date.value = task.due ? task.due.slice(0, 10) : "";
    this._time.value = task.due && task.due.length > 10 ? task.due.slice(11, 16) : "";
    this._fillRepeat(task.repeat ? `${task.repeat.unit}:${task.repeat.every}` : "");
    this._fillPriority(task.priority || "normal");
    this._category.value = task.category || "";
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
        const [unit, every] = (this._repeat.value || "").split(":");
        payload.repeat = unit ? { unit, every: Number(every) } : null;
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
      if (has("notes")) payload.notes = this._notes.value.trim();
      await this._call(payload);
    } else {
      const p = this._cfg.quick_add ? parseQuick(raw, this._persons()) : { title: raw, persons: [] };
      const date = p.date || this._date.value;
      const time = p.time || (has("time") ? this._time.value : "");
      const [unit, every] = (this._repeat.value || "").split(":");
      await this._call({
        type: "task_board/add",
        title: p.title || raw,
        due: dueOf(date, date ? time : ""),
        assignees: [...new Set([...this._selected, ...p.persons])],
        rotation: this._rotateOn() ? [...new Set([...this._selected, ...p.persons])] : [],
        repeat: unit && has("repeat") ? { unit, every: Number(every) } : null,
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
    if (d.includes("persons"))
      for (const s of task.assignees.map((id) => this._hass?.states[id]).filter(Boolean))
        meta.push(this._personChip(s, this._cfg.person_display));
    if (d.includes("persons") && task.rotation && task.rotation.length && !task.done) {
      const names = task.rotation.map((id) => this._hass?.states[id]?.attributes.friendly_name || id);
      meta.push(h("span", { class: "rot-tag", text: "🔄", title: this._t("rotation_tip", { names: names.join(" → ") }), "aria-label": this._t("rotation_tip", { names: names.join(" → ") }), role: "img" }));
    }

    return h(
      "div",
      { class: `task${task.done ? " done" : ""}${prio === "low" ? " low" : ""}` },
      h("input", {
        type: "checkbox", checked: task.done,
        "aria-label": this._t(task.done ? "mark_open" : "mark_done", { title: task.title }),
        onchange: (e) => this._call({ type: "task_board/set_done", task_id: task.id, done: e.target.checked }),
      }),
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
        task.done ? null : h("button", { type: "button", title: this._t("edit"), "aria-label": this._t("edit"), text: "✎", onclick: () => this._edit(task) }),
        h("button", { type: "button", title: this._t("delete"), "aria-label": this._t("delete"), text: "✕", onclick: () => this._delete(task) })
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
    // category
    for (const t of sorted) put(t.category || "~", t.category || this._t("group_nocat"), t);
    return [...groups.values()].sort((a, b) => (a.key === "~") - (b.key === "~") || a.label.localeCompare(b.label));
  }

  _renderList() {
    if (!this._listEl || !this._hass) return;
    let visible = this._tasks;
    if (this._onlyMine && this._meId) visible = visible.filter((t) => t.assignees.includes(this._meId));
    if (this._filter.size) visible = visible.filter((t) => t.assignees.some((a) => this._filter.has(a)));
    const open = visible.filter((t) => !t.done);
    const done = visible.filter((t) => t.done).sort((a, b) => (b.done_at || "").localeCompare(a.done_at || ""));

    // Zähler
    const allOpen = this._tasks.filter((t) => !t.done).length;
    this._counter.hidden = !this._cfg.show_counter;
    this._counter.textContent = this._t("counter", { n: allOpen });
    this._head.hidden = !this._heading.textContent && this._counter.hidden && this._mineBtn.hidden;

    const children = [];
    if (!open.length) {
      children.push(h("div", { class: "empty", text: this._t(this._tasks.length && !done.length ? "empty_filtered" : "empty") }));
    } else {
      for (const g of this._groups(open)) {
        if (g.label) children.push(h("div", { class: `group${g.late ? " late" : ""}` }, g.label, h("span", { class: "n", text: String(g.tasks.length) })));
        children.push(...g.tasks.map((t) => this._row(t)));
      }
    }
    if (this._cfg.show_completed && done.length) {
      children.push(h("div", { class: "divider", text: this._t("done") }), ...done.map((t) => this._row(t)));
    }
    this._listEl.replaceChildren(...children);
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
    this._stats.replaceChildren(
      h("div", { class: "stats-title", text: this._t(`stats_${period}`) }),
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
    const select = (options, extra = {}) => ({ select: { mode: "dropdown", options, ...extra } });
    const multi = (options) => ({ select: { multiple: true, mode: "list", options } });
    const o = (values, prefix) => values.map((v) => ({ value: v, label: tr(lang, `${prefix}_${v}`) }));
    return [
      {
        key: "ed_sec_general", open: true,
        schema: [
          { name: "title", selector: { text: {} } },
          { name: "language", selector: select([{ value: "auto", label: tr(lang, "opt_auto") }, { value: "de", label: "Deutsch" }, { value: "en", label: "English" }]) },
          { name: "persons", selector: { entity: { domain: "person", multiple: true } } },
        ],
      },
      {
        key: "ed_sec_display", open: true,
        schema: [
          { name: "group_by", selector: select(o(["date", "person", "category", "none"], "opt_group")) },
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

customElements.define("task-board-card", TaskBoardCard);
customElements.define("task-board-card-editor", TaskBoardCardEditor);
window.customCards = window.customCards || [];
window.customCards.push({
  type: "task-board-card",
  name: "Task Board",
  description: "Task list with due dates, people, repeating tasks and reminders",
  preview: false,
});
