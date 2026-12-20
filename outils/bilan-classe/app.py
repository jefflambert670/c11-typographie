"""Loopback-only UI. PDFs are read in memory and never written to disk."""
from email.parser import BytesParser
from email.policy import default
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import secrets
import webbrowser

from analyse import ReportError, aggregate, markdown, parse_report

TOKEN = secrets.token_urlsafe(32)
MAX_BYTES = 50 * 1024 * 1024
HTML = Path(__file__).with_name('index.html').read_text()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass  # No access log, filenames or parser errors.

    def allowed(self):
        return self.headers.get('Host') == f'127.0.0.1:{self.server.server_port}'

    def respond(self, status, content, kind='application/json; charset=utf-8'):
        self.send_response(status)
        self.send_header('Content-Type', kind)
        self.send_header('Content-Length', str(len(content)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Content-Security-Policy', f"default-src 'none'; script-src 'nonce-{TOKEN}'; style-src 'nonce-{TOKEN}'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(content)

    def json(self, status, value):
        self.respond(status, json.dumps(value, ensure_ascii=False).encode())

    def do_GET(self):
        if not self.allowed() or self.path != '/':
            self.respond(404, b'')
            return
        self.respond(200, HTML.replace('__TOKEN__', TOKEN).encode(), 'text/html; charset=utf-8')

    def do_POST(self):
        origin = f'http://127.0.0.1:{self.server.server_port}'
        if not self.allowed() or self.path != '/analyser' or self.headers.get('Origin') != origin or not secrets.compare_digest(self.headers.get('X-C11-Token', ''), TOKEN):
            self.json(403, {'error': 'Cette demande doit venir de la fenêtre locale de l’outil.'})
            return
        try:
            length = int(self.headers.get('Content-Length', '0'))
            content_type = self.headers.get('Content-Type', '')
            if not 0 < length <= MAX_BYTES or not content_type.startswith('multipart/form-data;'):
                raise ReportError('Sélectionne des PDF, pour un total de moins de 50 Mo.')
            raw = self.rfile.read(length)
            message = BytesParser(policy=default).parsebytes(('Content-Type: ' + content_type + '\r\nMIME-Version: 1.0\r\n\r\n').encode() + raw)
            parts = [p for p in message.iter_parts() if p.get_param('name', header='content-disposition') == 'rapports']
            if not 1 <= len(parts) <= 200:
                raise ReportError('Choisis de 1 à 200 rapports PDF.')
            reports, errors = [], []
            for index, part in enumerate(parts, 1):
                try:
                    reports.append(parse_report(part.get_payload(decode=True) or b''))
                except ReportError as error:
                    errors.append(f'Fichier {index} : {error}')
            if errors:
                self.json(422, {'error': 'Le bilan n’a pas été créé. Retire ou remplace les fichiers indiqués.', 'details': errors})
                return
            result = aggregate(reports)
            self.json(200, {'markdown': markdown(result), 'rapports': result['rapports'], 'doublons': result['doublons']})
        except ReportError as error:
            self.json(422, {'error': str(error)})
        except Exception:
            self.json(422, {'error': 'Les fichiers n’ont pas pu être analysés. Utilise les rapports PDF originaux du site C11.'})


if __name__ == '__main__':
    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    url = f'http://127.0.0.1:{server.server_port}/'
    print('Bilan de classe C11, traitement sur cet ordinateur uniquement.', flush=True)
    print(url, flush=True)
    print('Pour arrêter l’outil : Ctrl+C dans cette fenêtre.', flush=True)
    if os.environ.get("C11_NO_BROWSER") != "1":
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
