# Task Board

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="custom_components/task_board/brand/dark_logo.png">
  <img alt="Task Board" src="custom_components/task_board/brand/logo.png">
</picture>

A task list card for your Home Assistant dashboard. Add tasks with a due date, assign them to people,
tick them off, repeat them, and get a push notification before they are due.
The card and the notifications are available in **English and German**, and more languages can be added with a single file.

<p align="center"><img src="docs/images/designs.gif" alt="The designs of the Task Board card: Classic and Modern" width="400"></p>

<sub>All pictures show invented sample data.</sub>

## Features

- Tasks with due date and time, **people**, notes, priority and category, in **several lists** (Household, Garden, ...)
- **Quick entry:** `Laundry tomorrow 18:00 @Anna #Household !`
- **Repeating tasks** at any interval, by fixed schedule or counted from completion, optionally **in turns**
- **Reminders** as push notifications before a task is due and while it is overdue, with **Done** and **Remind tomorrow** buttons (Android)
- Notification when a task is assigned to you, and when someone else completes your task
- **Statistics:** who completed how much
- Also a **to-do list**, a **calendar** and **sensors** in Home Assistant, for voice assistants and automations
- Two **designs**, a read-only **mini display** and a visual card editor
- **Only mine** switch, filter by person, undo after deleting, usable with keyboard and screen reader
- All data stays in Home Assistant and survives restarts

More in [Using Task Board](https://github.com/Teejay39/Task-Board/blob/main/docs/usage.md) and [Cards](https://github.com/Teejay39/Task-Board/blob/main/docs/cards.md).

## Installation

### Marketplace

From Home Assistant 2026.11, Task Board is available in the [Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?owner=Teejay39&repository=Task-Board&category=integration).

Use this button to go directly to the repository in the Marketplace:

[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=Teejay39&repository=Task-Board&category=integration)

*or*

1. Go to **Settings → Marketplace**
2. Search for **Task Board**
3. Open it and select **Install**
4. Restart Home Assistant

On versions before 2026.11, search for **Task Board** in HACS instead.

### Manual

1. Copy `custom_components/task_board` to `/config/custom_components/task_board`
2. Restart Home Assistant

## Setup

1. **Settings → Devices & services → Add integration → Task Board** and choose language and card design
2. Edit your dashboard → **Add card → Task Board**. All options are in the visual editor.

The card loads itself, no dashboard resource needs to be added. After an update, open pages (for example a wall tablet) show **New version available** with a **Reload** button on every card, including the mini display. One tap reloads the page and updates all cards.

## Design

Click an image to see it large. Choose the design in the settings, or for a single card with `design:` in the card editor.

### Classic

The default: a compact list with the form at the top, grouped by due date.

<p align="center"><a href="https://github.com/Teejay39/Task-Board/blob/main/docs/images/card-classic.png"><img src="docs/images/card-classic.png" alt="The Classic design" width="260"></a></p>

### Modern

Every task is a tile with a grey circle to tick it off and a coloured edge (red overdue, orange today or tomorrow, green later, grey without a date). The top shows the state ("All in order", "2 due soon", "1 overdue"), **+ New task** and **Only mine** sit at the top, and the form opens right below them. A wide card shows two columns.

<p align="center"><a href="https://github.com/Teejay39/Task-Board/blob/main/docs/images/card-modern.png"><img src="docs/images/card-modern.png" alt="The Modern design" width="260"></a>
<a href="https://github.com/Teejay39/Task-Board/blob/main/docs/images/card-modern-wide.png"><img src="docs/images/card-modern-wide.png" alt="The Modern design on a wide card" width="520"></a></p>

## Card options

The most used options of `custom:task-board-card`. All of them are in the visual editor.

| Option | Default | Meaning |
| --- | --- | --- |
| `title` | Tasks / Aufgaben | Heading of the card. `""` hides it |
| `list` | all lists | Show only this list (name or ID) |
| `design` | `auto` | `auto` (as in the settings), `classic` or `modern` |
| `group_by` | `date` | `date`, `person`, `category`, `list` or `none` |
| `language` | `auto` | `auto`, `de`, `en` or any language that has a file |

All options, YAML examples and the mini display are described in [Cards](https://github.com/Teejay39/Task-Board/blob/main/docs/cards.md).

## Settings

**Settings → Devices & services → Task Board → Configure** opens a menu with four categories. **OK** saves a category and brings you back to the menu, **Done** closes it.

### General

| Setting | Default | Meaning |
| --- | --- | --- |
| Language | Automatic | Card and notifications: automatic (same as Home Assistant), Deutsch or English |
| Card design | Classic | **Classic** is the list you know, **Modern** shows every task as a tile, see [Design](#design). Applies to the card and the mini display |

### Notifications

| Setting | Default | Meaning |
| --- | --- | --- |
| Reminder time | 09:00 | Time of day the reminders are sent |
| Remind … days before due date | 1 | `0` = on the due date itself |
| Additional reminder on the due date | off | Second reminder on the day itself |
| Remind daily while overdue | off | One reminder per day for overdue tasks |
| Notify when assigned | on | The person gets a message when a task is assigned to them |
| Notify creator when completed | on | The creator gets a message when someone else completes the task |
| Phone of each person | none | Pick the person's phone from the list, or type your own service |

### Tasks

| Setting | Default | Meaning |
| --- | --- | --- |
| Preset date for new tasks | Tomorrow | None, today, tomorrow, in 3 days or in 1 week |
| Remove completed tasks after … days | 3 | Completed tasks disappear after this many days |

### Lists and people

| Setting | Default | Meaning |
| --- | --- | --- |
| Lists | none | Additional lists next to "General", for example Household or Garden. Type a name and press Enter |
| People to choose from | all | Which `person` entities can be assigned (e.g. hide a car) |

Notifications that tell you who did something need your login to be linked to a person
(Settings → People → the person → allow login).

## More

- [Using Task Board](https://github.com/Teejay39/Task-Board/blob/main/docs/usage.md): quick entry, lists, repeating tasks and turns, to-do list and calendar, notification buttons, troubleshooting
- [Cards](https://github.com/Teejay39/Task-Board/blob/main/docs/cards.md): all card options, the mini display, wide cards
- [Entities, services and events](https://github.com/Teejay39/Task-Board/blob/main/docs/reference.md): sensors and automations

## Contributing

See [CONTRIBUTING](https://github.com/Teejay39/Task-Board/blob/main/CONTRIBUTING.md). Translations, ideas and bug reports are welcome.

## License

[MIT](https://github.com/Teejay39/Task-Board/blob/main/LICENSE)

---

*This integration was built with the help of [Claude](https://claude.ai) by Anthropic.*
