# -*- coding: utf-8 -*-
"""
app.py — 纯 Python 零依赖本地 Web 应用入口

运行方式：
    python app.py
    python app.py --port 8080 --no-browser

功能说明：
- 启动 Python 内置 HTTP 服务器；
- 当浏览器访问首页 "/" 时，实时调用 Python (templates.build_html) 生成全部 17 幅 SVG 图表与 24 页网页并返回；
- 访问 "/assets/*" 时自动提供羊毛毡纹理与透明插画资源。
"""

from __future__ import annotations

import argparse
import mimetypes
import threading
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

from data_pipeline import ASSETS_DIR
from templates import build_html


class DataNewsHandler(BaseHTTPRequestHandler):
    """动态响应首页与静态资源请求的 Python HTTP 处理器。"""

    rendered_html: bytes = b""

    def do_GET(self) -> None:
        path = unquote(self.path.split("?", 1)[0])
        if path in ("/", "/index.html"):
            body = self.rendered_html or build_html().encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            self.wfile.write(body)
            return

        if path.startswith("/assets/"):
            rel = Path(path.lstrip("/")).name
            file_path = ASSETS_DIR / rel
            if file_path.is_file():
                data = file_path.read_bytes()
                ctype, _ = mimetypes.guess_type(str(file_path))
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", ctype or "application/octet-stream")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return

        self.send_error(HTTPStatus.NOT_FOUND, "Not Found")

    def log_message(self, fmt: str, *args) -> None:
        print(f"[Python Web] {self.address_string()} - {fmt % args}")


def run_server(host: str = "127.0.0.1", port: int = 8000, open_browser: bool = True) -> None:
    print("正在使用 Python 渲染 17 幅矢量可视化图表与 24 页数据新闻...")
    DataNewsHandler.rendered_html = build_html().encode("utf-8")
    server = ThreadingHTTPServer((host, port), DataNewsHandler)
    url = f"http://{host}:{port}/"
    print(f"Python 数据新闻服务已启动：{url}")
    print("按 Ctrl+C 可随时停止服务。")
    if open_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n服务已停止。")
    finally:
        server.server_close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="启动《育儿补贴第一年》Python 数据新闻本地服务")
    parser.add_argument("--host", default="127.0.0.1", help="监听地址（默认 127.0.0.1）")
    parser.add_argument("--port", type=int, default=8000, help="监听端口（默认 8000）")
    parser.add_argument("--no-browser", action="store_true", help="启动时不自动打开浏览器")
    args = parser.parse_args()
    run_server(host=args.host, port=args.port, open_browser=not args.no_browser)
