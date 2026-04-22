import sys
import sender, receiver, debug, threading, conf
import GitUpgrade as GitUp

from PyQt6.QtWidgets import (
    QApplication, QLabel, QLineEdit, QListWidget,
    QProgressBar, QPushButton, QTextEdit, QVBoxLayout,
    QWidget, QHBoxLayout, QStackedLayout, QFileDialog,
    QMessageBox
)
from PyQt6.QtCore import Qt, QTimer
import VLAN_checker as rc


class MyApp(QWidget):

    def __init__(self):
        super().__init__()
        debug.log("Initialization GUI...", "GUI")
        self.file_path = None
        self.port = 9090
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
        debug.log("Try to create send page...", "GUI")
        page = QWidget()
        layout = QVBoxLayout(page)

        
        top_layout = QHBoxLayout()
        form_layout = QVBoxLayout()
        text_layout = QHBoxLayout()
        text2_layout = QHBoxLayout()

        self.host_list = QLineEdit('127.0.0.1')
        text_layout.addWidget(self.host_list, alignment=Qt.AlignmentFlag.AlignLeft)

        host_text = QLabel("Host")
        text2_layout.addWidget(host_text, alignment=Qt.AlignmentFlag.AlignLeft)
        
        send_button = QPushButton("Send")
        send_button.clicked.connect(self.sendFile)
        text_layout.addWidget(send_button)

        form_layout.addLayout(text2_layout)
        form_layout.addLayout(text_layout)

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

        self.clientsList = QListWidget()
        self.clientsList.itemClicked.connect(self.checkSelected)
        top_layout.addWidget(self.clientsList, alignment=Qt.AlignmentFlag.AlignRight)

        progress_layout = QHBoxLayout()

        self.progress_bar = QProgressBar()
        progress_layout.addWidget(self.progress_bar)

        self.progress_text = QLabel("...")
        progress_layout.addWidget(self.progress_text, alignment=Qt.AlignmentFlag.AlignRight)

        layout.addLayout(form_layout)
        form_layout.addLayout(top_layout)
        form_layout.addLayout(progress_layout)
        debug.log("Successful created send page.", "GUI")
        return page

    def create_get_page(self):
        debug.log("Try to create get page...", "GUI")
        page = QWidget()
        layout = QVBoxLayout(page)
        
        top_layout = QHBoxLayout()
        form_layout = QVBoxLayout()
        text_layout = QHBoxLayout()
        text2_layout = QHBoxLayout()

        self.host = '0.0.0.0'
        
        send_button = QPushButton("Get")
        send_button.clicked.connect(self.getFile)
        text_layout.addWidget(send_button)

        form_layout.addLayout(text2_layout)
        form_layout.addLayout(text_layout)

        file_button = QPushButton("Choose Path")
        file_button.clicked.connect(self.attachPath)
        form_layout.addWidget(file_button, alignment=Qt.AlignmentFlag.AlignLeft)
        
        self.line_folder = QLineEdit()
        if conf.search(ConfigName="Folder_path"):
            self.line_folder.setText(conf.search(ConfigName="Folder_path"))
        self.line_folder.setFixedSize(300,20)
        form_layout.addWidget(self.line_folder, alignment=Qt.AlignmentFlag.AlignLeft)

        progress_layout = QHBoxLayout()

        self.progress_bar_get = QProgressBar()
        progress_layout.addWidget(self.progress_bar_get)

        self.progress_text_get = QLabel("...")
        progress_layout.addWidget(self.progress_text_get, alignment=Qt.AlignmentFlag.AlignRight)

        layout.addLayout(form_layout)
        form_layout.addLayout(top_layout)
        form_layout.addLayout(progress_layout)

        debug.log("Successful created get page.", "GUI")
        return page

    def create_upgrade_page(self):
        debug.log("Try to create update page...", "GUI")
        page = QWidget()
        layout = QVBoxLayout(page)

        checkup_button = QPushButton("Check upgrades")
        checkup_button.clicked.connect(self.upgrade)
        layout.addWidget(checkup_button)

        self.up_status = QLabel("Click on the button")
        layout.addWidget(self.up_status, alignment=Qt.AlignmentFlag.AlignTop)
        
        debug.log("Successful created upgrade page.", "GUI")
        return page

    def create_msg_page(self):
        debug.log("Try to create message page...", "GUI")
        page = QWidget()
        layout = QVBoxLayout(page)

        conf.search(ConfigName="Version")

        layout.addWidget(QLabel("Messenger Page"))
        debug.log("Successful created message page.", "GUI")
        return page
    
    def upgrade(self):
        self.up_status.setText("Check..")
        GitUp.download_and_install_update()
        


        

    def RefreshClientsButoon(self):

        self.clientsList.clear()

        self.peers = []

        def updateList():
            if self.peers:
                for peer in self.peers:
                    self.clientsList.addItem(peer)
        
        ## RadminVPN check
        debug.log("refresh clients list", "GUI")

        def worker():
            self.peers = rc.get_radmin_connections()

        t = threading.Thread(target=worker)
        t.daemon = True
        t.start()

        ## Tailscale Check
        pass

        # Add to List
        QTimer.singleShot(1000, updateList)

        

        

    def attachfile(self): ## file choose dialog 
        debug.log("open File Dialog", "GUI")
        self.file_path, _ = QFileDialog.getOpenFileName(self, "Choose file")
        if self.file_path:
            self.line_fpath.setText(self.file_path)
        else:
            self.line_fpath.setText("None")

    def sendFile(self, data):
        self.host = self.host_list.text()
        debug.log("Try to send file", "GUI")
        if self.host_list and self.port and self.file_path:
            self.downloader = sender.file(host=self.host_list.text(), port=self.port, file_path=self.file_path)
            self.downloader.progress_updated.connect(self.update_progress)
            self.downloader.start()
        else:
            self.ErrorBox(ErrorTextInf="Check 'port' , 'host' or file path")

    def update_progress(self, data):
        percent = int(data['downloaded'] / data['total'] * 100)
        self.progress_text.setText(f"{data['downloaded']} / {data['total']}")
        self.progress_bar.setValue(percent)

    def getFile(self):
        debug.log("Try to get file", "GUI")
        if self.host and self.port and self.file_path:
            self.downloader = receiver.file(host=self.host, port=self.port, file_path=self.file_path)
            self.downloader.progress_updated.connect(self.update_progress)
            self.downloader.start()
        else:
            self.ErrorBox(ErrorTextInf="Check 'port' , 'host' or file path")
        pass

    def attachPath(self): ## Path choose dialog 
            debug.log("open Path Dialog", "GUI")
            self.folder_path = QFileDialog.getExistingDirectory(self)
            if self.folder_path:
                self.line_folder.setText(self.folder_path)
                conf_path = conf.search(ConfigName="Folder_path")
                print(conf_path)
                if not conf_path:
                    conf.add(ConfigName="Folder_path", ConfigParam=f"{self.folder_path}")
                    print("1")
                elif conf_path != self.folder_path:
                    conf.change(ConfigName="Folder_path", NewParam=self.folder_path)
                    print("2")
                    
            else:
                self.line_folder.setText("None")

    def checkSelected(self, item):
        self.host_list.setText(item.text())
    
    def ErrorBox(self, ErrorText: str = "Error", ErrorTextInf: str = "something is wrong..."):
        debug.log(ErrorText, "ErrorBox")
        msgBox = QMessageBox(self)
        msgBox.setText(ErrorText)
        msgBox.setInformativeText(ErrorTextInf)
        msgBox.exec()




def startGUI():
    app = QApplication(sys.argv)

    window = MyApp()
    window.setWindowTitle("Alter")
    window.resize(800, 800)
    window.show()

    sys.exit(app.exec())
