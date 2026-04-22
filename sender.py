#
import os
import asyncio
import struct
import debug
import aiohttp
import aiofiles
from PyQt6.QtCore import QThread, pyqtSignal
from qasync import QEventLoop
import ecrypt_conn as ec


BUFFER_SIZE = 4096  # размер исходных данных для чтения из файла
class file(QThread):

    progress_updated = pyqtSignal(dict)

    def __init__(self, host: str, port: int, file_path: str, file_folder: str = ""):
        super().__init__()
        self.host = host
        self.port = port
        self.file_path = file_path
        self.save_dir = file_folder

    async def send_file(self):

        """Подключается к получателю и отправляет файл."""
        if not os.path.isfile(self.file_path):
            debug.log(f"Ошибка: файл {self.file_path} не найден", "sender")
            return

        file_name = os.path.basename(self.file_path)
        file_size = os.path.getsize(self.file_path)

        try:
            reader, writer = await asyncio.open_connection(self.host, self.port)
        except Exception as e:
            debug.log(f"Не удалось подключиться к {self.host}:{self.port}: {e}", "sender")
            return

        debug.log(
            f"Подключено к {self.host}:{self.port}. Отправка {file_name} ({file_size} байт)", "sender"
        )

        try:
            # 1. Имя файла
            enc_name = await ec.encrypt_bytes(file_name.encode("utf-8"))
            writer.write(struct.pack("!I", len(enc_name)))
            writer.write(enc_name)
            await writer.drain()

            # 2. Размер файла (8 байт, big-endian)
            size_bytes = file_size.to_bytes(8, "big")
            enc_size = await ec.encrypt_bytes(size_bytes)
            writer.write(struct.pack("!I", len(enc_size)))
            writer.write(enc_size)
            await writer.drain()

            # 3. Данные файла
            sent = 0
            async with aiofiles.open(self.file_path, "rb") as f:
                while True:
                    chunk = f.read(BUFFER_SIZE)

                    if not chunk:
                        break
                    enc_chunk = await ec.encrypt_bytes(chunk)

                    writer.write(struct.pack("!I", len(enc_chunk)))
                    writer.write(enc_chunk)

                    await writer.drain()
                    sent += len(chunk)

                    debug.log(f"Прогресс: {sent}/{file_size} байт ({sent/file_size*100:.1f}%)", "sender", 1)

                    progress_updated.emit({"downloaded": sent, "total": file_size})

            debug.log(f"Файл {file_name} успешно отправлен", "sender")
        except Exception as e:
            debug.log(f"Ошибка при отправке: {e}", "sender")
        finally:
            writer.close()
            await writer.wait_closed()
    
    def run(self):
        loop = QEventLoop(self)  # Специальный цикл для Qt
        asyncio.set_event_loop(loop)
        loop.run_until_complete(self.send_file())



    # Пример использования (для теста):
    # asyncio.run(send_file('127.0.0.1', 9090, 'test.txt'))
    # asyncio.run(receive_file(9090, './downloads'))