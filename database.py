import sqlite3
from datetime import datetime

from config import DB_PATH


class Database:

    def __init__(self):
        self.initialize_database()

    # ========================================================
    # CONNECTION
    # ========================================================

    def connect(self):

        connection = sqlite3.connect(
            DB_PATH
        )

        connection.row_factory = sqlite3.Row

        connection.execute(
            "PRAGMA foreign_keys = ON"
        )

        return connection

    # ========================================================
    # INITIALIZE DATABASE
    # ========================================================

    def initialize_database(self):

        with self.connect() as conn:

            # ------------------------------------------------
            # FOLDERS
            # ------------------------------------------------

            conn.execute("""
                CREATE TABLE IF NOT EXISTS folders (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    name TEXT NOT NULL,

                    parent_id INTEGER,

                    FOREIGN KEY (parent_id)
                        REFERENCES folders(id)
                        ON DELETE CASCADE
                )
            """)

            # ------------------------------------------------
            # NOTES
            # ------------------------------------------------

            conn.execute("""
                CREATE TABLE IF NOT EXISTS notes (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    title TEXT NOT NULL DEFAULT '',

                    content TEXT NOT NULL DEFAULT '',

                    folder_id INTEGER,

                    created_at TEXT NOT NULL,

                    modified_at TEXT NOT NULL,

                    source_note_id INTEGER,

                    FOREIGN KEY (folder_id)
                        REFERENCES folders(id)
                        ON DELETE SET NULL,

                    FOREIGN KEY (source_note_id)
                        REFERENCES notes(id)
                        ON DELETE SET NULL
                )
            """)

            # ------------------------------------------------
            # NOTE DATES
            # ------------------------------------------------

            conn.execute("""
                CREATE TABLE IF NOT EXISTS note_dates (

                    note_id INTEGER NOT NULL,

                    note_date TEXT NOT NULL,

                    PRIMARY KEY (
                        note_id,
                        note_date
                    ),

                    FOREIGN KEY (note_id)
                        REFERENCES notes(id)
                        ON DELETE CASCADE
                )
            """)

            conn.commit()

    # ========================================================
    # FOLDERS
    # ========================================================

    def folders(self, parent_id=None):

        with self.connect() as conn:

            if parent_id is None:

                rows = conn.execute("""
                    SELECT *
                    FROM folders
                    WHERE parent_id IS NULL
                    ORDER BY name COLLATE NOCASE
                """).fetchall()

            else:

                rows = conn.execute("""
                    SELECT *
                    FROM folders
                    WHERE parent_id = ?
                    ORDER BY name COLLATE NOCASE
                """, (
                    parent_id,
                )).fetchall()

        return rows

    def all_folders(self):

        with self.connect() as conn:

            rows = conn.execute("""
                SELECT *
                FROM folders
                ORDER BY name COLLATE NOCASE
            """).fetchall()

        return rows

    def add_folder(
        self,
        name,
        parent_id=None
    ):

        with self.connect() as conn:

            cursor = conn.execute("""
                INSERT INTO folders (
                    name,
                    parent_id
                )
                VALUES (?, ?)
            """, (
                name,
                parent_id
            ))

            conn.commit()

            return cursor.lastrowid

    def rename_folder(
        self,
        folder_id,
        name
    ):

        with self.connect() as conn:

            conn.execute("""
                UPDATE folders
                SET name = ?
                WHERE id = ?
            """, (
                name,
                folder_id
            ))

            conn.commit()

    def delete_folder(
        self,
        folder_id
    ):

        with self.connect() as conn:

            conn.execute("""
                DELETE FROM folders
                WHERE id = ?
            """, (
                folder_id,
            ))

            conn.commit()

    # ========================================================
    # NOTES
    # ========================================================

    def create_note(
        self,
        title="",
        content="",
        folder_id=None,
        note_date=None,
        source_note_id=None
    ):

        now = datetime.now().isoformat(
            timespec="seconds"
        )

        with self.connect() as conn:

            cursor = conn.execute("""
                INSERT INTO notes (
                    title,
                    content,
                    folder_id,
                    created_at,
                    modified_at,
                    source_note_id
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                title,
                content,
                folder_id,
                now,
                now,
                source_note_id
            ))

            note_id = cursor.lastrowid

            if note_date is not None:

                conn.execute("""
                    INSERT OR IGNORE INTO note_dates (
                        note_id,
                        note_date
                    )
                    VALUES (?, ?)
                """, (
                    note_id,
                    note_date
                ))

            conn.commit()

            return note_id

    def get_note(
        self,
        note_id
    ):

        with self.connect() as conn:

            row = conn.execute("""
                SELECT
                    notes.*,
                    folders.name AS folder_name

                FROM notes

                LEFT JOIN folders
                    ON notes.folder_id = folders.id

                WHERE notes.id = ?
            """, (
                note_id,
            )).fetchone()

        return row

    def update_note(
        self,
        note_id,
        title,
        content,
        folder_id
    ):

        now = datetime.now().isoformat(
            timespec="seconds"
        )

        with self.connect() as conn:

            conn.execute("""
                UPDATE notes

                SET
                    title = ?,
                    content = ?,
                    folder_id = ?,
                    modified_at = ?

                WHERE id = ?
            """, (
                title,
                content,
                folder_id,
                now,
                note_id
            ))

            conn.commit()

    # ========================================================
    # NOTE DATES
    # ========================================================

    def add_note_date(
        self,
        note_id,
        note_date
    ):

        with self.connect() as conn:

            conn.execute("""
                INSERT OR IGNORE INTO note_dates (
                    note_id,
                    note_date
                )
                VALUES (?, ?)
            """, (
                note_id,
                note_date
            ))

            conn.commit()

    def remove_note_date(
        self,
        note_id,
        note_date
    ):

        with self.connect() as conn:

            conn.execute("""
                DELETE FROM note_dates

                WHERE
                    note_id = ?
                    AND note_date = ?
            """, (
                note_id,
                note_date
            ))

            conn.commit()

    def dates_for_note(
        self,
        note_id
    ):

        with self.connect() as conn:

            rows = conn.execute("""
                SELECT note_date

                FROM note_dates

                WHERE note_id = ?

                ORDER BY note_date
            """, (
                note_id,
            )).fetchall()

        return [
            row["note_date"]
            for row in rows
        ]

    # ========================================================
    # NOTES FOR ONE SPECIFIC DAY
    # ========================================================

    def notes_for_date(
        self,
        note_date
    ):

        with self.connect() as conn:

            rows = conn.execute("""
                SELECT
                    notes.*,
                    folders.name AS folder_name

                FROM notes

                INNER JOIN note_dates
                    ON notes.id = note_dates.note_id

                LEFT JOIN folders
                    ON notes.folder_id = folders.id

                WHERE note_dates.note_date = ?

                ORDER BY
                    notes.modified_at DESC
            """, (
                note_date,
            )).fetchall()

        return rows

    # ========================================================
    # RECENTLY SAVED NOTES
    #
    # Returns the 100 most recently created/modified notes.
    # ========================================================

    def recent_notes(
        self,
        limit=100
    ):

        with self.connect() as conn:

            rows = conn.execute("""
                SELECT
                    notes.id,
                    notes.title,
                    notes.content,
                    notes.folder_id,
                    notes.created_at,
                    notes.modified_at,
                    notes.source_note_id,
                    folders.name AS folder_name,

                    GROUP_CONCAT(
                        note_dates.note_date,
                        '|'
                    ) AS dates

                FROM notes

                LEFT JOIN note_dates
                    ON notes.id = note_dates.note_id

                LEFT JOIN folders
                    ON notes.folder_id = folders.id

                GROUP BY
                    notes.id

                ORDER BY
                    notes.modified_at DESC

                LIMIT ?
            """, (
                limit,
            )).fetchall()

        return rows

    # ========================================================
    # ALL NOTES
    # ========================================================

    def all_notes(self):

        with self.connect() as conn:

            rows = conn.execute("""
                SELECT
                    notes.*,
                    folders.name AS folder_name

                FROM notes

                LEFT JOIN folders
                    ON notes.folder_id = folders.id

                ORDER BY
                    notes.modified_at DESC
            """).fetchall()

        return rows

    # ========================================================
    # COPY NOTE
    # ========================================================

    def copy_note(
        self,
        source_note_id,
        target_date
    ):

        source = self.get_note(
            source_note_id
        )

        if source is None:

            return None

        return self.create_note(
            title=source["title"],
            content=source["content"],
            folder_id=source["folder_id"],
            note_date=target_date,
            source_note_id=source_note_id
        )

    # ========================================================
    # DELETE NOTE
    # ========================================================

    def delete_note(
        self,
        note_id
    ):

        with self.connect() as conn:

            conn.execute("""
                DELETE FROM notes
                WHERE id = ?
            """, (
                note_id,
            ))

            conn.commit()

    # ========================================================
    # SEARCH
    # ========================================================

    def search_notes(
        self,
        search_text
    ):

        search_text = (
            f"%{search_text}%"
        )

        with self.connect() as conn:

            rows = conn.execute("""
                SELECT
                    notes.*,
                    folders.name AS folder_name

                FROM notes

                LEFT JOIN folders
                    ON notes.folder_id = folders.id

                WHERE
                    notes.title LIKE ?
                    OR notes.content LIKE ?

                ORDER BY
                    notes.modified_at DESC
            """, (
                search_text,
                search_text
            )).fetchall()

        return rows


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    db = Database()

    print(
        "Database initialized."
    )

    print(
        f"Database location: {DB_PATH}"
    )