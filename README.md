# Task Board

![Task Board](custom_components/task_board/brand/logo.png)

A task list card for your Home Assistant dashboard. Add tasks with a due date, assign them to people,
tick them off, repeat them, and get a push notification before they are due.
The card and the notifications are available in **English and German**, and more languages can be added with a single file
(see [CONTRIBUTING](CONTRIBUTING.md)).

<p align="center">
  <img src="docs/images/card-light.png" alt="Task Board card in a light theme" width="360">
  <img src="docs/images/card-dark.png" alt="Task Board card in a dark theme" width="360">
</p>

<sub>The screenshots show the card with sample data.</sub>

## Features

- Tasks with title, due date (optional time), people (your `person` entities), notes, priority and category
- **Several lists:** Household, Garden, Shopping, ... Each card shows one list (or all), and each list is its own to-do list
- **Compact card:** the form is collapsed by default, the list is grouped by due date
- **Quick entry:** `Laundry tomorrow 18:00 @Anna #Household !`
- **Repeating tasks:** daily, weekly, every 2 weeks, monthly, yearly or **any interval** ("every 3 days"). Completing a task creates the next one. The next date can follow a fixed schedule or be counted **from the day you complete the task** ("3 days after completion")
- **In turns:** a repeating task passes to the next person every round (trash, dishes, ...) and tells them it's their turn
- **Statistics:** who completed how much in the last 7 days, 30 days or 12 months, in the card and as sensors
- **To-do list and calendar:** all tasks also appear as a Home Assistant to-do list and calendar
  (voice assistants, other to-do cards, calendar card)
- Tick a task to move it, greyed out, below a divider. It is removed automatically after **3 days** (configurable)
- **Reminders** for the assigned people, **1 day before** the due date (configurable), optionally also on the due date
  and daily while a task is overdue
- Notification when a task is **assigned to you**, and when someone else **completes a task you created**
- **Buttons in reminders:** Done and Remind tomorrow (Android); the "assigned to you" message has no buttons
- **Mini display:** a second, tiny read-only card with the number of open and overdue tasks and the next ones due
- **Only mine** toggle and filter by person
- **Undo** after deleting a task
- **Sensors** for open and overdue tasks, in total and per person
- **Visual card editor** with many options, so everyone can set the card up the way they like it
- **Accessible:** usable with keyboard and screen reader, with headings, lists and descriptive labels
- **Translatable:** the card's texts are plain JSON files, so new languages need no code
- Tasks are stored inside Home Assistant and survive restarts

## Installation

### HACS (custom repository)

1. HACS → three dots (top right) → **Custom repositories**
2. Add `https://github.com/Teejay39/Task-Board` with category **Integration**
3. Install **Task Board** and restart Home Assistant

### Manual

1. Copy `custom_components/task_board` to `/config/custom_components/task_board`
2. Restart Home Assistant

## Setup

1. **Settings → Devices & services → Add integration → Task Board**
2. Edit your dashboard → **Add card → Task Board**. All options are in the visual editor.

The card loads itself, no dashboard resource needs to be added.

## Card options

Everything below can be set in the visual editor or in YAML.

```yaml
type: custom:task-board-card
title: Household          # leave empty ("") for no heading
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
| `language` | `auto` | `auto` or a language code (`de`, `en`, or any language that has a file, see [CONTRIBUTING](CONTRIBUTING.md)). Overrides the setting of the integration |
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

### Quick entry

Type everything into the title field and press Enter:

| Write | Result |
| --- | --- |
| `tomorrow`, `today`, `monday`, `24.12.` at the **end** | Due date (also `morgen`, `heute`, `montag`, ...) |
| `18:00` or `at 18:00` at the end | Time |
| `@Anna` | Assigns Anna |
| `#Household` | Category |
| `!` | High priority |

A line below the field shows what was recognised. A title like `Heute Abend kochen` stays as it is,
because dates are only recognised at the end.

## Screenshots

<p align="center">
  <img src="docs/images/form-expanded.png" alt="Expanded form with quick entry" width="300">
  <img src="docs/images/compact-avatars.png" alt="Compact card showing only pictures of people" width="300">
