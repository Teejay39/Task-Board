# Changelog

## 0.12.0

- **New: your own list icons.** Put an emoji at the start of a list name, for example 🏠 Household, and it replaces the folder 📂 in the card, the card editor and the notifications. Lists without an emoji show 📂 everywhere, also in the drop-down, where only "General" had it before.
- **New: rename lists.** **Configure → Rename a list** changes the name and keeps its tasks, its to-do list and your cards. Before, a new name always meant a new, empty list.

## 0.11.4

- **Fixed:** Reminders for tasks that repeat yearly were never sent. They now arrive and say **Yearly** or **Every 2 years**.
- **Fixed:** A single task with broken data could stop the reminders for other tasks. Now only that one notification is skipped and written to the log.
- **Changed:** Open pages no longer reload by themselves after an update. Every card, including the mini display, shows **New version available** with a **Reload** button; one tap updates all cards. A mini display that is hidden because there is nothing to do appears for this notice. The button shows up from the next update on: pages still running 0.11.3 reload by themselves one last time.

## 0.11.3

- **Fixed:** On the phone, the card did not show your existing lists, so you had to type the name by hand. List is now a normal drop-down: tap it and pick. **New list …** opens a text field for a new name. Category works the same way.

## 0.11.2

- **Changed:** In the Modern design, **+ New task** and **Only mine** are now at the top of the card instead of the bottom, so you no longer have to scroll past all your tasks. The form for a new task opens right there. The Classic design is unchanged.

## 0.11.1

- **New: back to the menu.** After **OK** in a category you return to the settings menu and can open the next one, without opening the dialog again. Every category is saved right away. **Done** closes the dialog.

## 0.11.0

- **Changed: new settings menu, the same in all my integrations.** Task Board, Garage, Valve Watch and Lebensretter now share one structure. If you know one, you know them all. You find it under **Settings → Devices & services → Task Board → Configure**.
- **Changed:** The menu always starts with **General** and **Notifications**. After that come the categories only Task Board has: **Tasks**, **Lists and people**. Each category is saved on its own.
- **Changed:** Setting up the integration follows the same pattern everywhere: it only asks for what is needed, everything else can be changed later. All your existing settings are kept.
- **Changed:** The phone of each person is now set under **Notifications**, together with the reminders. An empty field means no notification.
- **New:** Language and card design can be chosen right when you add Task Board. Both are preset, so you can simply continue.

## 0.10.1

- **Fixed:** The cards sometimes showed "Configuration error" after opening a dashboard, until you reloaded the page. They now wait for Home Assistant to be ready before registering.
- **Fixed:** After a restart of Home Assistant, an open dashboard could stop updating (new tasks or a changed design only showed after reloading). The cards now reconnect by themselves.

## 0.10.0

- **New:** A second design, **Modern**: every task is a tile with a grey circle to tick it off and a coloured edge (red overdue, orange today or tomorrow, green later, grey without a date or done). The top shows the state ("All in order", "2 due soon", "1 overdue"), **New task** and **Only mine** sit at the bottom, and a wide card shows two tiles side by side. Grouping, filters, lists and statistics work as before.
- **New:** Choose the design under **Settings → Devices & services → Task Board → Configure**, or per card and mini display with `design:` (`auto`, `classic`, `modern`) in the visual editor. **Classic** stays the default and looks as before.
- **Fixed:** The first task you added to a brand-new list was lost: creating the list reloaded the integration before the task was saved.

## 0.9.8

- **Changed:** The notice "Task Board was updated. Please reload." and its **Reload** button are gone. The card notices an update in the background and reloads the page by itself, once per version, when nobody is typing, has the task form open or is editing the dashboard.
- **Changed:** The card now reads its version from the address it was loaded from, so it can no longer get out of sync with the integration.
- **Fixed:** If the card was also added by hand as a dashboard resource, it was loaded twice and caused an error in the browser log. The second copy is now ignored.

## 0.9.7

- **Fixed:** After an update you no longer have to reload the cards by hand. Home Assistant keeps its start page in the browser, and that page still pointed at the old card file. It now points at a small loader that is never cached and always fetches the current card. Dashboards that stay open, such as a wall tablet, reload by themselves once Home Assistant is back, but not while someone is typing, has a dialog open or is editing the dashboard. The **Reload** button only appears if that did not help. (The update to this version may need the button one last time, because the old card is still in the browser.)

## 0.9.6

- **Fixed:** A mini display with **Hide when there is nothing to do** could stay hidden although there were tasks again, until the page was reloaded. Home Assistant takes hidden cards out of the page, which also stopped their updates. The display now keeps listening while hidden and comes back as soon as there is something to do. It also no longer hides for a moment while the page is still loading.

## 0.9.5

