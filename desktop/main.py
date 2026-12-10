
import sys
import re
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPlainTextEdit,
    QPushButton,
    QComboBox,
    QLabel
)

from PySide6.QtCore import Qt, QSignalBlocker, QEvent

from predictor import NgramPredictor


# --------------------------------
# 1. Connect capitalization.py
# --------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
PYTHON_DIR = PROJECT_DIR / "python"

sys.path.insert(0, str(PYTHON_DIR))

from capitalization import capitalize_text


# --------------------------------
# 2. Medical predictive keyboard
# --------------------------------

class MedicalKeyboard(QWidget):

    def __init__(self):

        super().__init__()

        self.predictor = NgramPredictor()

        self.current_suggestions = []
        self.selected_index = -1

        # Window configuration

        self.setWindowTitle("Medical Predictive Keyboard")

        self.setWindowFlags(
            Qt.WindowType.Window |
            Qt.WindowType.WindowStaysOnTopHint
        )

        self.resize(700, 230)

        # Main layout

        main_layout = QVBoxLayout()

        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(8)

        # --------------------------------
        # 3. Department selector
        # --------------------------------

        department_layout = QHBoxLayout()

        department_label = QLabel("Department:")

        department_label.setStyleSheet("""
            QLabel {
                color: #202124;
                font-size: 14px;
                font-weight: bold;
            }
        """)

        self.department_selector = QComboBox()

        self.department_selector.setEditable(False)
        self.department_selector.setEnabled(True)

        self.department_selector.addItems([
            "All Departments",
            "Ultrasound",
            "X-ray",
            "CT Scan",
            "MRI"
        ])

        self.department_selector.setCurrentIndex(0)

        self.department_selector.setMinimumWidth(220)
        self.department_selector.setFixedHeight(38)

        self.department_selector.setStyleSheet("""
            QComboBox {
                color: black;
                background-color: white;
                font-size: 14px;
                padding: 5px;
                border: 1px solid #888888;
                border-radius: 5px;
            }

            QComboBox:disabled {
                color: #777777;
                background-color: #eeeeee;
            }

            QComboBox::drop-down {
                width: 30px;
                border-left: 1px solid #cccccc;
            }

            QComboBox QAbstractItemView {
                color: black;
                background-color: white;
                selection-background-color: #2878d0;
                selection-color: white;
                font-size: 14px;
            }
        """)

        self.department_selector.currentTextChanged.connect(
            self.handle_department_change
        )

        department_layout.addWidget(department_label)
        department_layout.addWidget(self.department_selector)
        department_layout.addStretch()

        main_layout.addLayout(department_layout)

        # --------------------------------
        # 4. Input field
        # --------------------------------

        self.input_box = QPlainTextEdit()

        self.input_box.setPlaceholderText(
            "Enter medical annotation here..."
        )

        self.input_box.setFixedHeight(105)

        self.input_box.setStyleSheet("""
            QPlainTextEdit {
                font-size: 17px;
                padding: 10px;
                border: 1px solid #cccccc;
                border-radius: 7px;
                background-color: white;
                color: black;
            }
        """)

        main_layout.addWidget(self.input_box)

        self.input_box.textChanged.connect(
            self.handle_text_change
        )

        # Capture keyboard events from input field

        self.input_box.installEventFilter(self)

        # --------------------------------
        # 5. Suggestion buttons
        # --------------------------------

        suggestion_layout = QHBoxLayout()
        suggestion_layout.setSpacing(6)

        self.suggestion_buttons = []

        for i in range(3):

            button = QPushButton("")

            button.setFixedHeight(38)

            button.setFocusPolicy(
                Qt.FocusPolicy.NoFocus
            )

            button.setStyleSheet("""
                QPushButton {
                    background-color: #e8edf5;
                    color: #202124;
                    border: none;
                    border-radius: 6px;
                    font-size: 14px;
                }

                QPushButton:hover {
                    background-color: #d2e3fc;
                }

                QPushButton:pressed {
                    background-color: #b8d4f5;
                }
            """)

            button.clicked.connect(
                lambda checked=False, index=i:
                self.insert_suggestion(index)
            )

            suggestion_layout.addWidget(button)

            self.suggestion_buttons.append(button)

        main_layout.addLayout(suggestion_layout)

        self.setLayout(main_layout)

        self.setStyleSheet("""
            QWidget {
                background-color: #f5f5f5;
            }
        """)

        self.department_selector.setEnabled(True)

    # --------------------------------
    # 6. Department change
    # --------------------------------

    def handle_department_change(self):

        self.selected_index = -1

        self.update_suggestions()

        self.input_box.setFocus()

    # --------------------------------
    # 7. Capitalization and predictions
    # --------------------------------

    def handle_text_change(self):

        original_text = self.input_box.toPlainText()

        cursor_position = self.input_box.textCursor().position()

        corrected_text = capitalize_text(original_text)

        if corrected_text != original_text:

            corrected_prefix = capitalize_text(
                original_text[:cursor_position]
            )

            blocker = QSignalBlocker(self.input_box)

            self.input_box.setPlainText(corrected_text)

            cursor = self.input_box.textCursor()

            cursor.setPosition(
                min(len(corrected_prefix), len(corrected_text))
            )

            self.input_box.setTextCursor(cursor)

            del blocker

        self.selected_index = -1

        self.update_suggestions()

    # --------------------------------
    # 8. Format suggestion text
    # --------------------------------

    def format_suggestion(self, item):

        word = item["word"]

        if item["mode"] == "medical":

            return capitalize_text(word)

        text = self.input_box.toPlainText()

        if item["mode"] == "completion":

            match = re.search(
                r"[a-zA-Z0-9']+$",
                text
            )

            if match:

                prefix = text[:match.start()]

                combined = capitalize_text(prefix + word)

                corrected_prefix = capitalize_text(prefix)

                return combined[len(corrected_prefix):]

        combined = capitalize_text(
            text.rstrip() + " " + word
        )

        matches = re.findall(
            r"[a-zA-Z]+(?:'[a-zA-Z]+)?|[0-9]+",
            combined
        )

        if matches:
            return matches[-1]

        return word

    # --------------------------------
    # 9. Get suggestion label
    # --------------------------------

    def get_suggestion_label(self, item):

        word = self.format_suggestion(item)

        if item.get("suggestion_type") == "phrase":

            return "[PHRASE]  " + word

        if item.get("suggestion_type") == "term":

            return "[TERM]  " + word

        if item["mode"] == "completion":

            return "[WORD]  " + word

        return "[NEXT]  " + word

    # --------------------------------
    # 10. Update suggestions
    # --------------------------------

    def update_suggestions(self):

        text = self.input_box.toPlainText()

        selected_department = self.department_selector.currentText()

        if selected_department == "All Departments":

            department = None

        else:

            department = selected_department

        self.current_suggestions = self.predictor.predict(
            text,
            department=department
        )

        self.selected_index = -1

        for i, button in enumerate(self.suggestion_buttons):

            if i < len(self.current_suggestions):

                item = self.current_suggestions[i]

                button.setText(
                    self.get_suggestion_label(item)
                )

                button.setEnabled(True)

            else:

                button.setText("")
                button.setEnabled(False)

        self.highlight_selection()

    # --------------------------------
    # 11. Highlight suggestion types
    # --------------------------------

    def highlight_selection(self):

        for i, button in enumerate(self.suggestion_buttons):

            if i >= len(self.current_suggestions):

                continue

            item = self.current_suggestions[i]

            # Selected suggestion

            if i == self.selected_index:

                button.setStyleSheet("""
                    QPushButton {
                        background-color: #2878d0;
                        color: white;
                        border: 2px solid #164f91;
                        border-radius: 6px;
                        font-size: 14px;
                        font-weight: bold;
                    }
                """)

            # Medical phrase

            elif item.get("suggestion_type") == "phrase":

                button.setStyleSheet("""
                    QPushButton {
                        background-color: #d9f2e3;
                        color: #145c32;
                        border: 1px solid #91c9a5;
                        border-radius: 6px;
                        font-size: 14px;
                    }

                    QPushButton:hover {
                        background-color: #bce5cb;
                    }
                """)

            # Medical term

            elif item.get("suggestion_type") == "term":

                button.setStyleSheet("""
                    QPushButton {
                        background-color: #dceaff;
                        color: #174a80;
                        border: 1px solid #a8c8ed;
                        border-radius: 6px;
                        font-size: 14px;
                    }

                    QPushButton:hover {
                        background-color: #c3dcfa;
                    }
                """)

            # N-gram predictions

            else:

                button.setStyleSheet("""
                    QPushButton {
                        background-color: #fff0d6;
                        color: #805000;
                        border: 1px solid #e6c88f;
                        border-radius: 6px;
                        font-size: 14px;
                    }

                    QPushButton:hover {
                        background-color: #ffe2ad;
                    }
                """)

    # --------------------------------
    # 12. Insert suggestion
    # --------------------------------

    def insert_suggestion(self, index):

        if (
            index < 0
            or index >= len(self.current_suggestions)
        ):
            return

        item = self.current_suggestions[index]

        text = self.input_box.toPlainText()

        word = self.format_suggestion(item)

        if item["mode"] == "medical":

            start = item["replace_start"]
            end = item["replace_end"]

            prefix = text[:start]
            suffix = text[end:]

            updated_text = (
                prefix
                + capitalize_text(prefix + word)[len(capitalize_text(prefix)):]
                + suffix
            )

            if not suffix:
                updated_text += " "

        elif item["mode"] == "completion":

            match = re.search(
                r"[a-zA-Z0-9']+$",
                text
            )

            if match:

                updated_text = (
                    text[:match.start()]
                    + word
                    + " "
                )

            else:

                updated_text = text + word + " "

        else:

            updated_text = (
                text.rstrip()
                + " "
                + word
                + " "
            )

        updated_text = capitalize_text(updated_text)

        blocker = QSignalBlocker(self.input_box)

        self.input_box.setPlainText(updated_text)

        cursor = self.input_box.textCursor()

        cursor.movePosition(
            cursor.MoveOperation.End
        )

        self.input_box.setTextCursor(cursor)

        del blocker

        self.selected_index = -1

        self.input_box.setFocus()

        self.update_suggestions()

    # --------------------------------
    # 13. Keyboard navigation
    # --------------------------------

    def handle_navigation_key(self, event):

        key = event.key()

        # DOWN: Select or move to next suggestion

        if key == Qt.Key.Key_Down:

            if self.current_suggestions:

                if self.selected_index == -1:

                    self.selected_index = 0

                elif self.selected_index < len(self.current_suggestions) - 1:

                    self.selected_index += 1

                self.highlight_selection()

                return True

        # RIGHT: Move to next suggestion

        if key == Qt.Key.Key_Right:

            if self.selected_index != -1:

                if self.selected_index < len(self.current_suggestions) - 1:

                    self.selected_index += 1

                self.highlight_selection()

                return True

        # LEFT: Move to previous suggestion

        if key == Qt.Key.Key_Left:

            if self.selected_index != -1:

                if self.selected_index > 0:

                    self.selected_index -= 1

                self.highlight_selection()

                return True

        # UP: Cancel selection

        if key == Qt.Key.Key_Up:

            if self.selected_index != -1:

                self.selected_index = -1

                self.highlight_selection()

                return True

        # ENTER: Insert selected suggestion

        if key in (
            Qt.Key.Key_Return,
            Qt.Key.Key_Enter
        ):

            if self.selected_index != -1:

                self.insert_suggestion(
                    self.selected_index
                )

                return True

        # ESCAPE: Cancel selection

        if key == Qt.Key.Key_Escape:

            if self.selected_index != -1:

                self.selected_index = -1

                self.highlight_selection()

                return True

        return False

    # --------------------------------
    # 14. Event filter
    # --------------------------------

    def eventFilter(self, watched, event):

        if watched == self.input_box:

            if event.type() == QEvent.Type.KeyPress:

                if self.handle_navigation_key(event):

                    return True

        return super().eventFilter(watched, event)

    # --------------------------------
    # 15. Main window keyboard support
    # --------------------------------

    def keyPressEvent(self, event):

        if self.handle_navigation_key(event):

            event.accept()
            return

        super().keyPressEvent(event)


# --------------------------------
# 16. Start application
# --------------------------------

if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = MedicalKeyboard()

    window.show()

    sys.exit(app.exec())