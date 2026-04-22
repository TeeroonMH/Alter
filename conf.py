import os, debug

def add(ConfigFile: str = "default", ConfigName: str = 'test', ConfigParam: str = "param"):
    try:
        checkDir()
        with open(f"./Alter/config/{ConfigFile}.conf", "a+") as f:
            f.write(f"{ConfigName}={''.join(map(str, ConfigParam))}\n")
    except Exception as e:
        debug.log(e, "configurator")

def remove(ConfigFile: str = "default", ConfigName: str = "test", ):
    try:
        checkDir()
        with open(f"./Alter/config/{ConfigFile}.conf") as f:
            lines = f.readlines()
        
        lines = [line for line in lines if not line.startswith(ConfigName + "=")]

        with open(f"./Alter/config/{ConfigFile}.conf", 'w') as f:
            f.writelines(lines)

    except Exception as e:
        debug.log(e, "configurator")

def change(ConfigFile: str = "default", ConfigName: str = "test", NewParam: str = "New Param"):
    try:
        checkDir()
        with open(f"./Alter/config/{ConfigFile}.conf") as f:

            lines = f.readlines()
            new_lines = []

            for line in lines:
                if line.startswith(ConfigName + "="):
                    line = f"{ConfigName}={''.join(NewParam)}\n"
                new_lines.append(line)
            
        with open(f"./Alter/config/{ConfigFile}.conf", "w") as f:
            f.writelines(new_lines)


    except Exception as e:
        debug.log(e, "configurator")

def search(ConfigFile: str = "default", ConfigName: str = 'test'):
    try:
        checkDir()
        with open(f"./Alter/config/{ConfigFile}.conf") as f:
            lines = f.readlines()
            for line in lines:
                if line.startswith(ConfigName + "="):
                    param = line.split("=", 1)[1]
                    return param
            return False
    except Exception as e:
        debug.log(e, "configurator")

def checkDir():
    if not os.path.exists("./Alter/config"):
        os.makedirs("./Alter/config")
