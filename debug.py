from datetime import datetime
import os

def log(message: str = "unknown error", filename: str = "None", type: int = 0):
    
    now = datetime.now()

    if not os.path.exists("./Alter/logs"):
        os.makedirs("./Alter/logs")
    
    if type == 0:
        with open(f'./Alter/logs/log_{str(now)[0:11]}.txt', 'a+') as f:
            f.write(f"[{now}] [{filename}]: {message}" + '\n')

    elif type == 1:
        with open(f'./Alter/logs/log_file_{str(now)[0:11]}.txt', 'a+') as f:
            f.write(f"[{now}] [{filename}]: {message}" + '\n')
        
