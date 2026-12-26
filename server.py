"""Run with python3 server.py. No Python packages required."""
import argparse
import ipaddress
import json
import mimetypes
from pathlib import Path
import socket
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from game import Room, Refused, check, process

ROOT = Path(__file__).resolve().parent
FILES = {'main.html', 'style.css', 'art.js', 'client.js', 'online.js', 'qrcode.js', 'LilitaOne.ttf'}
room = Room()
lock = threading.Lock()
links = {}


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    timeout = 10

    def log_message(self, *args):
        pass

    def reply(self, body, mime='application/json', status=200):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Content-Security-Policy', "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_GET(self):
        name = self.path.split('?')[0].removeprefix('/') or 'main.html'
        if name not in FILES:
            return self.reply({}, status=404)
        self.reply((ROOT / name).read_bytes(), mimetypes.guess_type(name)[0] or 'text/plain')

    def do_POST(self):
        try:
            n = int(self.headers.get('Content-Length', '0'))
            if self.path != '/api' or self.headers.get_content_type() != 'application/json' or not 0 < n <= 4096:
                self.close_connection = True
                return self.reply({}, status=400)
            data = json.loads(self.rfile.read(n))
            check(isinstance(data, dict))
            with lock:
                result = process(room, data, links)
        except Refused as e:
            return self.reply(dict(error=str(e)), status=409)
        except (ValueError, TypeError, OverflowError, RecursionError):
            return self.reply(dict(error='Invalid request.'), status=400)
        self.reply(result)


class ShowServer(ThreadingHTTPServer):
    request_queue_size = 64


def address():
    # Selecting a route on a UDP socket sends no packets.
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(('192.0.2.1', 80))
            return s.getsockname()[0]
    except OSError:
        return '127.0.0.1'


def announce(kind, base):
    with lock:
        links[kind] = base.rstrip('/') + '/'
    print(f'{kind} controllers  {base}/#join={room.invite}', flush=True)
    print(f'{kind} spectators   {base}/#watch={room.watch}', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8787)
    parser.add_argument('--ip', type=ipaddress.IPv4Address, help='Override the address in the local QR code')
    parser.add_argument('--no-open', action='store_true')
    parser.add_argument('--local-test', action='store_true', help='Bind only to loopback for solo testing')
    args = parser.parse_args()
    ip = '127.0.0.1' if args.local_test else str(args.ip or address())
    if ip == '127.0.0.1' and not args.local_test:
        print('No Wi-Fi address found. Use --ip with your laptop’s Wi-Fi IP for phone play.')
    with ShowServer(('127.0.0.1' if args.local_test else '0.0.0.0', args.port), Handler) as server:
        port = server.server_port
        base = f'http://127.0.0.1:{port}'
        host = f'{base}/main.html#host={room.host}'
        print(f'Private TV link    {host}', flush=True)
        announce('Wi-Fi', f'http://{ip}:{port}')
        print('Keep this window open. Press Ctrl+C to stop.', flush=True)
        try:
            if not args.no_open:
                webbrowser.open(host)
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
