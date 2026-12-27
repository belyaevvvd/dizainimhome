"""python3 -m unittest server/test_bron.py"""
import http.client, importlib.util, json, os, socket, tempfile, threading, time, unittest
from pathlib import Path
spec = importlib.util.spec_from_file_location("bron", Path(__file__).with_name("bron.py")); bron = importlib.util.module_from_spec(spec); spec.loader.exec_module(bron)
L, T1, T2 = "AbCdEf123_-x", "a" * 20, "b" * 20

class Unix(http.client.HTTPConnection):
    def __init__(self, path): super().__init__("localhost"); self.p = path
    def connect(self): self.sock = socket.socket(socket.AF_UNIX); self.sock.settimeout(5); self.sock.connect(self.p)

class Bron(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory(); self.sock, self.db = self.d.name + "/s", self.d.name + "/b.db"
        self.srv = bron.Server(self.sock, bron.Store(self.db)); threading.Thread(target=self.srv.serve_forever, daemon=True).start()
    def tearDown(self): self.srv.shutdown(); self.srv.server_close(); self.d.cleanup()
    def ask(self, method, path, body=None, **h):
        c = Unix(self.sock); c.request(method, path, body if body is None or isinstance(body, (str, bytes)) else json.dumps(body), {"Content-Type": "application/json", **h}); r = c.getresponse(); t = r.read(); c.close()
        return r.status, json.loads(t) if t else None
    def test_bron_i_otmena(self):
        self.assertEqual(self.ask("GET", f"/bron/{L}"), (200, {"t": []}))
        self.assertEqual(self.ask("POST", f"/bron/{L}", {"k": "13325146", "t": T1}), (200, {"t": ["13325146"]}))
        self.assertEqual(self.ask("POST", f"/bron/{L}", {"k": "13325146", "t": T1})[0], 200, "повтор своего нажатия")
        self.assertEqual(self.ask("POST", f"/bron/{L}", {"k": "13325146", "t": T2}), (409, {"t": ["13325146"]}))
        self.assertEqual(self.ask("POST", f"/bron/{L}", {"k": "13325146", "t": T2, "x": 1})[0], 409, "чужую бронь снять нельзя")
        self.assertEqual(self.ask("POST", f"/bron/{L}", {"k": "13325146", "t": T1, "x": 1}), (200, {"t": []}))
        self.assertEqual(self.ask("POST", f"/bron/{L}", {"k": "13325146", "t": T2})[0], 200)
        self.assertEqual(self.ask("GET", "/bron/ZZZZZZZZZZZZ")[1], {"t": []}, "другой список не виден")
    def test_plohie_zaprosy(self):
        for p in ("/bron/", "/bron/korotko", "/bron/" + "a" * 23, f"/bron/{L}/x", f"/bron/{L}?a=1", "/", "/bron/../etc"): self.assertEqual(self.ask("GET", p)[0], 404, p); self.assertEqual(self.ask("POST", p, {"k": "1", "t": T1})[0], 404, p)
        for b in ("", "{", "[]", "1", '{"k":1,"t":"x"}', {"k": "1"}, {"k": "", "t": T1}, {"k": "a b", "t": T1}, {"k": "1", "t": "korotko"}, {"k": "1" * 25, "t": T1}, "x" * 600): self.assertEqual(self.ask("POST", f"/bron/{L}", b)[0], 400, b)
        self.assertEqual(self.ask("POST", f"/bron/{L}", {"k": "1", "t": T1}, Origin="https://evil.example")[0], 403)
        self.assertEqual(self.ask("POST", f"/bron/{L}", {"k": "1", "t": T1}, Origin="https://dizainimhome.ru")[0], 200)
        self.assertEqual(self.ask("GET", "/bron/zdorov"), (200, {"ok": 1}))
    def test_gonka(self):
        res = []; go = lambda i: res.append(self.ask("POST", f"/bron/{L}", {"k": "vaza", "t": f"{i:020d}"})[0]); th = [threading.Thread(target=go, args=(i,)) for i in range(40)]; [t.start() for t in th]; [t.join() for t in th]
        self.assertEqual((res.count(200), res.count(409)), (1, 39), "подарок достаётся одному")
    def test_predel_i_uborka(self):
        for i in range(bron.PER_LIST): self.srv.store.take(L, f"g{i}", T1)
        self.assertEqual(self.ask("POST", f"/bron/{L}", {"k": "eshche", "t": T1})[0], 429)
        self.srv.store.db.execute("UPDATE bron SET at = ?", (int(time.time()) - 401 * 86400,)); self.srv.store.clean_at = 0; self.ask("POST", "/bron/novyjspisok1", {"k": "1", "t": T1}); self.assertEqual(self.ask("GET", f"/bron/{L}")[1], {"t": []})
    def test_v_baze_net_propuskov(self):
        self.ask("POST", f"/bron/{L}", {"k": "1", "t": T1}); self.srv.store.db.execute("PRAGMA wal_checkpoint(FULL)"); self.assertNotIn(T1.encode(), Path(self.db).read_bytes())

if __name__ == "__main__": unittest.main()
