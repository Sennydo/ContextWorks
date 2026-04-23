from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QTextEdit,
    QVBoxLayout,
    QLabel,
    QWidget,
)
from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6 import QtCore, QtGui, QtWidgets

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("My App")
        self.setGeometry(100, 100, 800, 600)
        central = QWidget()
        layout = QVBoxLayout(central)

        self.text_edit = QTextEdit()
        self.title = QLabel()
        self.title.setText("Hello, world!")

        layout.addWidget(self.title)
        layout.addWidget(self.text_edit)

        self.setCentralWidget(central)

if __name__ == "__main__":
    app = QApplication([])
    window = MainWindow()
    window.show()
    app.exec()