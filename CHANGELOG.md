# Changelog

## 0.3.1

- **Fixed:** Version 0.3.0 was published with an incomplete set of files. This release contains the complete 0.3.0 changes, so every feature listed under 0.3.0 now works as described.
- **Changed:** Notifications have a new look. Emoji in the title, a short friendly line, and details such as date with weekday, time, the other people on the task and the repeat interval.
- **Changed:** On phones with the Companion app, Task Board notifications are grouped, use their own notification channel (Android) and the integration's green accent colour.

## 0.3.0

- **New:** English and German. Language is a setting of the integration (automatic, Deutsch, English) and applies to the card and to notifications.
- **New:** Repeating tasks (daily, weekly, every 2 weeks, monthly). Completing a task creates the next one automatically.
- **New:** Sensors for open and overdue tasks, in total and per person.
- **New:** "Only mine" toggle in the card (needs a `person` linked to the logged-in user).
- **New:** Notification when a task is assigned to you, and when someone else completes a task you created.
- **New:** Optional second reminder on the due date and optional daily reminder for overdue tasks.
- **New:** Quick date buttons (Today / Tomorrow / In 1 week), optional time, undo after deleting.
- **New:** Preset date for new tasks is a setting (none, today, tomorrow, in 3 days, in 1 week).
- **New:** Pick the notification service from a list instead of typing it.
- **New:** Visual card editor, logo and icon (shown by Home Assistant 2026.3 and newer).
- **New:** GitHub workflow that runs Hassfest and the HACS validation.
- **Changed:** Changing the settings reloads the integration, so new persons get their sensors right away.

## 0.2.0

- People to choose from can be set in the integration settings.
- Date is pre-filled with tomorrow.
- Fixed "null" showing below the task list.

## 0.1.0

- First version.
