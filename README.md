# Task Board

![Task Board](custom_components/task_board/brand/logo.png)

A task list card for your Home Assistant dashboard. Add tasks with a due date, assign them to people,
tick them off, repeat them, and get a push notification before they are due.
The card and the notifications are available in **English and German**.

## Features

- Tasks with title, due date (optional time), people (your `person` entities), notes, priority and category
- **Compact card:** the form is collapsed by default, the list is grouped by due date
- **Quick entry:** `Laundry tomorrow 18:00 @Julia #Household !`
- **Repeating tasks:** daily, weekly, every 2 weeks or monthly. Completing a task creates the next one.
- Tick a task to move it, greyed out, below a divider. It is removed automatically after **3 days** (configurable)
- **Reminders** for the assigned people, **1 day before** the due date (configurable), optionally also on the due date
  and daily while a task is overdue
- Notification when a task is **assigned to you**, and when someone else **completes a task you created**
- **Buttons in the notification:** Done and Remind tomorrow (Android)
- **Only mine** toggle and filter by person
- **Undo** after deleting a task
- **Sensors** for open and overdue tasks, in total and per person
- **Visual card editor** with many options, so everyone can set the card up the way they like it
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
| `language` | `auto` | `auto`, `de` or `en`. Overrides the setting of the integration |
| `persons` | all | People to choose from. Overrides the setting of the integration |
| `group_by` | `date` | `date`, `person`, `category` or `none` |
| `person_display` | `both` | People in the list: `both` (picture and name), `avatar` or `name` |
| `picker_display` | `both` | People in the form, same values |
| `density` | `comfortable` | `comfortable` or `compact` |
| `details` | all | Any of `due`, `repeat`, `persons`, `category`, `notes` |
| `show_completed` | `true` | Show completed tasks below the divider |
| `show_counter` | `false` | Show the number of open tasks |
| `show_person_filter` | `false` | Row of people to filter the list |
| `show_mine_button` | `true` | "Only mine" switch (needs a person linked to your login) |
| `form_style` | `collapsed` | `collapsed` (title only, arrow opens the rest) or `expanded` |
| `form_fields` | all | Any of `date`, `time`, `repeat`, `quick_dates`, `persons`, `priority`, `category`, `notes`. An empty list leaves only the title |
| `quick_add` | `true` | Recognise dates, people and more in the title |

### Quick entry

Type everything into the title field and press Enter:

| Write | Result |
| --- | --- |
| `tomorrow`, `today`, `monday`, `24.12.` at the **end** | Due date (also `morgen`, `heute`, `montag`, ...) |
| `18:00` or `at 18:00` at the end | Time |
| `@Julia` | Assigns Julia |
| `#Household` | Category |
| `!` | High priority |

A line below the field shows what was recognised. A title like `Heute Abend kochen` stays as it is,
because dates are only recognised at the end.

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
| People to choose from | all | Which `person` entities can be assigned (e.g. hide a car) |
| Notification service per person | none | Second step: pick the person's phone from the list, or type your own service |

Notifications that tell you who did something need your login to be linked to a person
(Settings → People → the person → allow login).

## Notification buttons

Reminders, new tasks and overdue messages sent to a phone with the Companion app carry two buttons:
**Done** completes the task, **Remind tomorrow** repeats the reminder tomorrow at the reminder time.
The buttons are shown by the Android Companion app. Other notification services (for example Telegram) get the text only.

## Sensors

| Sensor | State |
| --- | --- |
| Open tasks | Number of open tasks |
| Overdue tasks | Number of open tasks whose due date has passed |
| Open tasks (Person) | One sensor per person |

Each sensor lists up to 20 tasks in the `tasks` attribute.

## Automations

- Service `task_board.add_task` creates a task (`title`, `due`, `assignees`, `repeat_unit`, `repeat_every`, `notes`, `priority`, `category`).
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

## License

MIT

---

*This integration was built with the help of [Claude](https://claude.ai) by Anthropic.*