- **New:** The mini display can hide itself when there is nothing to do. Turn on **Hide when there is nothing to do** in the editor (or `hide_when_empty: true`). It then disappears as long as it would say "All done ✓", "Nothing overdue ✓" or "Nothing in the next … days ✓", and comes back by itself as soon as there is a task again. While you edit the dashboard it stays visible so you can still find and change it. Off by default.

## 0.9.4

- **New:** When someone else completes a task, the people it is assigned to now get a push notification too ("✅ Done: Take out the trash · By Anna"), not only the creator. Whoever completed it gets nothing, and nobody gets it twice. If no person is known, for example after a voice command, the creator and assignees get the plain "✅ Done: …" message. The existing option **Notify the creator and assignees when someone else completes the task** turns it off.

## 0.9.3

- **Fixed:** Monthly and yearly tasks keep their day. A task due on the 31st used to move to the 28th after February and stay there. It now remembers its day: 31 Jan → 28 Feb → 31 Mar → 30 Apr. The same goes for 29 February in yearly tasks. Tasks that already moved to an earlier day stay on it; set the date once to fix them.
- **Fixed:** Completing a repeating task from a deleted list no longer creates that list again (it came back under its internal name, e.g. "kueche"). The next round goes to the general list.
- **Fixed:** Reminders could get lost after a restart. The first check now waits until Home Assistant has fully started, so the phones' notification services are ready. Two checks can no longer run at the same time, which could send a reminder twice when a notification service was very slow.
- **Changed:** The integration no longer uses `python-dateutil`, which it did not declare. Nothing changes for you.

## 0.9.2

- **Changed:** Shorter push notifications. The motivational line below the title is gone ("Today's the day – go get it! 💪" and similar). For due today, tomorrow and soon, the date with weekday now comes right after the title. The remaining lines are short facts: "Open since yesterday" / "Open for 4 days", "Reminder as requested", "Anna did the last round", "By Anna". German texts were shortened the same way.

## 0.9.1

- **New:** The mini display has a time window. With `days: 30` (or **Only the next … days** in the editor) it only shows and counts tasks due within the next 30 days, plus everything overdue. `0`, the default, means no limit, as before. With the new option `show_undated` you decide whether tasks without a due date are still shown (default) or hidden. If nothing is due in the window, the display says "Nothing in the next 30 days".

## 0.9.0

- **New:** Repeating tasks with **any interval**. The repeat list in the form has a new entry **Custom interval …** with a number and a unit (days, weeks, months, years), for example "every 3 days". New presets: **Yearly**.
- **New:** **Count from completion.** Under the repeat setting you can choose whether the next date follows the due date (fixed schedule, as before) or is counted from the day you complete the task ("3 days after completion"). The setting is shown in the list ("↻ Every 3 days · from completion") and can be changed when editing the task.
- **New:** `task_board.add_task` has the new field `repeat_from` (`due` or `done`) and `repeat_unit` accepts `year`.
- Existing repeating tasks are not changed and keep their fixed schedule.

## 0.8.4

- **Fixed:** Hassfest warnings: the dark icon files were identical to the normal icon (Home Assistant uses the normal icon when the dark one is missing), so they were removed from `brand/`. The integration now declares that it is set up from the UI only (`CONFIG_SCHEMA`). Nothing changes for you; this is needed to get listed in the HACS default list.

## 0.8.3

- **Changed:** The mini display is easier to find in the card picker: it now has its own name in your browser language ("Task Board Mini-Anzeige" / "Task Board mini display"), a description with search words (mini, overview, info) and a live preview in the list.

## 0.8.2

- **Fixed:** In the mini display the people's pictures were not lined up: depending on how many people a task had, they sat further left or right and overlapped. The pictures now have a fixed column of their own, left-aligned, so title, pictures and due date stand neatly below each other in every row.

## 0.8.1

- **Changed:** The mini display (`custom:task-board-badge`) now also lists the next tasks below the numbers, each with its due date (overdue in red, "Today 18:00", "Tomorrow", then the date) and the assigned people. New options: `items` (how many tasks, default 3, `0` = numbers only) and `show_persons`. With `show: overdue` only overdue tasks are listed. The card height adapts automatically.

## 0.8.0

- **New:** A second, tiny read-only card: `custom:task-board-badge` ("Task Board (mini)"). It shows how many tasks are open and overdue, for all tasks, one list or one person (`person: me` = the logged-in person). Nothing can be changed in it. It can optionally open a page when tapped (`tap_action`). It has its own visual editor.
- **Changed:** The notifications "A task was assigned to you" and "It's your turn" no longer have buttons (Done / Remind tomorrow), because they were of no use there. Reminders and overdue messages keep their buttons.

## 0.7.2

