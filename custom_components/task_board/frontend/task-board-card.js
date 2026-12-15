/* Task-Board-Karte für Home Assistant – ohne externe Abhängigkeiten */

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
const ymd = (d) =>
  `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const tomorrow = () => {
  const t = today();
  t.setDate(t.getDate() + 1);
  return ymd(t);
};
const plural = (n, one, many) => `${n} ${n === 1 ? one : many}`;

const STYLE = `
  ha-card { padding: 16px; }
  .head { font-size: 1.25rem; font-weight: 500; margin: 0 0 12px; color: var(--primary-text-color); }
  form { display: grid; gap: 8px; margin-bottom: 16px; }
  .row { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
  input[type=text], input[type=date] {
    font: inherit; color: var(--primary-text-color); background: var(--secondary-background-color);
    border: 1px solid var(--divider-color); border-radius: 8px; padding: 9px 12px; min-width: 0;
  }
  input[type=text] { flex: 1 1 180px; }
  input:focus-visible, button:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 1px; }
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
  button.chip[aria-pressed=true] { background: var(--primary-color); border-color: var(--primary-color); color: var(--text-primary-color, #fff); }
  .av {
    width: 22px; height: 22px; border-radius: 50%; object-fit: cover; flex: none;
    display: inline-flex; align-items: center; justify-content: center;
    background: var(--secondary-background-color); color: var(--secondary-text-color); font-size: 0.7rem;
  }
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
    this._tasks = [];
    this._retention = 3;
    this._selected = new Set();
    this._editing = null;
    this._personSig = "";
  }

  static getStubConfig() {
    return { title: "Aufgaben" };
  }

  setConfig(config) {
    this._config = { title: "Aufgaben", ...config };
    this._build();
  }

  getCardSize() {
    return 4 + Math.min(this._tasks.length, 8);
  }

  set hass(hass) {
    this._hass = hass;
    this._renderPersons();
    this._ensureSubscribed();
  }

  connectedCallback() {
    this._ensureSubscribed();
  }

  disconnectedCallback() {
    if (this._unsub) {
      this._unsub();
      this._unsub = null;
    }
  }

  async _ensureSubscribed() {
    if (this._unsub || this._subscribing || !this._hass || !this.isConnected) return;
    this._subscribing = true;
    try {
      this._unsub = await this._hass.connection.subscribeMessage(
        (data) => {
          this._tasks = data.tasks;
          this._retention = data.retention_days;
          this._allowed = data.persons || [];
          this._personSig = "";
          this._renderPersons();
          this._renderList();
        },
        { type: "task_board/subscribe" }
      );
    } catch (e) {
      console.error("Task Board: Abo fehlgeschlagen", e);
    } finally {
      this._subscribing = false;
    }
  }

  _call(msg) {
    return this._hass.callWS(msg).catch((e) => console.error("Task Board:", e));
  }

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

  _avatar(state) {
    const name = state.attributes.friendly_name || state.entity_id;
    const pic = state.attributes.entity_picture;
    return pic
      ? h("img", { class: "av", src: pic, alt: "" })
      : h("span", { class: "av", text: name.slice(0, 1).toUpperCase() });
  }

  _build() {
    const root = this.shadowRoot;
    root.replaceChildren(h("style", { textContent: STYLE }));

    this._title = h("input", { type: "text", placeholder: "Neue Aufgabe", "aria-label": "Titel", maxLength: 200 });
    this._date = h("input", { type: "date", value: tomorrow(), "aria-label": "Fällig am" });
    this._chips = h("div", { class: "row" });
    this._submit = h("button", { class: "primary", type: "submit", text: "Hinzufügen" });
    this._cancel = h("button", { type: "button", text: "Abbrechen", hidden: true, onclick: () => this._resetForm() });
    this._listEl = h("div");

    const form = h(
      "form",
      { onsubmit: (e) => { e.preventDefault(); this._save(); } },
      h("div", { class: "row" }, this._title, this._date),
      this._chips,
      h("div", { class: "row" }, this._submit, this._cancel)
    );

    root.append(h("ha-card", {}, this._config.title ? h("div", { class: "head", text: this._config.title }) : null, form, this._listEl));
    this._personSig = "";
    this._renderPersons();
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
            type: "button",
            class: "chip",
            "aria-pressed": String(this._selected.has(p.entity_id)),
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

  _resetForm() {
    this._editing = null;
    this._title.value = "";
    this._date.value = tomorrow();
    this._selected.clear();
    this._submit.textContent = "Hinzufügen";
    this._cancel.hidden = true;
    this._personSig = "";
    this._renderPersons();
  }

  _edit(task) {
    this._editing = task.id;
    this._title.value = task.title;
    this._date.value = task.due ? task.due.slice(0, 10) : "";
    this._selected = new Set(task.assignees);
    this._submit.textContent = "Speichern";
    this._cancel.hidden = false;
    this._personSig = "";
    this._renderPersons();
    this._title.focus();
  }

  async _save() {
    const title = this._title.value.trim();
    if (!title) return this._title.focus();
    const payload = { title, due: this._date.value || null, assignees: [...this._selected] };
    if (this._editing) await this._call({ type: "task_board/update", task_id: this._editing, ...payload });
    else await this._call({ type: "task_board/add", ...payload });
    this._resetForm();
  }

  _dueLabel(task) {
    if (!task.due) return null;
    const diff = Math.round((parseDay(task.due) - today()) / DAY);
    const lang = this._hass?.locale?.language || "de";
    const date = parseDay(task.due).toLocaleDateString(lang, { weekday: "short", day: "2-digit", month: "2-digit" });
    if (diff < 0) return { text: `Überfällig seit ${plural(-diff, "Tag", "Tagen")} (${date})`, cls: "late" };
    if (diff === 0) return { text: "Heute fällig", cls: "soon" };
    if (diff === 1) return { text: `Morgen fällig (${date})`, cls: "soon" };
    return { text: `In ${diff} Tagen (${date})`, cls: "" };
  }

  _removalLabel(task) {
    const left = new Date(task.done_at).getTime() + this._retention * DAY - Date.now();
    const days = Math.ceil(left / DAY);
    return days <= 1 ? "Wird heute entfernt" : `Wird in ${days} Tagen entfernt`;
  }

  _row(task) {
    const states = task.assignees.map((id) => this._hass?.states[id]).filter(Boolean);
    const due = !task.done && this._dueLabel(task);
    const meta = [];
    if (task.done) meta.push(h("span", { text: this._removalLabel(task) }));
    else if (due) meta.push(h("span", { class: `due ${due.cls}`, text: due.text }));
    for (const s of states)
      meta.push(h("span", { class: "chip", style: "padding-right:8px" }, this._avatar(s), s.attributes.friendly_name || s.entity_id));

    return h(
      "div",
      { class: `task${task.done ? " done" : ""}` },
      h("input", {
        type: "checkbox",
        checked: task.done,
        "aria-label": `„${task.title}“ als ${task.done ? "offen" : "erledigt"} markieren`,
        onchange: (e) => this._call({ type: "task_board/set_done", task_id: task.id, done: e.target.checked }),
      }),
      h("div", { class: "body" }, h("div", { class: "title", text: task.title }), meta.length ? h("div", { class: "meta" }, meta) : null),
      h(
        "div",
        { class: "tools" },
        task.done ? null : h("button", { type: "button", title: "Bearbeiten", "aria-label": "Bearbeiten", text: "✎", onclick: () => this._edit(task) }),
        h("button", { type: "button", title: "Löschen", "aria-label": "Löschen", text: "✕", onclick: () => this._call({ type: "task_board/delete", task_id: task.id }) })
      )
    );
  }

  _renderList() {
    if (!this._listEl) return;
    const byDue = (a, b) => (a.due || "9999").localeCompare(b.due || "9999") || a.created.localeCompare(b.created);
    const open = this._tasks.filter((t) => !t.done).sort(byDue);
    const done = this._tasks.filter((t) => t.done).sort((a, b) => b.done_at.localeCompare(a.done_at));

    const children = [
      ...(open.length ? open.map((t) => this._row(t)) : [h("div", { class: "empty", text: "Nichts zu tun." })]),
      done.length ? h("div", { class: "divider", text: "Erledigt" }) : null,
      ...done.map((t) => this._row(t)),
    ].filter(Boolean);
    this._listEl.replaceChildren(...children);
  }
}

customElements.define("task-board-card", TaskBoardCard);
window.customCards = window.customCards || [];
window.customCards.push({
  type: "task-board-card",
  name: "Task Board",
  description: "Aufgabenliste mit Fälligkeit, Personen und Erinnerungen",
});
