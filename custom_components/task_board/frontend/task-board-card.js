/* Task Board – Dashboard-Karte für Home Assistant (ohne externe Abhängigkeiten) */

const I18N = {
  de: {
    title: "Aufgaben", placeholder: "Neue Aufgabe", due_date: "Fällig am", time: "Uhrzeit",
    today: "Heute", tomorrow: "Morgen", in_week: "In 1 Woche",
    repeat: "Wiederholen", repeat_none: "Nicht wiederholen", repeat_day: "Täglich", repeat_week: "Wöchentlich",
    repeat_week2: "Alle 2 Wochen", repeat_month: "Monatlich",
    repeat_every_day: "Alle {n} Tage", repeat_every_week: "Alle {n} Wochen", repeat_every_month: "Alle {n} Monate",
    add: "Hinzufügen", save: "Speichern", cancel: "Abbrechen", only_mine: "Nur meine",
    empty: "Nichts zu tun.", done: "Erledigt",
    due_today: "Heute fällig", due_tomorrow: "Morgen fällig ({date})", due_in: "In {n} Tagen ({date})",
    overdue_1: "Seit gestern überfällig ({date})", overdue_n: "Seit {n} Tagen überfällig ({date})",
    removed_today: "Wird heute entfernt", removed_in: "Wird in {n} Tagen entfernt",
    edit: "Bearbeiten", delete: "Löschen", deleted: "„{title}“ gelöscht", undo: "Rückgängig",
    mark_done: "„{title}“ als erledigt markieren", mark_open: "„{title}“ wieder öffnen",
    ed_title: "Titel", ed_persons: "Personen zur Auswahl (leer = Einstellung der Integration)", ed_language: "Sprache",
  },
  en: {
    title: "Tasks", placeholder: "New task", due_date: "Due date", time: "Time",
    today: "Today", tomorrow: "Tomorrow", in_week: "In 1 week",
    repeat: "Repeat", repeat_none: "Don't repeat", repeat_day: "Daily", repeat_week: "Weekly",
    repeat_week2: "Every 2 weeks", repeat_month: "Monthly",
    repeat_every_day: "Every {n} days", repeat_every_week: "Every {n} weeks", repeat_every_month: "Every {n} months",
    add: "Add", save: "Save", cancel: "Cancel", only_mine: "Only mine",
    empty: "Nothing to do.", done: "Done",
    due_today: "Due today", due_tomorrow: "Due tomorrow ({date})", due_in: "In {n} days ({date})",
    overdue_1: "Overdue since yesterday ({date})", overdue_n: "Overdue for {n} days ({date})",
    removed_today: "Removed today", removed_in: "Removed in {n} days",
    edit: "Edit", delete: "Delete", deleted: "“{title}” deleted", undo: "Undo",
    mark_done: "Mark “{title}” as done", mark_open: "Reopen “{title}”",
    ed_title: "Title", ed_persons: "People to choose from (empty = integration setting)", ed_language: "Language",
  },
};

const pickLang = (setting, hass) =>
  setting === "de" || setting === "en" ? setting : (hass?.locale?.language || hass?.language || "en").startsWith("de") ? "de" : "en";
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
const addDays = (n) => {
  const t = today();
  t.setDate(t.getDate() + n);
  return ymd(t);
};
const REPEAT_PRESETS = ["", "day:1", "week:1", "week:2", "month:1"];
const MINE_KEY = "task-board-only-mine";