</p>

Left: the expanded form recognises date, time, person, category and priority while you type. Right: a compact card for one list that shows people as pictures only.

## Settings

**Settings → Devices & services → Task Board → Configure** (two steps)

| Setting | Default | Meaning |
| --- | --- | --- |
| Language | Automatic | Card and notifications: automatic (same as Home Assistant), Deutsch or English |
| Remove completed tasks after … days | 3 | Completed tasks disappear after this many days |
| Preset date for new tasks | Tomorrow | None, today, tomorrow, in 3 days or in 1 week |
| Remind … days before due date | 1 | `0` = on the due date itself |
| Reminder time | 09:00 | Time of day the reminders are sent |
| Additional reminder on the due date | off | Second reminder on the day itself |
| Remind daily while overdue | off | One reminder per day for overdue tasks |
| Notify when assigned | on | The person gets a message when a task is assigned to them |
| Notify creator when completed | on | The creator gets a message when someone else completes the task |
| Lists | none | Additional lists next to "General", for example Household or Garden. Type a name and press Enter |
| People to choose from | all | Which `person` entities can be assigned (e.g. hide a car) |
| Notification service per person | none | Second step: pick the person's phone from the list, or type your own service |

Notifications that tell you who did something need your login to be linked to a person
(Settings → People → the person → allow login).

## Several lists

By default there is one list, "General". Create more lists right in the card by typing a new name into the list field,
or under **Settings → Devices & services → Task Board → Configure** (type a name, press Enter). Removing a list works there too.

- Every card shows **all lists** unless you set `list: Household` (name or ID). Then it only shows that list, and new tasks go there.
- Without `list`, the form has a **list field**: start typing to pick a list, or type a new name and the list is created when you save (a note shows "New list ... will be created").
- A card with `list: Garden` for a list that does not exist yet shows an empty board and creates the list with its first task.
- Tasks show a 📂 chip, and `group_by: list` groups by list.
- Every list gets its own **to-do list** entity, for example `todo.task_board_household`.
- Existing tasks stay in "General". If you remove a list, its tasks move back to "General" (they come back if you add the list again with the same name).
- Renaming a list creates a new list. Move its tasks over by editing them in the card.
- Creating a list reloads the integration for a moment, because every list gets its own to-do list entity.

## Repeating tasks

Choose **Repeat** in the form. Besides the presets there is **Custom interval …**: enter a number and a unit (days, weeks, months, years), for example every 3 days.

Below it you decide how the next date is counted:

- **Fixed schedule (from due date)**, the default: the next date follows the due date. A task due every Monday stays on Mondays, even if you complete it on Wednesday. The next date is never in the past.
- **Count from completion:** the next date is counted from the day you tick the task. "Change the filter every 3 days from completion" means 3 days after you really did it, however late or early that was. Good for things like checking a level or entering the mileage.

In `task_board.add_task` use `repeat_from: due` or `repeat_from: done`. Existing repeating tasks keep working as before (fixed schedule).

## Doing tasks in turns

Choose a repeat interval, select **two or more people** and tick **In turns**. Only one person is responsible at a time.
When they complete the task, the next one is created for the next person in the list, who gets a "your turn" message.
The 🔄 symbol next to a task shows the order when you hover over it. When you edit the task, the order is the order in which
the people were selected. The same works from automations with `rotate: true` (the `assignees` are the order).

## To-do list and calendar

Task Board adds two entities:

- **To-do list** `todo.task_board_tasks` (one per list): title, due date (with or without time), description (= notes) and done state.
  Adding or ticking items there works the same as in the card, including repeating tasks. Handy for voice assistants:
  "Add milk to the Task Board list".
- **Calendar** `calendar.task_board_tasks`: open tasks with a due date as all-day events, or as 30 minute events if they have a time.
  Read-only, add tasks through the card or the to-do list.

The entity IDs depend on your language (for example `todo.task_board_tasks` in English); check **Settings → Devices & services → Task Board**.

## Notification buttons

