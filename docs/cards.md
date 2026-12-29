# Cards

[← Back to the README](https://github.com/Teejay39/Task-Board/blob/main/README.md)

## Task Board card

Everything below can be set in the visual editor or in YAML.

```yaml
type: custom:task-board-card
title: Household          # leave empty ("") for no heading
design: auto              # auto = as in the settings, classic or modern
group_by: date            # date, person, category or none
person_display: avatar    # both, avatar or name (people in the list)
density: compact          # comfortable or compact
details: [due, persons]   # what each task shows
form_style: collapsed     # collapsed or expanded
form_fields: [date, persons]
show_person_filter: true
```

| Option | Default | Meaning |
| --- | --- | --- |
| `title` | Tasks / Aufgaben | Heading of the card. `""` hides it |
| `language` | `auto` | `auto` or a language code (`de`, `en`, or any language that has a file, see [CONTRIBUTING](https://github.com/Teejay39/Task-Board/blob/main/CONTRIBUTING.md)). Overrides the setting of the integration |
| `design` | `auto` | `auto` (as in the settings), `classic` or `modern` |
| `list` | all lists | Show only this list (name or ID). New tasks of the card go into this list |
| `persons` | all | People to choose from. Overrides the setting of the integration |
| `group_by` | `date` | `date`, `person`, `category`, `list` or `none` |
| `person_display` | `both` | People in the list: `both` (picture and name), `avatar` or `name` |
| `picker_display` | `both` | People in the form, same values |
| `density` | `comfortable` | `comfortable` or `compact` |
| `details` | all | Any of `due`, `repeat`, `persons`, `category`, `notes`, `list` |
| `show_completed` | `true` | Show completed tasks below the divider |
| `show_counter` | `false` | Show the number of open tasks |
| `show_person_filter` | `false` | Row of people to filter the list |
| `show_mine_button` | `true` | "Only mine" switch (needs a person linked to your login) |
| `form_style` | `collapsed` | `collapsed` (title only, arrow opens the rest) or `expanded` |
| `form_fields` | all except `category` | Any of `date`, `time`, `repeat`, `rotate`, `quick_dates`, `persons`, `priority`, `category`, `list`, `notes`. An empty list leaves only the title. Add `category` to show the category field (a sub-level below the list, suggesting the categories of the chosen list). `#Category` in the quick entry always works |
| `quick_add` | `true` | Recognise dates, people and more in the title |
| `show_stats` | `false` | Show who completed how much below the list |
| `stats_period` | `week` | Period of the statistics: `week` (7 days), `month` (30 days) or `year` (12 months) |

## Wide cards

With the *Modern* design a wide card (about 700 px and more, for example the panel view) shows the tasks in two columns.

<p align="center"><img src="images/card-modern-wide.png" alt="A wide card in the Modern design" width="720"></p>
<p align="center"><img src="images/card-classic-wide.png" alt="A wide card in the Classic design" width="720"></p>

## Form and compact card

<p align="center">
  <img src="images/form-expanded.png" alt="Expanded form with quick entry" width="300">
  <img src="images/compact-avatars.png" alt="Compact card showing only pictures of people" width="300">
</p>

Left: the expanded form recognises date, time, person, category and priority while you type. Right: a compact card for one list that shows people as pictures only.

## Mini display

`custom:task-board-badge` is a second, tiny card. It shows the numbers (for example **3 open, 1 overdue**) and the next tasks with their due date, and has nothing
to set or tick, so it fits next to other tiles or in a header. Add it with **Add card**, search for `mini` or `Task Board` (it is listed as **Task Board mini display** / **Task Board Mini-Anzeige**) and set it up in the visual editor. If it is not listed, reload the page once (`Ctrl+Shift+R`); you can always add it by hand with `type: custom:task-board-badge`.

<p align="center"><img src="images/badge.png" alt="Four mini displays: next tasks of all lists, only mine, one list, and numbers only" width="380"></p>

```yaml
type: custom:task-board-badge
person: me          # only the tasks of the logged-in person
list: Household     # optional, empty = all lists
```

| Option | Default | Description |
|---|---|---|
| `design` | `auto` | `auto` (as in the settings), `classic` or `modern` |
| `title` | "Tasks" (or "My tasks" with `person: me`) | Small label above the numbers. `""` hides it |
| `list` | all lists | Count only one list (id or name) |
| `person` | everyone | `me` (the person linked to your login) or a person entity such as `person.anna`. Without a linked person, `me` counts everyone |
| `show` | `both` | `both` (open and overdue), `open` or `overdue` |
| `days` | `0` | Only show tasks due within the next N days (plus everything overdue), for example `30`. `0` means no limit. The numbers follow the same window, and if nothing is due in it the display says "Nothing in the next 30 days" |
| `show_undated` | `true` | With `days` set: still show tasks without a due date. Turn off to hide them |
| `items` | `3` | How many of the next tasks to list below the numbers (0 to 10). `0` shows only the numbers. The list is sorted by due date, tasks without a date come last |
| `show_persons` | `true` | Show the assigned people (as pictures) next to each task |
| `hide_when_empty` | `false` | Hide the display completely when there is nothing to do (nothing open, or with `show: overdue` nothing overdue). It shows up again by itself, and stays visible while you edit the dashboard. It also appears after an update of the integration, to show the **Reload** button |
| `icon` | `mdi:clipboard-check-outline` | Any icon |
| `tap_action` | none | Optional, for example `action: navigate` to the page with the big card. Without it the display cannot be tapped |
| `language` | `auto` | Language of the texts |

The icon turns red when something is overdue. The tasks update by themselves. After an update of the integration it shows **New version available** with a **Reload** button, like the big card.

<p align="center"><img src="images/badge-designs.png" alt="The mini display in the Classic and the Modern design" width="420"></p>
