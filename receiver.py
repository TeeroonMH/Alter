## Передел1ать под просто передачу соединения и пути файла для отправки и соеденения и фолдера для принятия

import os
import asyncio
import struct
import debug
import aiohttp
import aiofiles
from PyQt6.QtCore import QThread, pyqtSignal
from qasync import QEventLoop
import ecrypt_conn as ec

KEY = b"DKkHwahjQHNGMJMbz02C0we5WkJpo11o"
BUFFER_SIZE = 4096  # размер исходных данных для чтения из файла
class file(QThread):

    progress_updated = pyqtSignal(dict)
    

    def __init__(self, host: str, port: int, file_path: str, file_folder: str = ""):
        super().__init__()
        self.host = host
        self.port = port
        self.file_path = file_path
        self.save_dir = file_folder

    async def handle_client(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        """Обрабатывает одно подключение: принимает файл."""
        addr = writer.get_extra_info("peername")
        debug.log(f"Подключение от {addr}", "receiver")

        try:
            # 1. Получаем имя файла
            enc_name_len = struct.unpack("!I", await reader.readexactly(4))[0]
            enc_name = await reader.readexactly(enc_name_len)
            file_name = (await ec.decrypt_bytes(enc_name)).decode("utf-8")

            # 2. Получаем размер файла
            enc_size_len = struct.unpack("!I", await reader.readexactly(4))[0]
            enc_size = await reader.readexactly(enc_size_len)
            file_size = int.from_bytes(await ec.decrypt_bytes(enc_size), "big")

            debug.log(f"Приём файла: {file_name} ({file_size} байт)", "receiver")

            # Уникальное имя файла
            save_path = os.path.join(self.save_dir, file_name)
            base, ext = os.path.splitext(save_path)
            counter = 1
            while os.path.exists(save_path):
                save_path = f"{base}_{counter}{ext}"
                counter += 1

            # 3. Принимаем данные
            received = 0
            with open(save_path, "wb") as f:
                while received < file_size:
                    enc_chunk_len = struct.unpack("!I", await reader.readexactly(4))[0]
                    enc_chunk = await reader.readexactly(enc_chunk_len)
                    chunk = await ec.decrypt_bytes(enc_chunk)
                    f.write(chunk)
                    received += len(chunk)
                    debug.log(
                        f"Прогресс: {received}/{file_size} байт ({received/file_size*100:.1f}%)", "receiver", 1
                    )

                    progress_updated.emit({"received": received, "total": file_size})

            if received == file_size:
                debug.log(f"Файл сохранён: {save_path}", "receiver")
            else:
                debug.log(
                    f"Предупреждение: получено только {received} из {file_size} байт", "receiver"
                )
        except (asyncio.IncompleteReadError, ConnectionError) as e:
            debug.log(f"Соединение разорвано: {e}", "receiver")
        except Exception as e:
            debug.log(f"Ошибка при обработке клиента: {e}", "receiver")
        finally:
            writer.close()
            await writer.wait_closed()

    async def receive_file(self):
        """Запускает сервер, который сохраняет принятые файлы в save_dir."""
        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir, exist_ok=True)

        server = await asyncio.start_server(
            lambda r, w: self.handle_client(r, w, self.save_dir), "0.0.0.0", self.port
        )
        debug.log(f"Сервер запущен на порту {self.port}. Сохранение в {self.save_dir}", "receiver")
        async with server:
            await server.serve_forever()  # работает до остановки вручную
    
    def run(self):
        loop = QEventLoop(self)  # Специальный цикл для Qt
        asyncio.set_event_loop(loop)
        loop.run_until_complete(self.send_file())
