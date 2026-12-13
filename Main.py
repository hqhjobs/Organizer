import sys
from datetime import date, timedelta

from PySide6.QtCore import Qt, QDate
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QSplitter,
    QTreeWidget,
    QTreeWidgetItem,
    QPushButton,
    QLabel,
    QLineEdit,
    QTextEdit,
    QCalendarWidget,
    QListWidget,
    QListWidgetItem,
    QComboBox,
    QMessageBox,
    QInputDialog,
    QGroupBox
)

import database


db = database.Database()


class MainWindow(QMainWindow):

    def __init__(self):

        super().__init__()

        self.setWindowTitle(
            "Personal Organizer"
        )

        self.resize(
            1500,
            900
        )

        # ----------------------------------------------------
        # CURRENT STATE
        # ----------------------------------------------------

        self.current_note_id = None

        self.current_note_date = (
            date.today()
        )

        self.current_folder_id = None

        # ----------------------------------------------------
        # BUILD
        # ----------------------------------------------------

        self.build_ui()

        self.load_folders()

        # Explicitly select today
        today = QDate.currentDate()

        self.calendar.setSelectedDate(
            today
        )

        self.current_note_date = (
            today.toPython()
        )

        self.date_label.setText(
            self.current_note_date.strftime(
                "%d %B %Y"
            )
        )

        self.refresh_all()

    # ========================================================
    # BUILD UI
    # ========================================================

    def build_ui(self):

        central = QWidget()

        self.setCentralWidget(
            central
        )

        main_layout = QVBoxLayout(
            central
        )

        # ====================================================
        # SEARCH
        # ====================================================

        search_layout = QHBoxLayout()

        search_layout.addWidget(
            QLabel("Search:")
        )

        self.search_edit = QLineEdit()

        self.search_edit.setPlaceholderText(
            "Search title or content..."
        )

        self.search_edit.textChanged.connect(
            self.search_notes
        )

        search_layout.addWidget(
            self.search_edit
        )

        main_layout.addLayout(
            search_layout
        )

        # ====================================================
        # MAIN SPLITTER
        # ====================================================

        splitter = QSplitter(
            Qt.Horizontal
        )

        main_layout.addWidget(
            splitter
        )

        # ====================================================
        # LEFT PANEL - FOLDERS
        # ====================================================

        left_widget = QWidget()

        left_layout = QVBoxLayout(
            left_widget
        )

        left_layout.addWidget(
            QLabel("FOLDERS")
        )

        self.folder_tree = QTreeWidget()

        self.folder_tree.setHeaderHidden(
            True
        )

        self.folder_tree.itemClicked.connect(
            self.folder_selected
        )

        left_layout.addWidget(
            self.folder_tree
        )

        # ----------------------------------------------------
        # FOLDER BUTTONS
        # ----------------------------------------------------

        folder_buttons = QHBoxLayout()

        new_folder_button = QPushButton(
            "New Folder"
        )

        new_folder_button.clicked.connect(
            self.new_folder
        )

        folder_buttons.addWidget(
            new_folder_button
        )

        subfolder_button = QPushButton(
            "Subfolder"
        )

        subfolder_button.clicked.connect(
            self.new_subfolder
        )

        folder_buttons.addWidget(
            subfolder_button
        )

        left_layout.addLayout(
            folder_buttons
        )

        folder_buttons2 = QHBoxLayout()

        rename_button = QPushButton(
            "Rename"
        )

        rename_button.clicked.connect(
            self.rename_folder
        )

        folder_buttons2.addWidget(
            rename_button
        )

        delete_folder_button = QPushButton(
            "Delete"
        )

        delete_folder_button.clicked.connect(
            self.delete_folder
        )

        folder_buttons2.addWidget(
            delete_folder_button
        )

        left_layout.addLayout(
            folder_buttons2
        )

        splitter.addWidget(
            left_widget
        )

        # ====================================================
        # MIDDLE PANEL - CALENDAR
        # ====================================================

        calendar_widget = QWidget()

        calendar_layout = QVBoxLayout(
            calendar_widget
        )

        calendar_layout.addWidget(
            QLabel("CALENDAR")
        )

        self.calendar = QCalendarWidget()

        self.calendar.selectionChanged.connect(
            self.calendar_date_changed
        )

        calendar_layout.addWidget(
            self.calendar
        )

        splitter.addWidget(
            calendar_widget
        )

        # ====================================================
        # RIGHT PANEL
        # ====================================================

        right_widget = QWidget()

        right_layout = QVBoxLayout(
            right_widget
        )

        # ====================================================
        # NOTES FOR THE DAY
        # ====================================================

        day_group = QGroupBox(
            "NOTES FOR THE DAY"
        )

        day_layout = QVBoxLayout(
            day_group
        )

        self.day_date_label = QLabel()

        day_layout.addWidget(
            self.day_date_label
        )

        self.day_notes_list = QListWidget()

        self.day_notes_list.itemClicked.connect(
            self.day_note_clicked
        )

        day_layout.addWidget(
            self.day_notes_list
        )

        right_layout.addWidget(
            day_group
        )

        # ====================================================
        # RECENTLY SAVED NOTES
        # ====================================================

        recent_group = QGroupBox(
            "RECENTLY SAVED NOTES"
        )

        recent_layout = QVBoxLayout(
            recent_group
        )

        self.recent_notes_list = QListWidget()

        self.recent_notes_list.itemClicked.connect(
            self.recent_note_clicked
        )

        recent_layout.addWidget(
            self.recent_notes_list
        )

        right_layout.addWidget(
            recent_group
        )

        # ====================================================
        # NOTE EDITOR
        # ====================================================

        editor_group = QGroupBox(
            "NOTE EDITOR"
        )

        editor_layout = QVBoxLayout(
            editor_group
        )

        editor_layout.addWidget(
            QLabel("Title")
        )

        self.title_edit = QLineEdit()

        editor_layout.addWidget(
            self.title_edit
        )

        editor_layout.addWidget(
            QLabel("Date")
        )

        self.date_label = QLabel()

        editor_layout.addWidget(
            self.date_label
        )

        editor_layout.addWidget(
            QLabel("Folder")
        )

        self.folder_combo = QComboBox()

        editor_layout.addWidget(
            self.folder_combo
        )

        editor_layout.addWidget(
            QLabel("Content")
        )

        self.content_edit = QTextEdit()
        self.content_edit.setStyleSheet(
            "font-family: 'Microsoft YaHei'; font-size: 20px;"
        )



        editor_layout.addWidget(
            self.content_edit
        )

        # ====================================================
        # EDITOR BUTTONS
        # ====================================================

        editor_buttons = QHBoxLayout()

        # New Note
        new_note_button = QPushButton(
            "New Note"
        )

        new_note_button.clicked.connect(
            self.new_note
        )

        editor_buttons.addWidget(
            new_note_button
        )

        # Save
        save_button = QPushButton(
            "Save"
        )

        save_button.clicked.connect(
            self.save_current_note
        )

        editor_buttons.addWidget(
            save_button
        )

        # Save & Schedule
        schedule_button = QPushButton(
            "Save & Schedule"
        )

        schedule_button.clicked.connect(
            self.save_and_schedule
        )

        editor_buttons.addWidget(
            schedule_button
        )

        # Delete
        delete_button = QPushButton(
            "Delete"
        )

        delete_button.clicked.connect(
            self.delete_current_note
        )

        editor_buttons.addWidget(
            delete_button
        )

        editor_layout.addLayout(
            editor_buttons
        )

        right_layout.addWidget(
            editor_group
        )

        splitter.addWidget(
            right_widget
        )

        splitter.setSizes([
            250,
            400,
            850
        ])

    # ========================================================
    # REFRESH
    # ========================================================

    def refresh_all(self):

        self.refresh_day_notes()

        self.refresh_recent_notes()

    # ========================================================
    # CALENDAR DATE CHANGED
    # ========================================================

    def calendar_date_changed(self):

        # Get EXACTLY the date clicked
        qdate = (
            self.calendar.selectedDate()
        )

        self.current_note_date = (
            qdate.toPython()
        )

        self.date_label.setText(
            self.current_note_date.strftime(
                "%d %B %Y"
            )
        )

        self.refresh_day_notes()

    # ========================================================
    # NOTES FOR THE DAY
    # ========================================================

    def refresh_day_notes(self):

        self.day_notes_list.clear()

        if self.current_note_date is None:

            self.current_note_date = (
                date.today()
            )

        selected_date = (
            self.current_note_date
        )

        self.day_date_label.setText(
            selected_date.strftime(
                "%A, %d %B %Y"
            )
        )

        notes = db.notes_for_date(
            selected_date.isoformat()
        )

        # Only notes attached to THIS exact date
        for note in notes:

            title = (
                note["title"].strip()
                if note["title"].strip()
                else "Untitled Note"
            )

            folder = (
                note["folder_name"]
                if note["folder_name"]
                else ""
            )

            if folder:

                display = (
                    f"{title}  —  {folder}"
                )

            else:

                display = title

            item = QListWidgetItem(
                display
            )

            item.setData(
                Qt.UserRole,
                note["id"]
            )

            self.day_notes_list.addItem(
                item
            )

    # ========================================================
    # RECENTLY SAVED NOTES
    # ========================================================

    def refresh_recent_notes(self):

        self.recent_notes_list.clear()

        notes = db.recent_notes(
            100
        )

        # ----------------------------------------------------
        # Small change:
        #
        # Group an original note together with its scheduled
        # copies. Scheduled copies have source_note_id pointing
        # back to the original.
        # ----------------------------------------------------

        grouped_notes = {}

        for note in notes:

            source_id = note["source_note_id"]

            if source_id is None:
                group_id = note["id"]
            else:
                group_id = source_id

            if group_id not in grouped_notes:

                grouped_notes[group_id] = {
                    "note": note,
                    "dates": []
                }

            group = grouped_notes[group_id]

            # Keep the newest note as the representative
            # item when the row is clicked.
            if (
                note["modified_at"]
                > group["note"]["modified_at"]
            ):
                group["note"] = note

            # Get every date belonging to this note.
            note_dates = db.dates_for_note(
                note["id"]
            )

            for note_date in note_dates:

                if note_date not in group["dates"]:

                    group["dates"].append(
                        note_date
                    )

        # Sort groups by most recently modified note.
        grouped_list = list(
            grouped_notes.values()
        )

        grouped_list.sort(
            key=lambda group:
                group["note"]["modified_at"],
            reverse=True
        )

        for group in grouped_list:

            note = group["note"]

            title = (
                note["title"].strip()
                if note["title"].strip()
                else "Untitled Note"
            )

            # ------------------------------------------------
            # FORMAT DATES
            # ------------------------------------------------

            formatted_dates = []

            raw_dates = list(
                dict.fromkeys(
                    group["dates"]
                )
            )

            raw_dates.sort()

            for raw_date in raw_dates:

                try:

                    parsed = date.fromisoformat(
                        raw_date
                    )

                    formatted_dates.append(
                        parsed.strftime(
                            "%d %b %Y"
                        )
                    )

                except ValueError:

                    pass

            date_text = ", ".join(
                formatted_dates
            )

            if not date_text:

                date_text = "No date"

            # ------------------------------------------------
            # FOLDER
            # ------------------------------------------------

            folder = (
                note["folder_name"]
                if note["folder_name"]
                else "No Folder"
            )

            # ------------------------------------------------
            # FINAL DISPLAY
            #
            # Everything is now on ONE line:
            #
            # Title | all dates | Folder
            # ------------------------------------------------

            display = (
                f"{title}  |  "
                f"{date_text}  |  "
                f"{folder}"
            )

            item = QListWidgetItem(
                display
            )

            item.setData(
                Qt.UserRole,
                note["id"]
            )

            self.recent_notes_list.addItem(
                item
            )

    # ========================================================
    # DAY NOTE CLICKED
    # ========================================================

    def day_note_clicked(
        self,
        item
    ):

        note_id = item.data(
            Qt.UserRole
        )

        self.load_note(
            note_id
        )

    # ========================================================
    # RECENT NOTE CLICKED
    # ========================================================

    def recent_note_clicked(
        self,
        item
    ):

        note_id = item.data(
            Qt.UserRole
        )

        self.load_note(
            note_id
        )

    # ========================================================
    # NEW NOTE
    # ========================================================

    def new_note(self):

        self.current_note_id = None

        # New notes use the currently selected
        # calendar date.
        self.current_note_date = (
            self.calendar.selectedDate().toPython()
        )

        self.title_edit.clear()

        self.content_edit.clear()

        self.date_label.setText(
            self.current_note_date.strftime(
                "%d %B %Y"
            )
        )

        # Select current folder
        if self.current_folder_id is not None:

            index = (
                self.folder_combo.findData(
                    self.current_folder_id
                )
            )

            if index >= 0:

                self.folder_combo.setCurrentIndex(
                    index
                )

        else:

            self.folder_combo.setCurrentIndex(
                0
            )

        self.title_edit.setFocus()

    # ========================================================
    # SAVE
    # ========================================================

    def save_current_note(
        self
    ):

        title = (
            self.title_edit.text().strip()
        )

        content = (
            self.content_edit.toPlainText()
        )

        folder_id = (
            self.folder_combo.currentData()
        )

        # The selected calendar date is always
        # the date used by Save.
        self.current_note_date = (
            self.calendar.selectedDate().toPython()
        )

        note_date = (
            self.current_note_date.isoformat()
        )

        # ----------------------------------------------------
        # NEW NOTE
        # ----------------------------------------------------

        if self.current_note_id is None:

            self.current_note_id = db.create_note(
                title=title,
                content=content,
                folder_id=folder_id,
                note_date=note_date
            )

        # ----------------------------------------------------
        # EXISTING NOTE
        # ----------------------------------------------------

        else:

            db.update_note(
                note_id=self.current_note_id,
                title=title,
                content=content,
                folder_id=folder_id
            )

            # Ensure it is attached to selected day
            db.add_note_date(
                self.current_note_id,
                note_date
            )

        self.refresh_all()

        # ----------------------------------------------------
        # NEW NOTE POPUP
        # ----------------------------------------------------

        answer = QMessageBox.question(
            self,
            "Note Saved",
            (
                "Note saved successfully.\n\n"
                "Would you like to create a new note?"
            ),
            QMessageBox.Yes
            | QMessageBox.No,
            QMessageBox.Yes
        )

        if answer == QMessageBox.Yes:

            self.new_note()

    # ========================================================
    # SAVE & SCHEDULE
    # ========================================================


    def save_and_schedule(self):

        title = self.title_edit.text().strip()
        content = self.content_edit.toPlainText()
        folder_id = self.folder_combo.currentData()

        source_date = self.calendar.selectedDate().toPython()

        # ----------------------------------------------------
        # IDENTIFY ORIGINAL NOTE
        # ----------------------------------------------------

        root_note_id = self.current_note_id

        if root_note_id is not None:

            current_note = db.get_note(self.current_note_id)

            if current_note is not None:

                # If this is a scheduled copy,
                # identify its original note.
                if current_note["source_note_id"] is not None:
                    root_note_id = current_note["source_note_id"]

        # ----------------------------------------------------
        # SAVE ORIGINAL NOTE
        # ----------------------------------------------------

        if root_note_id is None:

            source_date_string = source_date.isoformat()

            root_note_id = db.create_note(
                title=title,
                content=content,
                folder_id=folder_id,
                note_date=source_date_string
            )

        else:

            db.update_note(
                note_id=root_note_id,
                title=title,
                content=content,
                folder_id=folder_id
            )

        # ----------------------------------------------------
        # UPDATE EXISTING SCHEDULED COPIES
        # ----------------------------------------------------

        all_notes = db.all_notes()

        existing_copies = [
            note for note in all_notes
            if note["source_note_id"] == root_note_id
        ]

        for note in existing_copies:

            db.update_note(
                note_id=note["id"],
                title=title,
                content=content,
                folder_id=folder_id
            )

        # ----------------------------------------------------
        # CREATE MISSING SCHEDULED COPIES
        # Only when editing the original note.
        # ----------------------------------------------------

        created_count = 0

        if self.current_note_id is None or (
            current_note["source_note_id"] is None
            if current_note is not None
            else True
        ):

            intervals = [1, 7, 14, 30]

            for days in intervals:

                target_date = (
                    source_date + timedelta(days=days)
                )

                target_date_string = target_date.isoformat()

                already_exists = False

                for note in existing_copies:

                    note_dates = db.dates_for_note(note["id"])

                    if target_date_string in note_dates:
                        already_exists = True
                        break

                if not already_exists:

                    db.copy_note(
                        source_note_id=root_note_id,
                        target_date=target_date_string
                    )

                    created_count += 1

        # ----------------------------------------------------
        # UPDATE CURRENT NOTE ID
        # ----------------------------------------------------

        self.current_note_id = root_note_id

        self.refresh_all()

        self.load_folders()

        # ----------------------------------------------------
        # SUCCESS MESSAGE
        # ----------------------------------------------------

        QMessageBox.information(
            self,
            "Save & Schedule",
            (
                "Note and scheduled copies updated successfully.\n\n"
                f"{len(existing_copies)} existing scheduled "
                "copies updated.\n"
                f"{created_count} new scheduled copies created."
            )
        )


    # ========================================================
    # LOAD NOTE
    # ========================================================

    def load_note(
        self,
        note_id
    ):

        note = db.get_note(
            note_id
        )

        if note is None:

            return

        self.current_note_id = (
            note_id
        )

        self.title_edit.setText(
            note["title"]
        )

        self.content_edit.setPlainText(
            note["content"]
        )

        # ----------------------------------------------------
        # FOLDER
        # ----------------------------------------------------

        index = (
            self.folder_combo.findData(
                note["folder_id"]
            )
        )

        if index >= 0:

            self.folder_combo.setCurrentIndex(
                index
            )

        else:

            self.folder_combo.setCurrentIndex(
                0
            )

        # ----------------------------------------------------
        # DATE
        # ----------------------------------------------------

        dates = db.dates_for_note(
            note_id
        )

        if dates:

            first_date = date.fromisoformat(
                dates[0]
            )

            self.current_note_date = (
                first_date
            )

            self.calendar.setSelectedDate(
                QDate(
                    first_date.year,
                    first_date.month,
                    first_date.day
                )
            )

        else:

            # Keep currently selected calendar date.
            self.current_note_date = (
                self.calendar.selectedDate().toPython()
            )

        self.date_label.setText(
            self.current_note_date.strftime(
                "%d %B %Y"
            )
        )

    # ========================================================
    # DELETE NOTE
    # ========================================================

    def delete_current_note(self):

        if self.current_note_id is None:

            return

        answer = QMessageBox.question(
            self,
            "Delete Note",
            (
                "Delete this note?\n\n"
                "Any scheduled copies belonging "
                "to this note will also be deleted."
            ),
            QMessageBox.Yes
            | QMessageBox.No,
            QMessageBox.No
        )

        if answer != QMessageBox.Yes:

            return

        self.delete_note_and_copies(
            self.current_note_id
        )

        self.current_note_id = None

        self.title_edit.clear()

        self.content_edit.clear()

        self.refresh_all()

    # ========================================================
    # DELETE NOTE AND SCHEDULED COPIES
    # ========================================================

    def delete_note_and_copies(
        self,
        note_id
    ):

        all_notes = db.all_notes()

        # Delete scheduled copies first
        for note in all_notes:

            if (
                note["source_note_id"]
                == note_id
            ):

                db.delete_note(
                    note["id"]
                )

        # Delete original
        db.delete_note(
            note_id
        )

    # ========================================================
    # SEARCH
    # ========================================================

    def search_notes(self):

        text = (
            self.search_edit.text().strip()
        )

        if not text:

            self.refresh_all()

            return

        self.day_notes_list.clear()

        self.recent_notes_list.clear()

        notes = db.search_notes(
            text
        )

        for note in notes:

            title = (
                note["title"].strip()
                if note["title"].strip()
                else "Untitled Note"
            )

            folder = (
                note["folder_name"]
                if note["folder_name"]
                else "No Folder"
            )

            display = (
                f"{title}  |  {folder}"
            )

            item = QListWidgetItem(
                display
            )

            item.setData(
                Qt.UserRole,
                note["id"]
            )

            self.recent_notes_list.addItem(
                item
            )

    # ========================================================
    # FOLDERS
    # ========================================================

    def load_folders(self):

        self.folder_tree.clear()

        # ----------------------------------------------------
        # ALL NOTES
        # ----------------------------------------------------

        all_item = QTreeWidgetItem(["📁 All Notes"])
        all_item.setData(0, Qt.UserRole, None)
        all_item.setData(0, Qt.UserRole + 1, "folder")


        # ----------------------------------------------------
        # FOLDER COMBO
        # ----------------------------------------------------

        self.folder_combo.clear()

        self.folder_combo.addItem(
            "No Folder",
            None
        )

        top_folders = db.folders()

        for folder in top_folders:

            self.add_folder_tree_item(
                None,
                folder
            )

            self.add_folder_combo_items(
                folder,
                ""
            )


    # ========================================================
    # ADD FOLDER TREE ITEM
    # ========================================================

    def add_folder_tree_item(
            self,
            parent_item,
            folder
    ):
        # Create the folder
        item = QTreeWidgetItem(
            [
                f"📁 {folder['name']}"
            ]
        )

        item.setData(
            0,
            Qt.UserRole,
            folder["id"]
        )

        item.setData(
            0,
            Qt.UserRole + 1,
            "folder"
        )

        if parent_item is None:
            self.folder_tree.addTopLevelItem(
                item
            )
        else:
            parent_item.addChild(
                item
            )

        # Get notes belonging directly to this folder
        all_notes = db.all_notes()

        folder_notes = [
            note
            for note in all_notes
            if note["folder_id"] == folder["id"]
        ]

        # Add notes as files underneath the folder
        for note in folder_notes:

            title = note["title"].strip()

            if not title:
                title = "Untitled Note"

            note_item = QTreeWidgetItem(
                [
                    f"📄 {title}"
                ]
            )

            note_item.setData(
                0,
                Qt.UserRole,
                note["id"]
            )

            note_item.setData(
                0,
                Qt.UserRole + 1,
                "note"
            )

            item.addChild(
                note_item
            )

        # Add subfolders
        children = db.folders(
            folder["id"]
        )

        for child in children:
            self.add_folder_tree_item(
                item,
                child
            )

    # ========================================================
    # ADD FOLDER COMBO ITEMS
    # ========================================================

    def add_folder_combo_items(
        self,
        folder,
        prefix
    ):

        name = (
            prefix
            + folder["name"]
        )

        self.folder_combo.addItem(
            name,
            folder["id"]
        )

        children = db.folders(
            folder["id"]
        )

        for child in children:

            self.add_folder_combo_items(
                child,
                prefix + "    "
            )

    # ========================================================
    # FOLDER SELECTED
    # ========================================================

    def folder_selected(
            self,
            item,
            column
    ):
        item_type = item.data(
            0,
            Qt.UserRole + 1
        )

        item_id = item.data(
            0,
            Qt.UserRole
        )

        # If the user clicked a note/file
        if item_type == "note":
            self.load_note(
                item_id
            )

            return

        # If the user clicked a folder
        self.current_folder_id = item_id

        self.refresh_day_notes()

        # Expand/collapse the folder
        if item.childCount() > 0:
            item.setExpanded(
                not item.isExpanded()
            )

    # ========================================================
    # NEW FOLDER
    # ========================================================

    def new_folder(self):

        name, ok = QInputDialog.getText(
            self,
            "New Folder",
            "Folder name:"
        )

        if not ok:

            return

        name = name.strip()

        if not name:

            return

        db.add_folder(
            name
        )

        self.load_folders()

    # ========================================================
    # NEW SUBFOLDER
    # ========================================================

    def new_subfolder(self):

        if self.current_folder_id is None:

            QMessageBox.warning(
                self,
                "Subfolder",
                "Select a folder first."
            )

            return

        name, ok = QInputDialog.getText(
            self,
            "New Subfolder",
            "Subfolder name:"
        )

        if not ok:

            return

        name = name.strip()

        if not name:

            return

        db.add_folder(
            name,
            self.current_folder_id
        )

        self.load_folders()

    # ========================================================
    # RENAME FOLDER
    # ========================================================

    def rename_folder(self):

        if self.current_folder_id is None:

            QMessageBox.warning(
                self,
                "Rename Folder",
                "Select a folder first."
            )

            return

        name, ok = QInputDialog.getText(
            self,
            "Rename Folder",
            "New name:"
        )

        if not ok:

            return

        name = name.strip()

        if not name:

            return

        db.rename_folder(
            self.current_folder_id,
            name
        )

        self.load_folders()

    # ========================================================
    # DELETE FOLDER
    # ========================================================

    def delete_folder(self):

        if self.current_folder_id is None:

            QMessageBox.warning(
                self,
                "Delete Folder",
                "Select a folder first."
            )

            return

        answer = QMessageBox.question(
            self,
            "Delete Folder",
            (
                "Delete this folder?\n\n"
                "Notes will NOT be deleted."
            ),
            QMessageBox.Yes
            | QMessageBox.No,
            QMessageBox.No
        )

        if answer != QMessageBox.Yes:

            return

        db.delete_folder(
            self.current_folder_id
        )

        self.current_folder_id = None

        self.load_folders()

        self.refresh_all()


# ============================================================
# MAIN
# ============================================================

def main():

    app = QApplication(
        sys.argv
    )

    window = MainWindow()

    window.show()

    sys.exit(
        app.exec()
    )


if __name__ == "__main__":

    main()