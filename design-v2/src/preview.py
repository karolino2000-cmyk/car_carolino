"""Локальный просмотр: python3 preview.py, затем http://localhost:8092. Формы уходят без PHP."""
import http.server,functools,pathlib
ROOT=pathlib.Path(__file__).resolve().parent.parent/'dist'
http.server.ThreadingHTTPServer(('127.0.0.1',8092),functools.partial(http.server.SimpleHTTPRequestHandler,directory=ROOT)).serve_forever()