Reminders and overdue messages sent to a phone with the Companion app carry two buttons:
**Done** completes the task, **Remind tomorrow** repeats the reminder tomorrow at the reminder time.
The buttons are shown by the Android Companion app. Other notification services (for example Telegram) get the text only.

The messages "a task was assigned to you" and "it's your turn" are information only and have no buttons.

## Mini display

`custom:task-board-badge` is a second, tiny card. It shows the numbers (for example **3 open, 1 overdue**) and the next tasks with their due date, and has nothing
to set or tick, so it fits next to other tiles or in a header. Add it with **Add card**, search for `mini` or `Task Board` (it is listed as **Task Board mini display** / **Task Board Mini-Anzeige**) and set it up in the visual editor. If it is not listed, reload the page once (`Ctrl+Shift+R`); you can always add it by hand with `type: custom:task-board-badge`.

<p align="center"><img src="docs/images/badge.png" alt="Four mini displays: next tasks of all lists, only mine, one list, and numbers only" width="380"></p>

```yaml
type: custom:task-board-badge
person: me          # only the tasks of the logged-in person
list: Household     # optional, empty = all lists
```

| Option | Default | Description |
|---|---|---|
| `title` | "Tasks" (or "My tasks" with `person: me`) | Small label above the numbers. `""` hides it |
| `list` | all lists | Count only one list (id or name) |
| `person` | everyone | `me` (the person linked to your login) or a person entity such as `person.anna`. Without a linked person, `me` counts everyone |
| `show` | `both` | `both` (open and overdue), `open` or `overdue` |
| `days` | `0` | Only show tasks due within the next N days (plus everything overdue), for example `30`. `0` means no limit. The numbers follow the same window, and if nothing is due in it the display says "Nothing in the next 30 days" |
| `show_undated` | `true` | With `days` set: still show tasks without a due date. Turn off to hide them |
| `items` | `3` | How many of the next tasks to list below the numbers (0 to 10). `0` shows only the numbers. The list is sorted by due date, tasks without a date come last |
| `show_persons` | `true` | Show the assigned people (as pictures) next to each task |
| `hide_when_empty` | `false` | Hide the display completely when there is nothing to do (nothing open, or with `show: overdue` nothing overdue). It shows up again by itself, and stays visible while you edit the dashboard |
| `icon` | `mdi:clipboard-check-outline` | Any icon |
| `tap_action` | none | Optional, for example `action: navigate` to the page with the big card. Without it the display cannot be tapped |
| `language` | `auto` | Language of the texts |

The icon turns red when something is overdue. The display updates by itself.

## Sensors

| Sensor | State |
| --- | --- |
| Open tasks | Number of open tasks |
| Overdue tasks | Number of open tasks whose due date has passed |
| Open tasks (Person) | One sensor per person |
| Completed (7 days) | Tasks completed in the last 7 days, in total and per person. Attributes `last_30_days` and `last_365_days` |

The sensors for open and overdue tasks list up to 20 tasks in the `tasks` attribute.

## Automations

- Service `task_board.add_task` creates a task (`title`, `due`, `assignees`, `repeat_unit`, `repeat_every`, `repeat_from`, `notes`, `priority`, `category`, `rotate`, `list`).
- Service `task_board.complete_task` completes a task by `task_id` or by `title`.
- Every reminder also fires the event `task_board_reminder` with `task_id`, `title`, `due`, `assignees` and `kind` (`reminder`, `overdue` or `snooze`).

```yaml
service: task_board.add_task
data:
  title: Take out the trash
  due: "2026-12-20"
  assignees:
    - person.anna
  repeat_unit: week
  repeat_every: 1
  priority: high
  category: Household
```

## Troubleshooting

**The card looks old after an update.** Restart Home Assistant after updating in HACS. Open dashboards then reload by themselves, as soon as
nobody is typing or editing. Only if that did not help, a notice with a **Reload** button appears at the top of the card. If the card still looks old, reload the page with `Ctrl+Shift+R`
(in the mobile app: *Settings → Companion app → Debugging → Reset frontend cache*).

## License

MIT

---

*This integration was built with the help of [Claude](https://claude.ai) by Anthropic.*
