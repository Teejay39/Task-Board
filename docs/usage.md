# Using Task Board

[← Back to the README](https://github.com/Teejay39/Task-Board/blob/main/README.md)

## Quick entry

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

## Several lists

By default there is one list, "General". Create more lists right in the card by typing a new name into the list field,
or under **Settings → Devices & services → Task Board → Configure → Lists and people** (type a name, press Enter). Removing a list works there too.

- Every card shows **all lists** unless you set `list: Household` (name or ID). Then it only shows that list, and new tasks go there.
- Without `list`, the form has a **list field**: start typing to pick a list, or type a new name and the list is created when you save (a note shows "New list ... will be created").
- A card with `list: Garden` for a list that does not exist yet shows an empty board and creates the list with its first task.
- **Icons:** start a name with an emoji, for example `🏠 Household`, and it is used as the list's icon. Lists without one show 📂. `list: Household` also finds `🏠 Household`.
- Tasks show a chip with the icon and name of their list, and `group_by: list` groups by list.
- Every list gets its own **to-do list** entity, for example `todo.task_board_household`.
- Existing tasks stay in "General". If you remove a list, its tasks move back to "General" (they come back if you add the list again with the same name).
- To rename a list, use **Configure → Rename a list**. Tasks, the to-do list entity and cards keep working, also with `list:` set to the original name. (Removing a name and typing a new one under **Lists and people** creates a new list instead.)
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

## Troubleshooting

**The card looks old after an update.** Restart Home Assistant after updating in the Marketplace. Open dashboards then show **New version available**
on every card; tap **Reload**. If a card still looks old, reload the page with `Ctrl+Shift+R`
(in the mobile app: *Settings → Companion app → Debugging → Reset frontend cache*).
