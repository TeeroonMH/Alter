## Переделать под просто передачу соединения и пути файла для отправки и соеденения и фолдера для принятия

import os
import asyncio
import struct
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes
import debug
import aiohttp
import aiofiles
from PyQt6.QtCore import QThread, pyqtSignal
from qasync import QEventLoop

KEY = b"DKkHwahjQHNGMJMbz02C0we5WkJpo11o"
BUFFER_SIZE = 4096  # размер исходных данных для чтения из файла


async def encrypt_bytes(self, data: bytes) -> bytes:
    """Шифрование с добавлением IV в начало."""
    iv = get_random_bytes(AES.block_size)
    cipher = AES.new(KEY, AES.MODE_CBC, iv)
    ciphertext = cipher.encrypt(pad(data, AES.block_size))
    return iv + ciphertext

async def decrypt_bytes(self, encrypted_data: bytes) -> bytes:
    """Расшифровка (ожидается IV + ciphertext)."""
    iv = encrypted_data[: AES.block_size]
    ciphertext = encrypted_data[AES.block_size :]
    cipher = AES.new(KEY, AES.MODE_CBC, iv)
    return unpad(cipher.decrypt(ciphertext), AES.block_size)

async def send_file(self, host: str, port: int, file_path: str):
    """Подключается к получателю и отправляет файл."""
    if not os.path.isfile(file_path):
        debug.log(f"Ошибка: файл {file_path} не найден")
        return

    file_name = os.path.basename(file_path)
    file_size = os.path.getsize(file_path)

    try:
        reader, writer = await asyncio.open_connection(host, port)
    except Exception as e:
        debug.log(f"Не удалось подключиться к {host}:{port}: {e}")
        return

    debug.log(
        f"Подключено к {host}:{port}. Отправка {file_name} ({file_size} байт)"
    )

    try:
        # 1. Имя файла
        enc_name = await self.encrypt_bytes(file_name.encode("utf-8"))
        writer.write(struct.pack("!I", len(enc_name)))
        writer.write(enc_name)
        await writer.drain()

        # 2. Размер файла (8 байт, big-endian)
        size_bytes = file_size.to_bytes(8, "big")
        enc_size = await self.encrypt_bytes(size_bytes)
        writer.write(struct.pack("!I", len(enc_size)))
        writer.write(enc_size)
        await writer.drain()

        # 3. Данные файла
        sent = 0
        async with aiofiles.open(file_path, "rb") as f:
            while True:
                chunk = f.read(BUFFER_SIZE)

                if not chunk:
                    break
                enc_chunk = await self.encrypt_bytes(chunk)

                writer.write(struct.pack("!I", len(enc_chunk)))
                writer.write(enc_chunk)

                await writer.drain()
                sent += len(chunk)

                debug.log(
                    f"Прогресс: {sent}/{file_size} байт ({sent/file_size*100:.1f}%)"
                )

                self.progress_updated.emit({"downloaded": sent, "total": file_size})

        debug.log(f"Файл {file_name} успешно отправлен")
    except Exception as e:
        debug.log(f"Ошибка при отправке: {e}")
    finally:
        writer.close()
        await writer.wait_closed()

async def handle_client(
    self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter, save_dir: str
):
    """Обрабатывает одно подключение: принимает файл."""
    addr = writer.get_extra_info("peername")
    debug.log(f"Подключение от {addr}")

    try:
        # 1. Получаем имя файла
        enc_name_len = struct.unpack("!I", await reader.readexactly(4))[0]
        enc_name = await reader.readexactly(enc_name_len)
        file_name = (await self.decrypt_bytes(enc_name)).decode("utf-8")

        # 2. Получаем размер файла
        enc_size_len = struct.unpack("!I", await reader.readexactly(4))[0]
        enc_size = await reader.readexactly(enc_size_len)
        file_size = int.from_bytes(await self.decrypt_bytes(enc_size), "big")

        debug.log(f"Приём файла: {file_name} ({file_size} байт)")

        # Уникальное имя файла
        save_path = os.path.join(save_dir, file_name)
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
                chunk = await self.decrypt_bytes(enc_chunk)
                f.write(chunk)
                received += len(chunk)
                debug.log(
                    f"Прогресс: {received}/{file_size} байт ({received/file_size*100:.1f}%)"
                )

        if received == file_size:
            debug.log(f"Файл сохранён: {save_path}")
        else:
            debug.log(
                f"Предупреждение: получено только {received} из {file_size} байт"
            )
    except (asyncio.IncompleteReadError, ConnectionError) as e:
        debug.log(f"Соединение разорвано: {e}")
    except Exception as e:
        debug.log(f"Ошибка при обработке клиента: {e}")
    finally:
        writer.close()
        await writer.wait_closed()

async def receive_file(self, port: int, save_dir: str):
    """Запускает сервер, который сохраняет принятые файлы в save_dir."""
    if not os.path.exists(save_dir):
        os.makedirs(save_dir, exist_ok=True)

    server = await asyncio.start_server(
        lambda r, w: self.handle_client(r, w, save_dir), "0.0.0.0", port
    )
    debug.log(f"Сервер запущен на порту {port}. Сохранение в {save_dir}")
    async with server:
        await server.serve_forever()  # работает до остановки вручную


# Пример использования (для теста):
# asyncio.run(send_file('127.0.0.1', 9090, 'test.txt'))
# asyncio.run(receive_file(9090, './downloads'))