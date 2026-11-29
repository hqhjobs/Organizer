# Personal Organizer

A simple personal notes and calendar application for Windows, built with
Python, PySide6, and SQLite.

## Features

-   Create, edit, and delete notes.
-   Attach notes to the date selected on the calendar.
-   View notes attached to the currently selected calendar date.
-   Schedule copies of a note for **1, 7, 14, and 30 days** after the
    selected calendar date.
-   Keep scheduled copies linked to their original note.
-   View recently saved notes, grouping an original note with its
    scheduled copies when those notes are included in the recent-notes
    results.
-   Organize notes using folders and subfolders.
-   Rename and delete folders.
-   Search note titles and content.

## Project files

  -----------------------------------------------------------------------
  File                                Purpose
  ----------------------------------- -----------------------------------
  `Main.py`                           Builds the PySide6 interface and
                                      handles user actions.

  `database.py`                       Creates and manages the SQLite
                                      database, folders, notes, dates,
                                      and scheduled copies.

  `config.py`                         Defines the application, data, and
                                      database paths.

  `data/organizer.db`                 SQLite database file, created
                                      automatically when the application
                                      starts.
  -----------------------------------------------------------------------

## Requirements

-   Windows
-   Python 3
-   PySide6

Install PySide6 from a terminal:

``` bash
python -m pip install PySide6
```

## Run the application

1.  Put `Main.py`, `database.py`, and `config.py` in the same project
    folder.
2.  Open a terminal in that folder.
3.  Run:

``` bash
python Main.py
```

The application creates the `data` directory and database file
automatically if they do not already exist.

## Notes and scheduling

### Save

The **Save** button saves the note and attaches it to the date currently
selected on the calendar. When editing an existing note, it updates the
note and ensures that it is attached to the selected date.

### Save & Schedule

The **Save & Schedule** button saves the note against the currently
selected calendar date, then creates copies for:

-   1 day later
-   7 days later
-   14 days later
-   30 days later

Before creating each copy, the application checks whether a copy from
the same original note already exists on that target date.

### Scheduled copies

Scheduled copies retain the original note's title, content, and folder.
Each copy records the ID of the note it came from. The delete function
also removes scheduled copies linked directly to the note being deleted.

## Data storage and backup

All notes and folders are stored locally in:

``` text
data/organizer.db
```

To back up your notes, close the application and copy the `data` folder
to a safe location.

To restore a backup, close the application and replace the current
`data` folder with your backed-up copy.

**Important:** Do not delete `data/organizer.db` unless you intend to
remove the locally stored notes and folders. If the database file is
missing, the application will create a new empty database.

## Folder structure

A typical project folder looks like this:

``` text
PersonalOrganizer/
│
├── Main.py
├── database.py
├── config.py
│
└── data/
    └── organizer.db
```

## Troubleshooting

### `ModuleNotFoundError: No module named 'PySide6'`

Install PySide6 in the same Python environment used to run the
application:

``` bash
python -m pip install PySide6
```

### The database is not where expected

The database path is based on the location of `config.py`. The
application stores it in a `data` folder beside that file.

### Notes are missing after moving the project

The database is stored locally in the project's `data` folder. Move or
restore that folder along with the Python files.

## Current scope

This is a local, personal-use application. It does not require an online
account or remote database.