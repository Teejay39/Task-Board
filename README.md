# Task Board

A task list card for your Home Assistant dashboard. Add tasks with a due date, assign them to people,
tick them off, and get a push notification before they are due.

> The card's interface text is currently in German.

## Features

- Add tasks with a title, due date and one or more people (your `person` entities)
- Tick a task to move it, greyed out, below a divider labelled "Erledigt"
- Completed tasks are removed automatically after **3 days** (configurable)
- Reminder for the assigned people **1 day before** the due date (configurable)
- Overdue tasks are highlighted in red, tasks due today or tomorrow in orange
- Edit and delete tasks directly in the card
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
persons:                # optional, default: all person.* entities
  - person.anna
  - person.ben
```

The card loads itself, no dashboard resource needs to be added.

## Settings

**Settings → Devices & services → Task Board → Configure**

| Setting | Default | Meaning |
| --- | --- | --- |
| Remove completed tasks after … days | 3 | Completed tasks disappear after this many days |
| Remind … days before due date | 1 | `0` = on the due date itself |
| Reminder time | 09:00 | Time of day the reminder is sent |
| Notify service per person | – | e.g. `notify.mobile_app_pixel_8`; leave empty for no reminder |

## Automations

- Service `task_board.add_task` creates a task (`title`, `due`, `assignees`).
- Every reminder also fires the event `task_board_reminder` with `task_id`, `title`, `due` and `assignees`.

```yaml
service: task_board.add_task
data:
  title: Take out the trash
  due: "2026-12-20"
  assignees:
    - person.anna
```

## License

MIT
