# Entities, services and events

[← Back to the README](https://github.com/Teejay39/Task-Board/blob/main/README.md)

## Sensors

| Sensor | State |
| --- | --- |
| Open tasks | Number of open tasks |
| Overdue tasks | Number of open tasks whose due date has passed |
| Open tasks (Person) | One sensor per person |
| Completed (7 days) | Tasks completed in the last 7 days, in total and per person. Attributes `last_30_days` and `last_365_days` |

The sensors for open and overdue tasks list up to 20 tasks in the `tasks` attribute.

## Services and events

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

To-do list and calendar entities are described in [Using Task Board](https://github.com/Teejay39/Task-Board/blob/main/docs/usage.md#to-do-list-and-calendar).
