import sys
from pathlib import Path

from PyQt6.QtCore import QObject, QThread, pyqtSignal, pyqtSlot
from PyQt6.QtWidgets import QApplication, QLabel, QMainWindow, QTextEdit, QVBoxLayout, QWidget

from app.front.components.context_sources_panel import ContextSourcesPanel
from app.utlis.googleCall import GoogleCall
from app.utlis.metadataHandle import handle_metadata


class ContextBuildWorker(QObject):
    finished = pyqtSignal(str, dict)
    error = pyqtSignal(str)

    def __init__(self, source_metadata: list[dict], text_cache: dict[str, str], user_question: str):
        super().__init__()
        self.source_metadata = source_metadata
        self.text_cache = text_cache
        self.user_question = user_question

    @pyqtSlot()
    def run(self):
        try:
            merged_cache = dict(self.text_cache)
            context_blocks: list[str] = []

            for metadata in self.source_metadata:
                absolute_path = metadata.get("absolute_path")
                if not absolute_path:
                    self.error.emit("A selected source is missing an absolute path.")
                    return

                source_text = merged_cache.get(absolute_path)
                if source_text is None:
                    source_text = handle_metadata(metadata)

                if not source_text:
                    self.error.emit(f"Failed to parse context from: {absolute_path}")
                    return

                source_text = str(source_text)
                merged_cache[absolute_path] = source_text

                file_name = metadata.get("file_name", Path(absolute_path).name)
                context_blocks.append(
                    f"--- Source: {file_name} ({absolute_path}) ---\n{source_text}"
                )

            combined_context = "\n\n".join(context_blocks)

            google_call = GoogleCall()
            response = google_call.google_call(self.user_question, context=combined_context)
            reply_text = google_call.print_response(response)
            if not reply_text:
                self.error.emit("Model call completed, but no response text was returned.")
                return

            self.finished.emit(reply_text, merged_cache)
        except Exception as exc:
            self.error.emit(f"Worker failed: {exc}")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Context")
        self.setGeometry(100, 100, 900, 700)

        self.source_metadata_list: list[dict] = []
        self.context_cache: dict[str, str] = {}
        self.worker_thread: QThread | None = None
        self.worker: ContextBuildWorker | None = None

        self._build_ui()
        self._wire_events()

    def _build_ui(self):
        central = QWidget()
        layout = QVBoxLayout(central)

        self.title_label = QLabel("Ask with local context")
        self.status_label = QLabel("Add files to begin.")
        self.question_input = QTextEdit()
        self.question_input.setPlaceholderText("Enter your question here")
        self.question_input.setMaximumHeight(120)

        self.sources_panel = ContextSourcesPanel()

        self.result_label = QLabel("Model response")
        self.result_output = QTextEdit()
        self.result_output.setReadOnly(True)

        layout.addWidget(self.title_label)
        layout.addWidget(self.status_label)
        layout.addWidget(self.question_input)
        layout.addWidget(self.sources_panel)
        layout.addWidget(self.result_label)
        layout.addWidget(self.result_output)

        self.setCentralWidget(central)

    def _wire_events(self):
        self.sources_panel.sourceAdded.connect(self._on_source_added)
        self.sources_panel.resetRequested.connect(self._on_reset_requested)
        self.sources_panel.buildRequested.connect(self._on_build_requested)

    def _on_source_added(self, metadata: dict):
        absolute_path = metadata.get("absolute_path")
        if not absolute_path:
            self.status_label.setText("Unable to add source: missing path metadata.")
            return

        path_obj = Path(absolute_path).resolve()
        normalized_path = str(path_obj)

        if any(item.get("absolute_path") == normalized_path for item in self.source_metadata_list):
            self.status_label.setText(f"Source already selected: {normalized_path}")
            return

        normalized_metadata = {
            "absolute_path": normalized_path,
            "directory": str(path_obj.parent),
            "file_name": metadata.get("file_name", path_obj.name),
            "extension": metadata.get("extension", path_obj.suffix).lower(),
        }
        self.source_metadata_list.append(normalized_metadata)
        self.sources_panel.add_source(normalized_metadata)
        self.status_label.setText(f"Added source: {normalized_metadata['file_name']}")

    def _on_reset_requested(self):
        self.source_metadata_list.clear()
        self.context_cache.clear()
        self.sources_panel.clear_sources()
        self.status_label.setText("Sources and cache reset.")
        self.result_output.clear()

    def _on_build_requested(self):
        if self.worker_thread and self.worker_thread.isRunning():
            self.status_label.setText("A context build is already running.")
            return

        if not self.source_metadata_list:
            self.status_label.setText("Add at least one file before asking.")
            return

        user_question = self.question_input.toPlainText().strip()
        if not user_question:
            self.status_label.setText("Enter a question before asking.")
            return

        sources_snapshot = [dict(item) for item in self.source_metadata_list]
        cache_snapshot = dict(self.context_cache)

        self.sources_panel.set_building(True)
        self.status_label.setText("Building context and calling Gemini...")

        self.worker_thread = QThread(self)
        self.worker = ContextBuildWorker(sources_snapshot, cache_snapshot, user_question)
        self.worker.moveToThread(self.worker_thread)

        self.worker_thread.started.connect(self.worker.run)
        self.worker.finished.connect(self._on_worker_finished)
        self.worker.error.connect(self._on_worker_error)
        self.worker.finished.connect(self.worker_thread.quit)
        self.worker.error.connect(self.worker_thread.quit)
        self.worker_thread.finished.connect(self._on_worker_thread_finished)
        self.worker_thread.finished.connect(self.worker.deleteLater)
        self.worker_thread.finished.connect(self.worker_thread.deleteLater)

        self.worker_thread.start()

    def _on_worker_finished(self, reply_text: str, merged_cache: dict):
        self.context_cache.update(merged_cache)
        self.result_output.setPlainText(reply_text)
        self.status_label.setText("Completed.")
        self.sources_panel.set_building(False)

    def _on_worker_error(self, error_text: str):
        self.result_output.setPlainText(f"Error: {error_text}")
        self.status_label.setText("Failed.")
        self.sources_panel.set_building(False)

    def _on_worker_thread_finished(self):
        self.worker = None
        self.worker_thread = None


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    app.exec()