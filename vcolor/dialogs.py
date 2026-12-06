"""Modal dialogs for project and color editing."""

from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import QStandardPaths, Qt
from PySide6.QtGui import QColor, QGuiApplication
from PySide6.QtWidgets import (
    QColorDialog,
    QDialog,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from .color_utils import (
    ColorError,
    contrast_grade,
    contrast_ratio,
    format_color,
    parse_color,
    srgb_to_display_p3,
)
from .models import Project
from .palette_formats import EXPORT_FORMATS, ExportFormat
from .widgets import ColorPreview, ContrastPill, FormatComboBox


def run_dialog(dialog: QDialog) -> int:
    """Run a dialog, working around GNOME's attached-modal-dialog behavior.

    On Linux, GNOME/Mutter's ``attach-modal-dialogs`` option (enabled by
    default on Ubuntu) glues a modal dialog to its parent window: dragging
    the dialog moves the whole app, and the dialog is positioned over the
    parent instead of the screen. Detaching the transient parent prevents
    Mutter from attaching the dialog. It is still application-modal, and is
    centered on the screen (or on the app's monitor for multi-monitor setups).
    """
    if sys.platform.startswith("linux"):
        window = dialog.parentWidget()
        if window is not None:
            window = window.window()
        dialog.setParent(None)
        # setParent(None) turns the widget into a generic top-level window;
        # restore the dialog type so window managers keep treating it as one.
        dialog.setWindowFlag(Qt.WindowType.Dialog, True)

        # Wayland compositors own window placement, so this move is a no-op
        # there; it still centers the dialog on X11 and other Linux sessions.
        screen = (
            window.screen() if window is not None else QGuiApplication.primaryScreen()
        )
        if screen is not None:
            dialog.adjustSize()
            available = screen.availableGeometry()
            dialog.move(
                available.x() + (available.width() - dialog.width()) // 2,
                available.y() + (available.height() - dialog.height()) // 2,
            )

    return dialog.exec()


class ProjectDialog(QDialog):
    def __init__(
        self,
        parent: QWidget | None = None,
        *,
        title: str = "Create project",
        body: str = "Give this project a name. You can rename it later.",
        action: str = "Create project",
        name: str = "",
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setFixedWidth(430)
        self.setMinimumHeight(230)

        root = QVBoxLayout(self)
        root.setContentsMargins(26, 24, 26, 22)
        root.setSpacing(16)

        heading = QLabel(title)
        heading.setObjectName("DialogTitle")
        root.addWidget(heading)

        description = QLabel(body)
        description.setObjectName("DialogBody")
        description.setWordWrap(True)
        root.addWidget(description)

        field_label = QLabel("Project name")
        field_label.setObjectName("FieldLabel")
        root.addWidget(field_label)

        self.name_input = QLineEdit(name)
        self.name_input.setPlaceholderText("e.g. Website project")
        self.name_input.setMaxLength(80)
        self.name_input.returnPressed.connect(self._accept_if_valid)
        root.addWidget(self.name_input)

        self.error_label = QLabel("")
        self.error_label.setObjectName("ErrorLabel")
        self.error_label.setVisible(False)
        root.addWidget(self.error_label)

        root.addStretch(1)

        buttons = QHBoxLayout()
        buttons.setSpacing(10)
        buttons.addStretch(1)
        cancel = QPushButton("Cancel")
        cancel.setObjectName("SecondaryButton")
        cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel.clicked.connect(self.reject)
        buttons.addWidget(cancel)
        self.primary = QPushButton(action)
        self.primary.setObjectName("PrimaryButton")
        self.primary.setCursor(Qt.CursorShape.PointingHandCursor)
        self.primary.setDefault(True)
        self.primary.clicked.connect(self._accept_if_valid)
        buttons.addWidget(self.primary)
        root.addLayout(buttons)

        self.name_input.setFocus()
        self.name_input.selectAll()

    def _accept_if_valid(self) -> None:
        if not self.name_input.text().strip():
            self.error_label.setText("Enter a project name.")
            self.error_label.setVisible(True)
            self.name_input.setProperty("error", True)
            self.name_input.style().unpolish(self.name_input)
            self.name_input.style().polish(self.name_input)
            self.name_input.setFocus()
            return
        self.accept()

    def project_name(self) -> str:
        return self.name_input.text().strip()


class ColorDialog(QDialog):
    def __init__(
        self,
        parent: QWidget | None = None,
        *,
        title: str = "Add color",
        body: str = "Enter any color value, or open the picker. Naming the color is optional.",
        action: str = "Add color",
        name: str = "",
        hex_value: str = "",
        show_conversions: bool = True,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setFixedWidth(570)
        self.setMinimumHeight(610 if show_conversions else 480)

        self._initial_text = hex_value.strip()
        try:
            self._hex = parse_color(hex_value)
        except ColorError:
            self._hex = "#3b82f6"

        root = QVBoxLayout(self)
        root.setContentsMargins(26, 24, 26, 22)
        root.setSpacing(16)

        heading = QLabel(title)
        heading.setObjectName("DialogTitle")
        root.addWidget(heading)

        description = QLabel(body)
        description.setObjectName("DialogBody")
        description.setWordWrap(True)
        root.addWidget(description)

        editor_card = QFrame()
        editor_card.setObjectName("DialogCard")
        editor_layout = QHBoxLayout(editor_card)
        editor_layout.setContentsMargins(18, 18, 18, 18)
        editor_layout.setSpacing(20)

        self.preview = ColorPreview(self._hex)
        self.preview.clicked.connect(self._open_picker)
        editor_layout.addWidget(self.preview, 0, Qt.AlignmentFlag.AlignTop)

        fields = QVBoxLayout()
        fields.setSpacing(7)

        color_label = QLabel("Color value")
        color_label.setObjectName("FieldLabel")
        fields.addWidget(color_label)
        self.color_input = QLineEdit(self._initial_text)
        self.color_input.setPlaceholderText("e.g. #3b82f6, rgb(59, 130, 246), red")
        self.color_input.setMaxLength(80)
        self.color_input.textChanged.connect(self._on_color_changed)
        self.color_input.returnPressed.connect(self._accept_if_valid)
        fields.addWidget(self.color_input)

        name_label = QLabel("Name (optional)")
        name_label.setObjectName("FieldLabel")
        fields.addWidget(name_label)
        self.name_input = QLineEdit(name)
        self.name_input.setPlaceholderText("e.g. Ocean blue")
        self.name_input.setMaxLength(80)
        fields.addWidget(self.name_input)

        fields.addSpacing(8)

        pick_button = QPushButton("Pick color...")
        pick_button.setObjectName("SecondaryButton")
        pick_button.setCursor(Qt.CursorShape.PointingHandCursor)
        pick_button.clicked.connect(self._open_picker)
        fields.addWidget(pick_button)
        fields.addStretch(1)
        editor_layout.addLayout(fields, 1)

        root.addWidget(editor_card)

        self._conversion_values: dict[str, QLabel] = {}
        if show_conversions:
            conversions_card = QFrame()
            conversions_card.setObjectName("PreviewCard")
            conversions_layout = QVBoxLayout(conversions_card)
            conversions_layout.setContentsMargins(18, 16, 18, 16)
            conversions_layout.setSpacing(10)

            conversions_title = QLabel("Conversions")
            conversions_title.setObjectName("FieldLabel")
            conversions_layout.addWidget(conversions_title)

            grid = QGridLayout()
            grid.setHorizontalSpacing(20)
            grid.setVerticalSpacing(7)
            grid.setColumnStretch(1, 1)
            for row, label in enumerate(("RGB", "HSL", "OKLCH", "Display P3")):
                key_label = QLabel(label)
                key_label.setStyleSheet("font-size: 13px; color: #858585;")
                value_label = QLabel()
                value_label.setStyleSheet("font-size: 13px; color: #D2D2D2;")
                value_label.setTextInteractionFlags(
                    Qt.TextInteractionFlag.TextSelectableByMouse
                )
                grid.addWidget(key_label, row, 0)
                grid.addWidget(value_label, row, 1)
                self._conversion_values[label] = value_label
            conversions_layout.addLayout(grid)
            root.addWidget(conversions_card)

        contrast_row = QHBoxLayout()
        contrast_row.setSpacing(10)
        self._white_contrast = ContrastPill()
        self._black_contrast = ContrastPill()
        contrast_row.addWidget(self._white_contrast)
        contrast_row.addWidget(self._black_contrast)
        contrast_row.addStretch(1)
        root.addLayout(contrast_row)

        self.error_label = QLabel("")
        self.error_label.setObjectName("ErrorLabel")
        self.error_label.setVisible(False)
        root.addWidget(self.error_label)

        root.addStretch(1)

        buttons = QHBoxLayout()
        buttons.setSpacing(10)
        buttons.addStretch(1)
        cancel = QPushButton("Cancel")
        cancel.setObjectName("SecondaryButton")
        cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel.clicked.connect(self.reject)
        buttons.addWidget(cancel)
        self.primary = QPushButton(action)
        self.primary.setObjectName("PrimaryButton")
        self.primary.setCursor(Qt.CursorShape.PointingHandCursor)
        self.primary.setDefault(True)
        self.primary.clicked.connect(self._accept_if_valid)
        buttons.addWidget(self.primary)
        root.addLayout(buttons)

        self._update_preview(self._hex)
        self.color_input.setFocus()

    def _open_picker(self) -> None:
        picker = QColorDialog(QColor(self._hex), self)
        picker.setWindowTitle("Pick a color")
        if run_dialog(picker) == QDialog.DialogCode.Accepted:
            color = picker.selectedColor()
            if color.isValid():
                self.color_input.setText(color.name())
                self.color_input.setFocus()
                self.color_input.selectAll()

    def _on_color_changed(self, text: str) -> None:
        raw = text.strip()
        valid = False
        if raw:
            try:
                self._hex = parse_color(raw)
                valid = True
            except ColorError:
                valid = False

        self.color_input.setProperty("error", bool(raw) and not valid)
        self.color_input.style().unpolish(self.color_input)
        self.color_input.style().polish(self.color_input)
        if valid:
            self.error_label.setVisible(False)
            self._update_preview(self._hex)

    def _update_preview(self, value: str) -> None:
        self.preview.set_color(value)
        for label, key in (
            ("RGB", "RGB"),
            ("HSL", "HSL"),
            ("OKLCH", "OKLCH"),
        ):
            if label in self._conversion_values:
                self._conversion_values[label].setText(format_color(value, key))

        if "Display P3" in self._conversion_values:
            p3 = srgb_to_display_p3(value)
            gamut_note = "  (outside P3)" if p3.endswith(" *") else ""
            self._conversion_values["Display P3"].setText(
                p3.removesuffix(" *") + gamut_note
            )

        white_ratio = contrast_ratio(value, "#ffffff")
        black_ratio = contrast_ratio(value, "#000000")
        self._white_contrast.set_values("On white", white_ratio, contrast_grade(white_ratio))
        self._black_contrast.set_values("On black", black_ratio, contrast_grade(black_ratio))

    def _accept_if_valid(self) -> None:
        raw = self.color_input.text().strip()
        try:
            self._hex = parse_color(raw)
        except ColorError:
            self.error_label.setText(
                "Enter a valid color, for example #3b82f6, rgb(59, 130, 246), or red."
            )
            self.error_label.setVisible(True)
            self.color_input.setFocus()
            self.color_input.selectAll()
            return
        self.accept()

    def color_name(self) -> str:
        return self.name_input.text().strip() or "Untitled color"

    def color_hex(self) -> str:
        return self._hex


class ConfirmDialog(QDialog):
    def __init__(
        self,
        parent: QWidget | None,
        title: str,
        body: str,
        *,
        confirm_text: str = "Delete",
        danger: bool = True,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setFixedWidth(430)

        root = QVBoxLayout(self)
        root.setContentsMargins(26, 24, 26, 22)
        root.setSpacing(14)

        heading = QLabel(title)
        heading.setObjectName("DialogTitle")
        root.addWidget(heading)

        description = QLabel(body)
        description.setObjectName("DialogBody")
        description.setWordWrap(True)
        root.addWidget(description)
        root.addSpacing(4)

        buttons = QHBoxLayout()
        buttons.setSpacing(10)
        buttons.addStretch(1)
        cancel = QPushButton("Cancel")
        cancel.setObjectName("SecondaryButton")
        cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel.clicked.connect(self.reject)
        buttons.addWidget(cancel)
        confirm = QPushButton(confirm_text)
        confirm.setObjectName("DangerButton" if danger else "PrimaryButton")
        confirm.setCursor(Qt.CursorShape.PointingHandCursor)
        confirm.setDefault(True)
        confirm.clicked.connect(self.accept)
        buttons.addWidget(confirm)
        root.addLayout(buttons)

    @classmethod
    def ask(
        cls,
        parent: QWidget | None,
        title: str,
        body: str,
        *,
        confirm_text: str = "Delete",
        danger: bool = True,
    ) -> bool:
        dialog = cls(
            parent,
            title,
            body,
            confirm_text=confirm_text,
            danger=danger,
        )
        return run_dialog(dialog) == QDialog.DialogCode.Accepted


def _default_export_folder() -> Path:
    location = QStandardPaths.writableLocation(
        QStandardPaths.StandardLocation.DownloadLocation
    )
    if location:
        downloads = Path(location)
        if downloads.is_dir():
            return downloads
    return Path.home()


class ExportProjectsDialog(QDialog):
    """Pick projects, a palette format, and a destination folder."""

    def __init__(
        self,
        parent: QWidget | None,
        projects: list[Project],
        *,
        initial_folder: Path | None = None,
        initial_format: str = "json",
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Export projects")
        self.setModal(True)
        self.setFixedWidth(560)

        self._projects = list(projects)
        self._formats = {fmt.id: fmt for fmt in EXPORT_FORMATS}
        self._format = self._formats.get(initial_format, EXPORT_FORMATS[0])
        if initial_folder and Path(initial_folder).expanduser().is_dir():
            folder = Path(initial_folder).expanduser()
        else:
            folder = _default_export_folder()

        root = QVBoxLayout(self)
        root.setContentsMargins(26, 24, 26, 22)
        root.setSpacing(14)

        heading = QLabel("Export projects")
        heading.setObjectName("DialogTitle")
        root.addWidget(heading)

        description = QLabel(
            "Choose projects and a format. Each project is saved as its own "
            "palette file."
        )
        description.setObjectName("DialogBody")
        description.setWordWrap(True)
        root.addWidget(description)

        projects_header = QHBoxLayout()
        projects_header.setSpacing(8)
        projects_label = QLabel("Projects")
        projects_label.setObjectName("FieldLabel")
        projects_header.addWidget(projects_label)
        projects_header.addStretch(1)
        select_all = QPushButton("Select all")
        select_all.setObjectName("LinkButton")
        select_all.setCursor(Qt.CursorShape.PointingHandCursor)
        select_all.clicked.connect(lambda: self._set_all(True))
        projects_header.addWidget(select_all)
        clear = QPushButton("Clear")
        clear.setObjectName("LinkButton")
        clear.setCursor(Qt.CursorShape.PointingHandCursor)
        clear.clicked.connect(lambda: self._set_all(False))
        projects_header.addWidget(clear)
        root.addLayout(projects_header)

        self.project_list = QListWidget()
        self.project_list.setObjectName("ExportProjectList")
        self.project_list.setAccessibleName("Projects to export")
        self.project_list.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.project_list.setWordWrap(False)
        for project in self._projects:
            color_count = len(project.colors)
            suffix = f"{color_count} color{'s' if color_count != 1 else ''}"
            item = QListWidgetItem(f"{project.name}    ·    {suffix}")
            item.setToolTip(f"{project.name} · {suffix}")
            item.setData(Qt.ItemDataRole.UserRole, project.id)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            if color_count:
                item.setCheckState(Qt.CheckState.Checked)
            else:
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEnabled)
                item.setCheckState(Qt.CheckState.Unchecked)
                item.setToolTip("Add at least one color to export this project.")
            self.project_list.addItem(item)
        self.project_list.setFixedHeight(
            max(1, min(len(self._projects), 5)) * 38 + 16
        )
        self.project_list.itemChanged.connect(self._update_state)
        root.addWidget(self.project_list)

        self.summary_label = QLabel()
        self.summary_label.setObjectName("HintLabel")
        root.addWidget(self.summary_label)

        format_label = QLabel("Format")
        format_label.setObjectName("FieldLabel")
        root.addWidget(format_label)

        self.format_combo = FormatComboBox()
        self.format_combo.setAccessibleName("Export format")
        self.format_combo.setFixedWidth(508)
        for fmt in EXPORT_FORMATS:
            self.format_combo.addItem(fmt.label, fmt.id)
        format_index = self.format_combo.findData(self._format.id)
        if format_index >= 0:
            self.format_combo.setCurrentIndex(format_index)
        self.format_combo.currentIndexChanged.connect(self._update_state)
        root.addWidget(self.format_combo)

        folder_label = QLabel("Folder")
        folder_label.setObjectName("FieldLabel")
        root.addWidget(folder_label)

        folder_row = QHBoxLayout()
        folder_row.setSpacing(10)
        self.folder_input = QLineEdit(str(folder))
        self.folder_input.setAccessibleName("Export folder")
        self.folder_input.setPlaceholderText("Choose an export folder")
        self.folder_input.textChanged.connect(self._update_state)
        folder_row.addWidget(self.folder_input, 1)
        browse = QPushButton("Browse...")
        browse.setObjectName("SecondaryButton")
        browse.setCursor(Qt.CursorShape.PointingHandCursor)
        browse.clicked.connect(self._browse_folder)
        folder_row.addWidget(browse)
        root.addLayout(folder_row)

        note = QLabel(
            "Project names become file names. Existing files are never "
            "overwritten; duplicates get a numbered name."
        )
        note.setObjectName("HintLabel")
        note.setWordWrap(True)
        root.addWidget(note)

        self.error_label = QLabel("")
        self.error_label.setObjectName("ErrorLabel")
        self.error_label.setVisible(False)
        root.addWidget(self.error_label)

        buttons = QHBoxLayout()
        buttons.setSpacing(10)
        buttons.addStretch(1)
        cancel = QPushButton("Cancel")
        cancel.setObjectName("SecondaryButton")
        cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel.clicked.connect(self.reject)
        buttons.addWidget(cancel)
        self.primary = QPushButton("Export")
        self.primary.setObjectName("PrimaryButton")
        self.primary.setCursor(Qt.CursorShape.PointingHandCursor)
        self.primary.setDefault(True)
        self.primary.clicked.connect(self._accept_if_valid)
        buttons.addWidget(self.primary)
        root.addLayout(buttons)

        self._update_state()
        self.project_list.setFocus()

    def _set_all(self, checked: bool) -> None:
        for index in range(self.project_list.count()):
            item = self.project_list.item(index)
            if item.flags() & Qt.ItemFlag.ItemIsEnabled:
                item.setCheckState(
                    Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked
                )

    def _browse_folder(self) -> None:
        start = self.folder_input.text().strip() or str(_default_export_folder())
        folder = QFileDialog.getExistingDirectory(
            self, "Choose export folder", start
        )
        if folder:
            self.folder_input.setText(folder)

    def _selected_items(self) -> list[QListWidgetItem]:
        return [
            item
            for index in range(self.project_list.count())
            if (item := self.project_list.item(index)).checkState()
            == Qt.CheckState.Checked
        ]

    def _update_state(self) -> None:
        count = len(self._selected_items())
        self.summary_label.setText(
            f"{count} project{'s' if count != 1 else ''} selected"
        )
        self.primary.setText(
            f"Export {count} project{'s' if count != 1 else ''}"
            if count
            else "Export"
        )
        self.primary.setEnabled(
            count > 0 and bool(self.folder_input.text().strip())
        )
        self.error_label.setVisible(False)

    def _accept_if_valid(self) -> None:
        if not self._selected_items():
            self.error_label.setText("Select at least one project.")
            self.error_label.setVisible(True)
            return
        folder = self.export_folder()
        if not folder.is_dir():
            self.error_label.setText("Choose an existing folder.")
            self.error_label.setVisible(True)
            self.folder_input.setFocus()
            return
        self.accept()

    def selected_projects(self) -> list[Project]:
        selected_ids = {
            str(item.data(Qt.ItemDataRole.UserRole))
            for item in self._selected_items()
        }
        return [
            project for project in self._projects if project.id in selected_ids
        ]

    def export_folder(self) -> Path:
        raw = self.folder_input.text().strip()
        return Path(raw).expanduser() if raw else _default_export_folder()

    def export_format(self) -> ExportFormat:
        kind = str(self.format_combo.currentData())
        return self._formats.get(kind, EXPORT_FORMATS[0])
