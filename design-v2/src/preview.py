"""Локальный просмотр: python3 preview.py, затем http://localhost:8092. Заявки никуда не уходят."""
import http.server,functools,pathlib,re,sys
ROOT=pathlib.Path(__file__).resolve().parent.parent/'dist'
class H(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        b=self.rfile.read(int(self.headers['Content-Length'])); fail=b'FAIL500' in b
        for m in re.finditer(rb'name="([^"]+)"(?:; filename="([^"]+)")?[^\r]*\r\n(?:Content-Type[^\r]*\r\n)?\r\n(.*?)\r\n--',b,re.S):
            print('  ',m[1].decode(),'=',f'файл {m[2].decode()} {len(m[3])} байт' if m[2] else m[3].decode(),file=sys.stderr)
        if self.path.startswith('/send.php'):  # имитация send.php: JSON, как у настоящего
            body='{"ok":false,"error":"Письмо не отправилось (проверка FAIL500)."}' if fail else '{"ok":true}'
            self.send_response(502 if fail else 200); self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(body.encode()); return
        self.send_response(500 if fail else 200); self.end_headers(); self.wfile.write(b'' if fail else b'1')
http.server.ThreadingHTTPServer(('127.0.0.1',8092),functools.partial(H,directory=ROOT)).serve_forever()
