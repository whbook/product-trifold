"""仅在本机预览当前三折页，不缓存页面或素材。"""

import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


ROOT = Path(__file__).resolve().parent


class PreviewServer(ThreadingHTTPServer):
    # Windows 上禁止多个预览进程复用同一端口。
    allow_reuse_address = os.name != "nt"


class PreviewHandler(SimpleHTTPRequestHandler):
    def send_head(self):
        path = Path(self.translate_path(self.path)).resolve()
        if path.is_dir():
            path = (path / "index.html").resolve()
        if not (path == ROOT / "index.html" or path.is_relative_to(ROOT / "products")
                or path.is_relative_to(ROOT / "shared")) or not path.is_file():
            self.send_error(404)
            return None
        # 旧服务的缓存可能带有修改时间，不能让同一秒内的更新返回 304。
        del self.headers["If-Modified-Since"]
        return super().send_head()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


if __name__ == "__main__":
    handler = partial(PreviewHandler, directory=str(ROOT))
    with PreviewServer(("127.0.0.1", 8765), handler) as server:
        print("三折页预览：http://127.0.0.1:8765/ （Ctrl+C 停止）", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
