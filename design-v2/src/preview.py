"""Локальный просмотр: python3 preview.py, затем http://localhost:8092.
POST mail.php уходит на рабочую почту сайта, ответ возвращается странице."""
import functools
import http.server
import pathlib
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent / 'dist'
MAIL = 'https://carolino.by/mail.php'


class Preview(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path.split('?', 1)[0] != '/mail.php':
            self.send_error(404)
            return
        length = int(self.headers.get('Content-Length', '0'))
        body = self.rfile.read(length)
        request = urllib.request.Request(MAIL, data=body, method='POST')
        request.add_header('Content-Type', self.headers.get('Content-Type', 'application/octet-stream'))
        request.add_header('Origin', 'https://carolino.by')
        request.add_header('Referer', 'https://carolino.by/')
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                self.reply(response.status, response.headers.get('Content-Type'), response.read())
        except urllib.error.HTTPError as error:
            self.reply(error.code, error.headers.get('Content-Type'), error.read())

    def reply(self, status, content_type, payload):
        self.send_response(status)
        self.send_header('Content-Type', content_type or 'text/plain; charset=UTF-8')
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(payload)


http.server.ThreadingHTTPServer(
    ('127.0.0.1', 8092),
    functools.partial(Preview, directory=str(ROOT)),
).serve_forever()
