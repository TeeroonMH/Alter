from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes
import asyncio, debug, conf

KEY = b"DKkHwahjQHNGMJMbz02C0we5WkJpo11o"

async def encrypt_bytes(data: bytes) -> bytes:
    """Шифрование с добавлением IV в начало."""
    iv = get_random_bytes(AES.block_size)
    cipher = AES.new(KEY, AES.MODE_CBC, iv)
    ciphertext = cipher.encrypt(pad(data, AES.block_size))
    return iv + ciphertext

async def decrypt_bytes(encrypted_data: bytes) -> bytes:
    """Расшифровка (ожидается IV + ciphertext)."""
    iv = encrypted_data[: AES.block_size]
    ciphertext = encrypted_data[AES.block_size :]
    cipher = AES.new(KEY, AES.MODE_CBC, iv)
    return unpad(cipher.decrypt(ciphertext), AES.block_size)

async def create_key():
    pass

async def ECDH():
    pass

async def file_ecn():
    pass