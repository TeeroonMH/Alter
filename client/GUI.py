import sys
import pyautogui
import file_operations as fo

from PyQt6.QtWidgets import (
    QApplication, QLabel, QLineEdit, QListWidget,
    QProgressBar, QPushButton, QVBoxLayout,
    QWidget, QHBoxLayout, QStackedLayout
)
from PyQt6.QtCore import Qt

width, height = pyautogui.size()


class MyApp(QWidget):

    def __init__(self):
        super().__init__()

        # Главный layout
        self.main_layout = QVBoxLayout(self)

        # Навигация
        self.nav_layout = QHBoxLayout()
        self.main_layout.addLayout(self.nav_layout)

        # Stack
        self.stack = QStackedLayout()
        self.main_layout.addLayout(self.stack)

        # Кнопки
        msg_button = QPushButton("Messanger")
        msg_button.clicked.connect(lambda: self.stack.setCurrentWidget(self.page_msg))
        self.nav_layout.addWidget(msg_button)

        sendFile_button = QPushButton("Send file")
        sendFile_button.clicked.connect(lambda: self.stack.setCurrentWidget(self.page_send))
        self.nav_layout.addWidget(sendFile_button)

        getFile_button = QPushButton("Get File")
        getFile_button.clicked.connect(lambda: self.stack.setCurrentWidget(self.page_get))
        self.nav_layout.addWidget(getFile_button)

        upgrade_button = QPushButton("Upgrade")
        upgrade_button.clicked.connect(lambda: self.stack.setCurrentWidget(self.page_upgrade))
        self.nav_layout.addWidget(upgrade_button)

        # Создаём страницы
        self.page_send = self.create_send_page()
        self.page_get = self.create_get_page()
        self.page_upgrade = self.create_upgrade_page()
        self.page_msg = self.create_msg_page()

        # Добавляем в stack
        self.stack.addWidget(self.page_send)
        self.stack.addWidget(self.page_get)
        self.stack.addWidget(self.page_upgrade)
        self.stack.addWidget(self.page_msg)

        # Стартовая страница
        self.stack.setCurrentWidget(self.page_msg)

    # Страницы

    def create_send_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        top_layout = QHBoxLayout()
        form_layout = QVBoxLayout()

        host = QLineEdit('0.0.0.0')
        form_layout.addWidget(host, alignment=Qt.AlignmentFlag.AlignLeft)

        port = QLineEdit('9090')
        form_layout.addWidget(port, alignment=Qt.AlignmentFlag.AlignLeft)

        refresh_button = QPushButton("Refresh")
        refresh_button.clicked.connect(self.RefreshClientsButoon)
        form_layout.addWidget(refresh_button, alignment=Qt.AlignmentFlag.AlignRight)

        logList = QListWidget()
        top_layout.addWidget(logList)

        clientsList = QListWidget()
        top_layout.addWidget(clientsList, alignment=Qt.AlignmentFlag.AlignRight)

        progress_layout = QHBoxLayout()

        progress_bar = QProgressBar()
        progress_layout.addWidget(progress_bar)

        progress_text = QLabel("...")
        progress_layout.addWidget(progress_text, alignment=Qt.AlignmentFlag.AlignRight)

        layout.addLayout(form_layout)
        form_layout.addLayout(top_layout)
        form_layout.addLayout(progress_layout)

        return page

    def create_get_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        layout.addWidget(QLabel("Get File Page"))

        return page

    def create_upgrade_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        layout.addWidget(QLabel("Upgrade Page"))

        return page

    def create_msg_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        layout.addWidget(QLabel("Messenger Page"))

        return page

    def RefreshClientsButoon(self):
        pass

    def fo_send(self):
        pass

    def fo_get(self):
        pass



def startGUI():
    app = QApplication(sys.argv)

    window = MyApp()
    window.setWindowTitle("My PyQt6 App")
    window.resize(width - 200, height - 200)
    window.show()

    sys.exit(app.exec())
