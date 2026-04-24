from pathlib import Path

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QFileDialog, QHBoxLayout, QLabel, QPushButton, QWidget


class AddItemWidget(QWidget):
    """Reusable file picker row: 'Add file' label + plus button."""

    fileMetadataSelected = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self._wire_events()

    def _build_ui(self):
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)

        self.add_file_label = QLabel("Add file", self)
        self.add_button = QPushButton("+", self)
        self.add_button.setFixedWidth(32)
        self.add_button.setToolTip("Select a file")

        self.layout.addWidget(self.add_file_label)
        self.layout.addWidget(self.add_button)
        self.layout.addStretch()

    def _wire_events(self):
        self.add_button.clicked.connect(self._on_add_button_clicked)

    def _on_add_button_clicked(self):
        selected_file, _ = QFileDialog.getOpenFileName(
            self,
            "Choose a file",
            "",
            "All Files (*)",
        )

        if not selected_file:
            return

        metadata = self._extract_location_metadata(selected_file)
        self.fileMetadataSelected.emit(metadata)
        self.send_file_metadata_to_backend(metadata)

    def _extract_location_metadata(self, selected_file: str) -> dict:
        path_obj = Path(selected_file).resolve()
        return {
            "absolute_path": str(path_obj),
            "directory": str(path_obj.parent),
            "file_name": path_obj.name,
            "extension": path_obj.suffix,
        }

    def send_file_metadata_to_backend(self, metadata: dict):
        """Endpoint stub for future local backend handoff."""
        from app.utlis.metadataHandle import handle_metadata

        try:
            handle_metadata(metadata)
        except Exception as exc:
            print(f"Metadata handoff failed: {exc}")
