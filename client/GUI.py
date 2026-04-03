import sys
import pyautogui
import file_operations as fo

from PyQt6.QtWidgets import (
    QApplication, QLabel, QLineEdit, QListWidget,
    QProgressBar, QPushButton, QTextEdit, QVBoxLayout,
    QWidget, QHBoxLayout, QStackedLayout, QFileDialog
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

        self.downloader = None

    # Страницы

    def create_send_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        top_layout = QHBoxLayout()
        form_layout = QVBoxLayout()

        self.host = QLineEdit('0.0.0.0')
        form_layout.addWidget(self.host, alignment=Qt.AlignmentFlag.AlignLeft)

        self.port = QLineEdit('9090')
        form_layout.addWidget(self.port, alignment=Qt.AlignmentFlag.AlignLeft)

        file_button = QPushButton("Choose File")
        file_button.clicked.connect(self.attachfile)
        form_layout.addWidget(file_button, alignment=Qt.AlignmentFlag.AlignLeft)
        
        self.line_fpath = QLineEdit()
        self.line_fpath.setFixedSize(300,20)
        form_layout.addWidget(self.line_fpath, alignment=Qt.AlignmentFlag.AlignLeft)

        refresh_button = QPushButton("Refresh")
        refresh_button.clicked.connect(self.RefreshClientsButoon)
        form_layout.addWidget(refresh_button, alignment=Qt.AlignmentFlag.AlignRight)

        logList = QTextEdit()
        logList.setReadOnly(True)
        top_layout.addWidget(logList)

        clientsList = QListWidget()
        top_layout.addWidget(clientsList, alignment=Qt.AlignmentFlag.AlignRight)

        progress_layout = QHBoxLayout()

        self.progress_bar = QProgressBar()
        progress_layout.addWidget(self.progress_bar)

        self.progress_text = QLabel("...")
        progress_layout.addWidget(self.progress_text, alignment=Qt.AlignmentFlag.AlignRight)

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

    def attachfile(self): ## file choose dialog 
        self.file_path, _ = QFileDialog.getOpenFileName(self, "Choose file")
        if self.file_path:
            self.line_fpath.setText(self.file_path)
        else:
            self.line_fpath.setText("None")

    def fo_send(self, data):

        self.downloader = fo.Downloader(self.file_path, self.host.text(), self.port.text())
        self.downloader.progress_updated.connect(self.update_progress)
        self.downloader.start()  

    def update_progress(self, data):
        percent = int(data['downloaded'] / data['total'] * 100)
        self.progress_text.setText(f"{data['downloaded']} / {data['total']}")
        self.progress_bar.setValue(percent)

    def fo_get(self):
        
        pass



def startGUI():
    app = QApplication(sys.argv)

    window = MyApp()
    window.setWindowTitle("My PyQt6 App")
    window.resize(width - 200, height - 200)
    window.show()

    sys.exit(app.exec())
