from datetime import datetime

def log(message = ""):
    with open('log.txt', 'a') as f:
        now = datetime.now()
        f.write(f"{now}: {message}" + '\n')
        
        
