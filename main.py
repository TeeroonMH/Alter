import GUI
import debug
import os, sys

class Alter():
    def __init__(self):
        self.linux = 0

    def start(self):
        self.checkOS()
        self.AlterStart()

    def AlterStart(self):
        try:
            debug.log(f"Try to start GUI...")
            GUI.startGUI()
        except Exception as e:
            debug.log(f"{e}")
    
    def checkOS(self):
        if sys.platform == "win32":
            self.linux = 0
        else:
            self.linux = 1
            os.environ["QT_QPA_PLATFORM"] = "wayland"

app = Alter()
app.start()



