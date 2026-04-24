import sys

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

from app.front.components.addItem import AddItemWidget

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Context")
        self.setGeometry(100, 100, 800, 600)
        central = QWidget()
        layout = QVBoxLayout(central)

        self.text_edit = QTextEdit()
        self.title = QLabel()
        self.content = QLabel()


        self.title.setText("Hello, world!")
        self.content.setText("Sub text")
        self.text_edit.setPlaceholderText("Enter your text here")
        self.text_edit.setMaximumHeight(100)
        self.text_edit.setMaximumWidth(int(0.3 * self.width()))
        self.addItem = AddItemWidget()

        layout.addWidget(self.title)
        layout.addWidget(self.text_edit)
        layout.addWidget(self.content)
        layout.addWidget(self.addItem)

        layout.setAlignment(QtCore.Qt.AlignmentFlag.AlignHCenter)

        self.setCentralWidget(central)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    app.exec()