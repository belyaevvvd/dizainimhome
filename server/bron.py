#!/usr/bin/env python3
"""Бронь подарков в вишлисте dizainimhome.ru. Маленький сервис без сторонних библиотек, стоит за nginx на адресе /bron/.

Хранит четыре вещи: случайный номер списка, ключ подарка, отпечаток пропуска гостя и время брони.
Имён, адресов, названий подарков и IP в базе нет: список желаний лежит в ссылке у гостей, на сервер он не приходит.

GET  /bron/<номер>                  → {"t": [ключи занятых подарков]}
POST /bron/<номер> {"k", "t"}       → 200, подарок за гостем; 409, если его уже занял другой
POST /bron/<номер> {"k", "t", "x":1} → снять свою бронь (нужен тот же пропуск t)
GET  /bron/zdorov                   → {"ok": 1}, проверка, что сервис жив

Ставит его один раз deploy/add_bron.sh от root. Проверка: python3 -m unittest server/test_bron.py
"""
import hashlib, json, os, re, sqlite3, threading, time
from http.server import BaseHTTPRequestHandler
from socketserver import ThreadingMixIn, UnixStreamServer

DB = os.environ.get("BRON_DB", "/var/lib/dizainimhome-bron/bron.db")
SOCK = os.environ.get("BRON_SOCK", "/run/dizainimhome-bron/s.sock")
SITE = os.environ.get("BRON_SITE", "https://dizainimhome.ru")
PATH = re.compile(r"/bron/([A-Za-z0-9_-]{10,22})")
KEY, TOKEN = re.compile(r"[A-Za-z0-9_-]{1,24}"), re.compile(r"[A-Za-z0-9_-]{16,40}")
PER_LIST, TOTAL, KEEP_DAYS = 100, 2_000_000, 400

class Store:
    """Одно соединение и один замок: броней мало, а двойной брони быть не должно."""
    def __init__(self, path):
        self.lock = threading.Lock()
        self.db = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
        self.db.execute("PRAGMA journal_mode=WAL"); self.db.execute("PRAGMA synchronous=NORMAL")
        self.db.execute("CREATE TABLE IF NOT EXISTS bron (list TEXT NOT NULL, gift TEXT NOT NULL, token BLOB NOT NULL, at INTEGER NOT NULL, PRIMARY KEY (list, gift)) WITHOUT ROWID")
        self.db.execute("CREATE INDEX IF NOT EXISTS bron_at ON bron (at)")
        self.clean_at = 0
    def clean(self):
        now = int(time.time())
        if now - self.clean_at > 86400:
            self.clean_at = now; self.db.execute("DELETE FROM bron WHERE at < ?", (now - KEEP_DAYS * 86400,))
    def _taken(self, lst):
        return [r[0] for r in self.db.execute("SELECT gift FROM bron WHERE list = ? ORDER BY at", (lst,))]
    def taken(self, lst):
        with self.lock:
            return self._taken(lst)
    def take(self, lst, gift, token):
        h = hashlib.sha256(token.encode()).digest()
        with self.lock:
            self.clean()
            old = self.db.execute("SELECT token FROM bron WHERE list = ? AND gift = ?", (lst, gift)).fetchone()
            if old:
                return (200 if old[0] == h else 409), self._taken(lst)
            if self.db.execute("SELECT count(*) FROM bron WHERE list = ?", (lst,)).fetchone()[0] >= PER_LIST:
                return 429, []
            if self.db.execute("SELECT count(*) FROM bron").fetchone()[0] >= TOTAL:
                return 503, []
            self.db.execute("INSERT INTO bron VALUES (?, ?, ?, ?)", (lst, gift, h, int(time.time())))
            return 200, self._taken(lst)
    def free(self, lst, gift, token):
        with self.lock:
            n = self.db.execute("DELETE FROM bron WHERE list = ? AND gift = ? AND token = ?", (lst, gift, hashlib.sha256(token.encode()).digest())).rowcount
            return (200 if n else 409), self._taken(lst)

class Handler(BaseHTTPRequestHandler):
    server_version, sys_version, protocol_version, timeout = "bron", "", "HTTP/1.0", 10
    def log_message(self, *a): pass  # ничего не пишем в журнал: номера списков там не нужны
    def reply(self, code, data):
        body = json.dumps(data, separators=(",", ":")).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json; charset=utf-8"); self.send_header("Content-Length", str(len(body))); self.send_header("Cache-Control", "no-store"); self.end_headers()
        if self.command != "HEAD": self.wfile.write(body)
    def do_GET(self):
        if self.path == "/bron/zdorov": return self.reply(200, {"ok": 1})
        m = PATH.fullmatch(self.path)
        return self.reply(200, {"t": self.server.store.taken(m[1])}) if m else self.reply(404, {"e": "net"})
    do_HEAD = do_GET
    def do_POST(self):
        m = PATH.fullmatch(self.path)
        if not m: return self.reply(404, {"e": "net"})
        if self.headers.get("Origin", SITE) != SITE: return self.reply(403, {"e": "origin"})
        try:
            raw = self.rfile.read(max(0, min(4096, int(self.headers.get("Content-Length", "")))))
            q = json.loads(raw) if len(raw) <= 512 else None
            k, t = q["k"], q["t"]
            if not (isinstance(k, str) and isinstance(t, str) and KEY.fullmatch(k) and TOKEN.fullmatch(t)): raise ValueError
        except (ValueError, TypeError, KeyError):
            return self.reply(400, {"e": "zapros"})
        code, taken = (self.server.store.free if q.get("x") else self.server.store.take)(m[1], k, t)
        self.reply(code, {"t": taken})

class Server(ThreadingMixIn, UnixStreamServer):
    daemon_threads, request_queue_size, allow_reuse_address = True, 64, True
    def __init__(self, sock, store):
        if os.path.exists(sock): os.unlink(sock)
        super().__init__(sock, Handler); os.chmod(sock, 0o666); self.store = store
    def get_request(self):
        s, _ = super().get_request(); return s, ("nginx", 0)

if __name__ == "__main__":
    Server(SOCK, Store(DB)).serve_forever()
