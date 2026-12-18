"""Локальный просмотр: python3 preview.py, затем http://127.0.0.1:8092.
Если PHP установлен, mail.php выполняется им. Иначе отдаются только страницы.
"""
import functools
import http.server
import pathlib
import shutil
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent / 'dist'
php = shutil.which('php')
if php:
    raise SystemExit(subprocess.call([php, '-S', '127.0.0.1:8092', '-t', str(ROOT)]))

http.server.ThreadingHTTPServer(
    ('127.0.0.1', 8092),
    functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT)),
).serve_forever()
