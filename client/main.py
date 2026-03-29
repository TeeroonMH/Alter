import GUI
import debug

host = '0.0.0.0'
port = 9090

def main():
    try:
        GUI.startGUI()
    except Exception as e:
        debug.log(f"{e}")
               
main()


