# Task Board

![Task Board](custom_components/task_board/brand/logo.png)

A task list card for your Home Assistant dashboard. Add tasks with a due date, assign them to people,
tick them off, repeat them, and get a push notification before they are due.
The card and the notifications are available in **English and German**.

## Features

- Tasks with title, due date (optional time) and one or more people (your `person` entities)
- Quick date buttons (Today, Tomorrow, In 1 week) and a configurable preset date
- **Repeating tasks:** daily, weekly, every 2 weeks or monthly. Completing a task creates the next one.
- Tick a task to move it, greyed out, below a divider. It is removed automatically after **3 days** (configurable)
- **Reminders** for the assigned people, **1 day before** the due date (configurable), optionally also on the due date
  and daily while a task is overdue
- Notification when a task is **assigned to you**, and when someone else **completes a task you created**
- **Only mine** toggle in the card
- **Undo** after deleting a task
- **Sensors** for open and overdue tasks, in total and per person
- Visual card editor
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
2. Edit your dashboard → **Add card → Task Board**, or in YAML:

```yaml
type: custom:task-board-card
title: Household        # optional, leave empty for no heading
persons:                # optional, overrides the setting of the integration
  - person.anna
  - person.ben
language: auto          # optional: auto, de or en (overrides the setting of the integration)
```

The card loads itself, no dashboard resource needs to be added.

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

## Sensors

| Sensor | State |
| --- | --- |
| Open tasks | Number of open tasks |
| Overdue tasks | Number of open tasks whose due date has passed |
| Open tasks (Person) | One sensor per person |

Each sensor lists up to 20 tasks in the `tasks` attribute.

## Automations

- Service `task_board.add_task` creates a task (`title`, `due`, `assignees`, `repeat_unit`, `repeat_every`).
- Every reminder also fires the event `task_board_reminder` with `task_id`, `title`, `due`, `assignees` and `kind` (`reminder` or `overdue`).

```yaml
service: task_board.add_task
data:
  title: Take out the trash
  due: "2026-12-20"
  assignees:
    - person.anna
  repeat_unit: week
  repeat_every: 1
```

## Logo

The icon and logo are shipped inside the integration (`brand/` folder). Home Assistant shows them from version 2026.3 on.

## License

MIT
