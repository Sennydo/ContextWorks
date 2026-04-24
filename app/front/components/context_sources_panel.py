from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.front.components.addItem import AddItemWidget


class ContextSourcesPanel(QWidget):
    sourceAdded = pyqtSignal(dict)
    resetRequested = pyqtSignal()
    buildRequested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self._wire_events()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.header_label = QLabel("Context sources", self)
        self.add_item = AddItemWidget(self)
        self.sources_list = QListWidget(self)

        controls_row = QHBoxLayout()
        self.reset_button = QPushButton("Reset sources", self)
        self.build_button = QPushButton("Ask with context", self)
        controls_row.addWidget(self.reset_button)
        controls_row.addStretch()
        controls_row.addWidget(self.build_button)

        layout.addWidget(self.header_label)
        layout.addWidget(self.add_item)
        layout.addWidget(self.sources_list)
        layout.addLayout(controls_row)

    def _wire_events(self):
        self.add_item.fileMetadataSelected.connect(self.sourceAdded.emit)
        self.reset_button.clicked.connect(self.resetRequested.emit)
        self.build_button.clicked.connect(self.buildRequested.emit)

    def add_source(self, metadata: dict):
        file_name = metadata.get("file_name", "Unknown file")
        absolute_path = metadata.get("absolute_path", "")
        self.sources_list.addItem(f"{file_name} - {absolute_path}")

    def clear_sources(self):
        self.sources_list.clear()

    def set_building(self, is_building: bool):
        self.build_button.setDisabled(is_building)
        self.reset_button.setDisabled(is_building)
