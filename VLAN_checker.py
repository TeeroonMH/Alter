import psutil
import debug
import socket
import subprocess
import re
import platform
from concurrent.futures import ThreadPoolExecutor

def get_radmin_connections():
    debug.log("Get Radmin IPs via ARP", "VLAN")

    try:
        # 🔹 Получаем ARP таблицу
        arp_output = subprocess.check_output("arp -a", shell=True, text=True)

        # 🔹 Парсим IP
        ips = set(re.findall(r"\d+\.\d+\.\d+\.\d+", arp_output))
        radmin_ips = [ip for ip in ips if ip.startswith("26.")]

        debug.log(f"ARP found: {' '.join(radmin_ips)}", "VLAN")

        # 🔹 Функция пинга
        param = "-n" if platform.system().lower() == "windows" else "-c"

        def ping(ip):
            try:
                result = subprocess.run(
                    ["ping", param, "1", "-w", "500", ip],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
                return result.returncode == 0
            except:
                return False

        # 🔹 Проверяем какие реально живые
        alive_ips = []

        def check(ip):
            if ping(ip):
                alive_ips.append(ip)
                debug.log(f"Alive: {ip}", "VLAN")

        with ThreadPoolExecutor(max_workers=30) as executor:
            for ip in radmin_ips:
                executor.submit(check, ip)

        debug.log(f"Final: {' '.join(alive_ips)}", "VLAN")
        return alive_ips

    except Exception as e:
        debug.log(e, "VLAN")
        return []

def is_port_open(peers: list = ('0.0.0.0'), port: int = 9090, timeout=1): ## WIP
    debug.log("Check access connections", "VLAN")
    try:
        access = []
        for ip in peers:
            # Создаем TCP сокет
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                # Устанавливаем время ожидания (в секундах)
                s.settimeout(timeout)
                # Пытаемся подключиться. 0 означает успех (порт открыт)
                result = s.connect_ex((ip, port))
                if result == 0:
                    access.append(ip)
        debug.log(f"Get: {" ".join(access)}")
        return access
    
    except Exception as e:
        debug.log(e, "VLAN")