- **Fixed:** After an update the browser sometimes kept showing the old card until you pressed `Ctrl+Shift+R`, because the dashboard page itself was cached and still pointed at the old file. The card now notices this: it compares its own version with the one of the integration, and if they differ, a notice with a **Reload** button appears at the top of the card. The button clears the cache and reloads the page, also in the mobile app. (The very first update to this version may still need one hard reload.)

## 0.7.1

- **Changed:** Categories are now a sub-level of the list. The category field sits below the list field, indented, and suggests only the categories used in the chosen list. It is no longer in the form by default (add `category` to `form_fields` to show it). Existing categories stay and still show on the tasks, and `#Category` in the quick entry still works.

## 0.7.0

- **New:** Lists can be created right in the card. The list field in the form suggests your lists while you type, and a new name creates a new list when you save. A note shows when that is about to happen.
- **New:** A card with `list: Garden` for a list that doesn't exist yet shows an empty board and creates the list with its first task. The card editor accepts a new list name as well.
- **New:** `task_board.add_task` creates the list from `list` if it doesn't exist.
- **Changed:** The list field is available even when there is only the "General" list, so that the first extra list can be created from the card.

## 0.6.0

**Lists**
- **New:** Several lists. Add lists such as Household or Garden in the settings. A card shows one list (`list: Household`) or all lists. Without `list` the form has a list picker, tasks show a 📂 chip, and `group_by: list` groups by list. Existing tasks stay in "General".
- **New:** Every list is its own to-do list entity. Entities of removed lists are cleaned up automatically.
- **New:** `task_board.add_task` accepts `list`. Notifications show the list name for tasks outside "General". The calendar shows it in the description.

**Card**
- **New:** The card's texts are now JSON files (`frontend/translations/`). A new language is a copy of `en.json`, and texts you leave out fall back to English. The quick entry can learn weekdays and words like "tomorrow" from the file. See `CONTRIBUTING.md`.
- **New:** `language` accepts any language code that has a file. Region codes such as `pt-br` fall back to `pt`.
- **New:** Better accessibility: groups are headings, tasks are list items, edit and delete buttons name their task, bigger touch targets, higher contrast for completed tasks, the card sets its language, and Escape cancels editing.

**Repository**
- **New:** `CONTRIBUTING.md`, issue forms (bug, idea, translation) and screenshots in the README.

## 0.5.1

- **Fixed:** After an update the card is now reloaded automatically. The card address contains a short fingerprint of the file, so the browser no longer keeps showing the old version and `Ctrl+Shift+R` is no longer needed.

## 0.5.0

**Home Assistant**
- **New:** To-do list entity. All tasks appear as a Home Assistant to-do list (title, due date with or without time, description, done). Items can be added, edited, ticked and deleted there, for example by voice.
- **New:** Calendar entity. Open tasks with a due date show up as all-day events, or as 30 minute events when they have a time.
- **New:** Sensors "Completed (7 days)", in total and per person, with the 30 and 365 day counts as attributes.

**Tasks**
- **New:** **In turns.** A repeating task with two or more people passes to the next person after every round. The next person gets a "your turn" notification (with the Done and Remind tomorrow buttons). Also available as `rotate: true` in `task_board.add_task`.
- **New:** Statistics. Completed tasks are counted for 12 months, even after the tasks themselves have been removed.

**Card**
- **New:** Checkbox "In turns" in the form (appears once a repeat interval and two people are selected). A 🔄 symbol marks tasks that go in turns.
- **New:** Optional statistics below the list (`show_stats`, `stats_period`). Both options are in the visual editor, and the new form field can be switched off like the others.

## 0.4.0

**Card**
- **New:** Collapsible form. By default only the title field is shown, a small arrow opens date, time, repeat, people, priority, category and notes.
- **New:** The list is grouped (Overdue, Today, Tomorrow, This week, Later, No date). Alternatively group by person or category, or don't group at all.
- **New:** Quick entry: type `Laundry tomorrow 18:00 @Anna #Household !` and the date, time, person, category and priority are recognised (English and German).
- **New:** Notes, priority (low, normal, high) and category for every task.
- **New:** Filter by person, optional counter of open tasks.
- **New:** Everything is customisable per card: show people as picture and name, picture only or name only (separately for the list and the form), compact spacing, which details each task shows, which fields the form has, show or hide completed tasks and more.
- **New:** The visual card editor has all of these options in three sections (General, Appearance, Input form).

**Notifications**
- **New:** Buttons "Done" and "Remind tomorrow" directly in the notification (Android Companion app).
- **New:** When a task is completed, its old notifications disappear from the phone.
- **New:** High priority tasks are delivered immediately. Notifications also show category, priority and notes.

**Integration**
- **New:** Service `task_board.complete_task` (by `task_id` or `title`). `task_board.add_task` accepts `notes`, `priority` and `category`.
- **New:** The person who completed a task is stored with the task (groundwork for statistics).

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
