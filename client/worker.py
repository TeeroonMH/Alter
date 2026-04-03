import asyncio
import aiohttp
import aiofiles
from PyQt6.QtCore import QThread, pyqtSignal
from qasync import QEventLoop

class AsyncDownloader(QThread):
    progress_updated = pyqtSignal(dict)  # {downloaded, total, speed, eta}

    def __init__(self, url, filepath):
        super().__init__()
        self.url = url
        self.filepath = filepath

    async def download(self):
        async with aiohttp.ClientSession() as session:
            # Получаем размер файла
            async with session.head(self.url) as resp:
                total = int(resp.headers.get('Content-Length', 0))
            
            downloaded = 0
            async with aiofiles.open(self.filepath, 'wb') as f:
                async with session.get(self.url) as resp:
                    async for chunk in resp.content.iter_chunked(8192):
                        await f.write(chunk)
                        downloaded += len(chunk)
                        self.progress_updated.emit({
                            'downloaded': downloaded,
                            'total': total
                        })

    def run(self):
        loop = QEventLoop(self)  # Специальный цикл для Qt
        asyncio.set_event_loop(loop)
        loop.run_until_complete(self.download())