const STYLE = `
  [hidden] { display: none !important; }
  ha-card { padding: 16px; }
  .head { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin: 0 0 12px; min-height: 8px; }
  .head-text { font-size: 1.25rem; font-weight: 500; color: var(--primary-text-color); }
  form { display: grid; gap: 8px; margin-bottom: 16px; }
  .row { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
  input[type=text], input[type=date], input[type=time], select {
    font: inherit; color: var(--primary-text-color); background: var(--secondary-background-color);
    border: 1px solid var(--divider-color); border-radius: 8px; padding: 9px 12px; min-width: 0;
  }
  input[type=text] { flex: 1 1 180px; }
  select { flex: 1 1 140px; }
  input:focus-visible, select:focus-visible, button:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 1px; }
  button {
    font: inherit; cursor: pointer; border-radius: 8px; border: 1px solid var(--divider-color);
    background: none; color: var(--primary-text-color); padding: 8px 14px;
  }
  button.primary { background: var(--primary-color); border-color: var(--primary-color); color: var(--text-primary-color, #fff); }
  .chip {
    display: inline-flex; align-items: center; gap: 6px; padding: 3px 10px 3px 3px;
    border: 1px solid var(--divider-color); border-radius: 999px; font-size: 0.85rem;
    color: var(--primary-text-color); background: none;
  }
  .chip.q, .chip.mine { padding: 4px 12px; }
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
  .task { display: flex; gap: 12px; align-items: flex-start; padding: 10px 0; border-bottom: 1px solid var(--divider-color); }
  .task:last-child { border-bottom: none; }
  .task input[type=checkbox] { width: 20px; height: 20px; margin: 2px 0 0; accent-color: var(--primary-color); cursor: pointer; flex: none; }
  .body { flex: 1; min-width: 0; }
  .title { color: var(--primary-text-color); overflow-wrap: anywhere; }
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
    this._editing = null;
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
    this._build();
  }

  getCardSize() { return 4 + Math.min(this._tasks.length, 8); }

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
    this._updateMe();
    if (!this._editing && !this._dateTouched) {
      this._date.value = this._defaultDate();
      this._syncQuick();
    }
    this._personSig = "";
    this._renderPersons();
    this._applyLanguage();
    this._renderList();
  }

  _call(msg) { return this._hass.callWS(msg).catch((e) => console.error("Task Board:", e)); }

  // ---------- Sprache ----------
  _lang() { return pickLang(this._config.language && this._config.language !== "auto" ? this._config.language : this._langSetting, this._hass); }
  _t(key, params) { return tr(this._lang(), key, params); }
  _locale() { return this._lang() === "de" ? "de-DE" : "en-GB"; }

  // ---------- Personen ----------
  _persons() {
    if (!this._hass) return [];
    // Vorrang: YAML der Karte > Einstellung der Integration > alle Personen
    const ids = this._config.persons?.length
      ? this._config.persons
      : this._allowed?.length
      ? this._allowed
      : Object.keys(this._hass.states).filter((id) => id.startsWith("person."));
    return ids.filter((id) => this._hass.states[id]).map((id) => this._hass.states[id]);
  }

  _updateMe() {
    const uid = this._hass?.user?.id;
    this._meId = uid
      ? Object.values(this._hass.states).find((s) => s.entity_id.startsWith("person.") && s.attributes.user_id === uid)?.entity_id || null
      : null;
    if (this._mineBtn) this._mineBtn.hidden = !this._meId;
  }

  _avatar(state) {
    const name = state.attributes.friendly_name || state.entity_id;
    const pic = state.attributes.entity_picture;
    return pic ? h("img", { class: "av", src: pic, alt: "" }) : h("span", { class: "av", text: name.slice(0, 1).toUpperCase() });
  }

  // ---------- Aufbau ----------
  _defaultDate() { return this._defaultDays == null ? "" : addDays(this._defaultDays); }

  _build() {
    const root = this.shadowRoot;
    root.replaceChildren(h("style", { textContent: STYLE }));

    this._heading = h("div", { class: "head-text" });
    this._mineBtn = h("button", { type: "button", class: "chip mine", hidden: true, onclick: () => this._toggleMine() });
    this._title = h("input", { type: "text", maxLength: 200 });
    this._date = h("input", { type: "date", value: this._defaultDate(), onchange: () => { this._dateTouched = true; this._syncQuick(); } });
    this._time = h("input", { type: "time" });
    this._repeat = h("select");
    this._quick = h("div", { class: "row" });
    this._chips = h("div", { class: "row" });
    this._submit = h("button", { class: "primary", type: "submit" });
    this._cancel = h("button", { type: "button", hidden: true, onclick: () => this._resetForm() });
    this._undo = h("div", { class: "undo", hidden: true });
    this._listEl = h("div");

    const form = h(
      "form",
      { onsubmit: (e) => { e.preventDefault(); this._save(); } },
      h("div", { class: "row" }, this._title),
      h("div", { class: "row" }, this._date, this._time, this._repeat),
      this._quick,
      this._chips,
      h("div", { class: "row" }, this._submit, this._cancel)
    );
    root.append(h("ha-card", {}, h("div", { class: "head" }, this._heading, this._mineBtn), form, this._undo, this._listEl));

    this._personSig = "";
    this._appliedLang = null;
    this._updateMe();
    this._applyLanguage();
    this._renderPersons();
    this._renderList();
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

  _applyLanguage() {
    const lang = this._lang();
    if (lang === this._appliedLang || !this._title) return;
    this._appliedLang = lang;
    const t = (k, p) => this._t(k, p);
    this._heading.textContent = this._config.title ?? t("title");
    this._title.placeholder = t("placeholder");
    this._title.setAttribute("aria-label", t("placeholder"));
    this._date.setAttribute("aria-label", t("due_date"));
    this._time.setAttribute("aria-label", t("time"));
    this._repeat.setAttribute("aria-label", t("repeat"));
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
    this._submit.textContent = this._editing ? t("save") : t("add");
    this._cancel.textContent = t("cancel");
    this._mineBtn.textContent = t("only_mine");
    this._mineBtn.setAttribute("aria-pressed", String(this._onlyMine));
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

  _renderPersons() {
    if (!this._chips) return;
    const persons = this._persons();
    const sig = persons.map((p) => p.entity_id + (p.attributes.entity_picture || "")).join("|");
    if (sig === this._personSig) return;
    this._personSig = sig;
    this._chips.replaceChildren(
      ...persons.map((p) =>
        h(
          "button",
          {
            type: "button", class: "chip", "aria-pressed": String(this._selected.has(p.entity_id)),
            onclick: (e) => {
              const id = p.entity_id;
              this._selected.has(id) ? this._selected.delete(id) : this._selected.add(id);
              e.currentTarget.setAttribute("aria-pressed", String(this._selected.has(id)));
            },
          },
          this._avatar(p),
          p.attributes.friendly_name || p.entity_id
        )
      )
    );
  }

  // ---------- Formular ----------
  _resetForm() {
    this._editing = null;
    this._dateTouched = false;
    this._title.value = "";
    this._date.value = this._defaultDate();
    this._time.value = "";
    this._fillRepeat("");
    this._selected.clear();
    this._submit.textContent = this._t("add");
    this._cancel.hidden = true;
    this._syncQuick();
    this._personSig = "";
    this._renderPersons();
  }

  _edit(task) {
    this._editing = task.id;
    this._dateTouched = true;
    this._title.value = task.title;
    this._date.value = task.due ? task.due.slice(0, 10) : "";
    this._time.value = task.due && task.due.length > 10 ? task.due.slice(11, 16) : "";
    this._fillRepeat(task.repeat ? `${task.repeat.unit}:${task.repeat.every}` : "");
    this._selected = new Set(task.assignees);
    this._submit.textContent = this._t("save");
    this._cancel.hidden = false;
    this._syncQuick();
    this._personSig = "";
    this._renderPersons();
    this._title.focus();
  }

  async _save() {
    const title = this._title.value.trim();
    if (!title) return this._title.focus();
    const date = this._date.value;
    const [unit, every] = (this._repeat.value || "").split(":");
    const payload = {
      title,
      due: date ? (this._time.value ? `${date}T${this._time.value}` : date) : null,
      assignees: [...this._selected],
      repeat: unit ? { unit, every: Number(every) } : null,
    };
    if (this._editing) await this._call({ type: "task_board/update", task_id: this._editing, ...payload });
    else await this._call({ type: "task_board/add", ...payload });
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

  // ---------- Liste ----------
  _dueLabel(task) {
    if (!task.due) return null;
    const day = parseDay(task.due);
    const diff = Math.round((day - today()) / DAY);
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
    const states = task.assignees.map((id) => this._hass?.states[id]).filter(Boolean);
    const due = !task.done && this._dueLabel(task);
    const meta = [];
    if (task.done) meta.push(h("span", { text: this._removalLabel(task) }));
    else if (due) meta.push(h("span", { class: `due ${due.cls}`, text: due.text }));
    if (task.repeat && !task.done) meta.push(h("span", { text: `↻ ${this._repeatLabel(task.repeat)}` }));
    for (const s of states)
      meta.push(h("span", { class: "chip", style: "padding-right:8px" }, this._avatar(s), s.attributes.friendly_name || s.entity_id));

    return h(
      "div",
      { class: `task${task.done ? " done" : ""}` },
      h("input", {
        type: "checkbox", checked: task.done,
        "aria-label": this._t(task.done ? "mark_open" : "mark_done", { title: task.title }),
        onchange: (e) => this._call({ type: "task_board/set_done", task_id: task.id, done: e.target.checked }),
      }),
      h("div", { class: "body" }, h("div", { class: "title", text: task.title }), meta.length ? h("div", { class: "meta" }, meta) : null),
      h(
        "div", { class: "tools" },
        task.done ? null : h("button", { type: "button", title: this._t("edit"), "aria-label": this._t("edit"), text: "✎", onclick: () => this._edit(task) }),
        h("button", { type: "button", title: this._t("delete"), "aria-label": this._t("delete"), text: "✕", onclick: () => this._delete(task) })
      )
    );
  }

  _renderList() {
    if (!this._listEl) return;
    const byDue = (a, b) => (a.due || "9999").localeCompare(b.due || "9999") || a.created.localeCompare(b.created);
    const visible = this._onlyMine && this._meId ? this._tasks.filter((t) => t.assignees.includes(this._meId)) : this._tasks;
    const open = visible.filter((t) => !t.done).sort(byDue);
    const done = visible.filter((t) => t.done).sort((a, b) => b.done_at.localeCompare(a.done_at));
    const children = [
      ...(open.length ? open.map((t) => this._row(t)) : [h("div", { class: "empty", text: this._t("empty") })]),
      done.length ? h("div", { class: "divider", text: this._t("done") }) : null,
      ...done.map((t) => this._row(t)),
    ].filter(Boolean);
    this._listEl.replaceChildren(...children);
  }
}

/* ---------- Visueller Karten-Editor ---------- */
class TaskBoardCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = { ...config };
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  _render() {
    if (!this._config || !this._hass) return;
    const lang = pickLang("auto", this._hass);
    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.addEventListener("value-changed", (ev) => {
        const value = { ...ev.detail.value };
        for (const k of Object.keys(value)) if (value[k] === "" || (Array.isArray(value[k]) && !value[k].length)) delete value[k];
        this._config = value;
        this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: value }, bubbles: true, composed: true }));
      });
      this.append(this._form);
    }
    const labels = { title: tr(lang, "ed_title"), persons: tr(lang, "ed_persons"), language: tr(lang, "ed_language") };
    this._form.hass = this._hass;
    this._form.data = this._config;
    this._form.computeLabel = (schema) => labels[schema.name] || schema.name;
    this._form.schema = [
      { name: "title", selector: { text: {} } },
      { name: "persons", selector: { entity: { domain: "person", multiple: true } } },
      {
        name: "language",
        selector: { select: { mode: "dropdown", options: [{ value: "auto", label: "Auto" }, { value: "de", label: "Deutsch" }, { value: "en", label: "English" }] } },
      },
    ];
  }
}

customElements.define("task-board-card", TaskBoardCard);
customElements.define("task-board-card-editor", TaskBoardCardEditor);
window.customCards = window.customCards || [];
window.customCards.push({
  type: "task-board-card",
  name: "Task Board",
  description: "Task list with due dates, people, repeating tasks and reminders",
});
