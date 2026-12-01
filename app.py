import os, time, base64, random, json, codecs, signal, threading, requests, hmac, hashlib, re, sys, struct, socket, urllib3, string
from datetime import datetime
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

ex = False
sc = 0
failed = 0

aj = "accounts.json"
at = "accs.txt"
aa = {}

save_queue = []
save_lock = threading.Lock()
BATCH_SIZE = 10
REST_TIME = 2

TARGET_BIO = "[b][c]FFGLORY BOT BY :   YAZAN"

rl = {
    "BD": "bn", "IND": "hi", "PK": "ur", "SG": "en", "ID": "id",
    "ME": "ar", "VN": "vi", "TW": "zh", "CIS": "ru", "TH": "th",
    "EU": "en", "US": "en", "SAC": "es", "LK": "en", "BR": "pt"
}

def gen_pw():
    suffix = ''.join(random.choices(string.ascii_letters + string.digits, k=20))
    return f"FFGLORY-{suffix}"

def gn(prefix):
    clean_pfx = (prefix or "FFG").strip().rstrip("_")
    chars = string.ascii_uppercase + string.digits
    suffix = "".join(random.choices(chars, k=5))
    return f"{clean_pfx}_{suffix}"

def le():
    global aa
    if os.path.exists(aj):
        try:
            with open(aj, "r", encoding="utf-8") as f:
                aa = json.load(f)
        except Exception:
            aa = {}

def sa(uid, pw, nm, gid, rg):
    global aa
    try:
        aa[str(uid)] = pw
        tmp = aj + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(aa, f, indent=2)
        if os.path.exists(aj):
            os.replace(tmp, aj)
        else:
            os.rename(tmp, aj)
        with open(at, "a", encoding="utf-8") as f:
            f.write(f"{uid}|{pw}|{nm}|{gid}|{rg}\n")
    except Exception:
        pass

def _enc(h):
    d = bytes.fromhex(h)
    n = 16 - len(d) % 16
    d = d + bytes([n]) * n
    c = Cipher(algorithms.AES(bytes([89,103,38,116,99,37,68,69,117,104,54,37,90,99,94,56])),
               modes.CBC(bytes([54,111,121,90,68,114,50,50,69,51,121,99,104,106,77,37])),
               backend=default_backend()).encryptor()
    return (c.update(d) + c.finalize()).hex()

def _pk(d):
    n = 16 - len(d) % 16
    return d + bytes([n]) * n

def _vi(n):
    r = []
    while True:
        b = n & 0x7F; n >>= 7
        if n: b |= 0x80
        r.append(b)
        if not n: break
    return bytes(r)

def _pf(k, v):
    if isinstance(v, bool): return _vi((k << 3) | 0) + _vi(1 if v else 0)
    if isinstance(v, int): return _vi((k << 3) | 0) + _vi(v)
    if isinstance(v, str):
        e = v.encode(); return _vi((k << 3) | 2) + _vi(len(e)) + e
    if isinstance(v, (bytes, bytearray)):
        e = bytes(v); return _vi((k << 3) | 2) + _vi(len(e)) + e
    return b""

def _bp(f): return b"".join(_pf(k, v) for k, v in f.items())

def _rv(b, o):
    v = 0; s = 0
    while o < len(b):
        x = b[o]; o += 1; v |= (x & 0x7f) << s
        if not (x & 0x80): break
        s += 7
    return v, o

def _parse(b):
    o = 0; out = {}
    while o < len(b):
        t, o = _rv(b, o); f, w = t >> 3, t & 7
        if w == 0: v, o = _rv(b, o)
        elif w == 2:
            l, o = _rv(b, o); v = b[o:o+l]; o += l
        elif w == 5: v = b[o:o+4]; o += 4
        elif w == 1: v = b[o:o+8]; o += 8
        else: break
        out.setdefault(f, []).append(v)
    return out

def _gv(f, n):
    v = f.get(n)
    if v is None: return None
    if isinstance(v, list): v = v[0]
    return v

def _dec(rb):
    if not rb: return None
    body = rb
    if len(rb) > 64:
        try:
            if 8 in _parse(rb): body = rb
            elif 8 in _parse(rb[64:]): body = rb[64:]
            else: body = rb[64:]
        except: body = rb[64:]
    try: f = _parse(body)
    except: return None
    jb = _gv(f, 8); ub = _gv(f, 10); ts = _gv(f, 21); kb = _gv(f, 22); ib = _gv(f, 23); acct = _gv(f, 1)
    if not isinstance(kb, bytes) or not isinstance(ib, bytes): return None
    tx = lambda v: v.decode("utf-8","ignore") if isinstance(v, bytes) else (str(v) if v is not None else "")
    return {"jwt": tx(jb), "url": tx(ub), "ts": ts if isinstance(ts, int) else None,
            "key": kb, "iv": ib, "account_uid": acct if isinstance(acct, int) else None}

def _hdr(jwt=None):
    return {"User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "Accept": "*/*", "Accept-Encoding": "identity",
            "X-GA-SV": str(int(time.time())),
            "Authorization": "Bearer " + jwt if jwt else "Bearer",
            "X-GA": "v1 1", "ReleaseVersion": "OB55",
            "Content-Type": "application/x-www-form-urlencoded",
            "X-Unity-Version": "2018.4.12f1",
            "Host": "loginbp.ppmainecoonghj.com"}

def _fields(at, oid, lang):
    return {
        3: time.strftime("%Y-%m-%d %H:%M:%S"),
        4: "free fire",
        5: 1,
        7: "1.132.9",
        8: "Android OS 14 / API-34 (UP1A.231005.007/V816.0.15.0.UNQMIXM)",
        9: "Handheld",
        10: "Grameenphone",
        11: "CarrierDataNetwork",
        12: 1666,
        13: 750,
        14: "352",
        15: "ARM64 FP ASIMD AES | 2400 | 8",
        16: 5563,
        17: "Mali-G57 MC2",
        18: "OpenGL ES 3.2 v1.r32p1-01eac0.0a0b917d9265b4c01be9925306306139",
        19: "Google|9cc73f7a-91f6-40f6-87ec-5b67e597eb8c",
        20: "59.152.5.188",
        21: lang or "en",
        22: oid,
        23: "8",
        24: "Handheld",
        25: "Xiaomi 2312DRAABI",
        26: "BD",
        29: at,
        30: 1,
        41: "Grameenphone",
        42: "Cellular",
        57: "7428b253defc164018c604a1ebbfebdf",
        60: 109685,
        61: 58294,
        62: 797,
        63: 18000,
        64: 58818,
        65: 109685,
        66: 58818,
        67: 109685,
        73: 2,
        74: "/data/app/~~cqQgpdMykLQEM3odipXatw==/com.dts.freefireth-G6e5yOt1dtuXG5Ambhj18g==/lib/arm64",
        76: 1,
        77: "b8e0cd5e295eee42f5860d3c86e483dd|/data/app/~~cqQgpdMykLQEM3odipXatw==/com.dts.freefireth-G6e5yOt1dtuXG5Ambhj18g==/base.apk",
        78: 3,
        79: 2,
        81: "64",
        83: "2019121229",
        85: 3,
        86: "OpenGLES2",
        87: 4095,
        88: 8,
        89: b"FwQVTgUPX1UaUllDDwcWCRBpWAUOUgsvA1snWlBaO1kFYg==",
        90: "Dhaka",
        91: "C",
        92: 8043,
        93: "android",
        94: "KqsHT4XbSZhqerDNUhjbS3DxG/4+I62zQU2tZFJN91kBUICAlZ5yujshLKvjlk/KiShfKfis8EeB1PMhFHIodWPncZC4fCHYF3TcTwNj95aWY/S3",
        95: 111207,
        96: '{"cur_rate":[60,90,120],"support_etc2":false}',
        97: 1,
        98: 1,
        99: "4",
        100: "4",
        102: "GQ]        e",
        103: 1,
        104: 45174,
        105: 1,
        106: "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|a4332cb1c1a84e51dd77441e4856ed5a",
        107: "1.9393e7b8e53e8aeb"
    }

def _login(at, oid, lang):
    try:
        pl = bytes.fromhex(_enc(_bp(_fields(at, oid, lang)).hex()))
        r = requests.post("https://loginbp.ppmainecoonghj.com/MajorLogin",
                          headers=_hdr(), data=pl, verify=False, timeout=15)
        if r.status_code != 200: return None
        a = _dec(r.content)
        if not a or not a["jwt"]: return None
        base = a["url"] or "https://clientbp.ppmainecoonghj.com"
        if not base.startswith("http"): base = "https://" + base
        base = base.rstrip("/")
        ld = None
        for h in [base, "https://clientbp.ppmainecoonghj.com"]:
            try:
                rr = requests.post(h + "/GetLoginData", headers=_hdr(a["jwt"]),
                                   data=pl, verify=False, timeout=15)
                if rr.status_code == 200 and rr.content:
                    ld = rr.content; base = h; break
            except Exception: continue
        if not ld: return None
        return {**a, "url": base, "login_data": ld, "payload": pl}
    except Exception: return None

def _bld(uid, jwt, ts, key, iv, mode="online"):
    ah = f"{int(uid):x}"
    if len(ah) > 16: return None
    ah = ah.zfill(16)
    enc = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).encryptor()
    enc = (enc.update(_pk(jwt.encode())) + enc.finalize()).hex()
    th = f"{int(ts):x}"
    if len(th) % 2: th = "0" + th
    tsz = f"{len(enc)//2:02x}"
    pd = "00000" if mode == "chat" else "0000000000000"
    return f"9015{ah}{th}{pd}{tsz}{enc}"

def _sock_tune(s):
    s.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
    try:
        s.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPIDLE, 30)
        s.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPINTVL, 10)
        s.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPCNT, 3)
    except Exception: pass

def _sess(host, port, state, uid, jwt, ts, key, iv, mode, tag):
    s = None; start = time.time()
    try:
        s = socket.create_connection((host, int(port)), timeout=15)
        s.settimeout(20); _sock_tune(s)
        ah = _bld(uid, jwt, ts, key, iv, mode)
        if not ah: return 0
        s.sendall(bytes.fromhex(ah))
        state["ready"] = True
        if tag == "ChaT": state["online"] = True
        else: state["online2"] = True
        last = time.time(); s.settimeout(3.0)
        while True:
            now = time.time()
            if now - last > 60.0: return now - start
            if now - last > 15.0:
                try:
                    s.sendall(bytes.fromhex(_bld(uid, jwt, ts, key, iv, mode))); last = time.time()
                except Exception: return time.time() - start
            try:
                data = s.recv(9999)
                if not data: return time.time() - start
                last = time.time()
            except socket.timeout: continue
            except (ConnectionResetError, ConnectionAbortedError, OSError): return time.time() - start
    except Exception: return time.time() - start
    finally:
        if tag == "ChaT": state["online"] = False
        else: state["online2"] = False
        state["ready"] = False
        try:
            if s: s.close()
        except: pass

def _chat(host, port, state, uid, jwt, ts, key, iv):
    while not ex:
        _sess(host, port, state, uid, jwt, ts, key, iv, "online", "ChaT")
        time.sleep(1.0)

def _online(host2, port2, state, uid, jwt, ts, key, iv):
    while not ex:
        _sess(host2, port2, state, uid, jwt, ts, key, iv, "chat", "OnLinE")
        time.sleep(1.0)

def _start(uid, ip, port, ip2, port2, jwt, ts, key, iv, state, stop):
    def _sp():
        t1 = threading.Thread(target=_chat, args=(ip, port, state, uid, jwt, ts, key, iv), daemon=True)
        t2 = threading.Thread(target=_online, args=(ip2, port2, state, uid, jwt, ts, key, iv), daemon=True)
        t1.start()
        t0 = time.time()
        while not state.get("ready") and time.time() - t0 < 20:
            if stop[0]: return None, None
            time.sleep(0.1)
        time.sleep(0.5); t2.start()
        return t1, t2
    t1, t2 = _sp()
    if not t1: return
    while not stop[0]:
        if not t1.is_alive() or not t2.is_alive():
            state["ready"] = False; state["online"] = False; state["online2"] = False
            t1, t2 = _sp()
            if not t1: return
        time.sleep(2)

def _claim_avatar(jwt, client_url, avatar_id=102000007):
    if not client_url.endswith("/"):
        client_url += "/"
    host = client_url.replace("https://", "").replace("http://", "").split("/")[0]
    payload = _bp({1: avatar_id, 2: 1})
    enc = bytes.fromhex(_enc(payload.hex()))
    headers = {
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Authorization": f"Bearer {jwt}",
        "X-GA": "v1 1",
        "ReleaseVersion": "OB55",
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1",
        "Host": host,
        "Content-Length": str(len(enc)),
    }
    try:
        r = requests.post(client_url + "ClaimAvatarProficiencyAward",
                          data=enc, headers=headers, verify=False, timeout=15)
        if r.status_code != 200:
            return None
        try:
            parsed = _parse(r.content)
            root = parsed.get(1)
            if isinstance(root, list):
                root = root[0]
            if isinstance(root, dict):
                f2 = root.get(2)
                if isinstance(f2, list):
                    f2 = f2[0]
                if isinstance(f2, dict):
                    return f2.get(1)
        except Exception:
            pass
        return None
    except Exception:
        return None


def _choose_head_pic(jwt, client_url, head_pic_id):
    if not client_url.endswith("/"):
        client_url += "/"
    host = client_url.replace("https://", "").replace("http://", "").split("/")[0]
    payload = _bp({1: head_pic_id})
    enc = bytes.fromhex(_enc(payload.hex()))
    headers = {
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Authorization": f"Bearer {jwt}",
        "X-GA": "v1 1",
        "ReleaseVersion": "OB55",
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1",
        "Host": host,
        "Content-Length": str(len(enc)),
    }
    try:
        r = requests.post(client_url + "ChooseHeadPic",
                          data=enc, headers=headers, verify=False, timeout=15)
        return r.status_code == 200
    except Exception:
        return False


def _update_bio(jwt, bio_url, max_retries=4):
    for attempt in range(max_retries):
        try:
            bio_headers = {
                "Expect": "100-continue",
                "X-Unity-Version": "2018.4.11f1",
                "X-GA": "v1 1",
                "ReleaseVersion": "OB55",
                "Content-Type": "application/x-www-form-urlencoded",
                "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 11; SM-A305F Build/RP1A.200720.012)",
                "Connection": "Keep-Alive",
                "Accept-Encoding": "gzip",
                "Authorization": f"Bearer {jwt}",
            }
            fields = {2: 17, 5: {}, 6: {}, 8: TARGET_BIO, 9: 1, 11: {}, 12: {}}
            enc = bytes.fromhex(_enc(_bp(fields).hex()))
            r = requests.post(bio_url, headers=bio_headers, data=enc, verify=False, timeout=12)
            if r.status_code == 200:
                return True
            time.sleep(random.uniform(0.3, 0.9) * (attempt + 1))
        except Exception:
            time.sleep(random.uniform(0.2, 0.7) * (attempt + 1))
    return False


def zbiii(region, prefix, base_pw, stop):
    for att in range(5):
        if stop[0]: return None
        try:
            s = requests.Session()
            pw = base_pw if base_pw else gen_pw()

            pr = json.dumps({"app_id": 100067, "client_type": 2, "password": pw, "source": 2},
                            separators=(",", ":"))
            sig = hmac.new("2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3".encode(),
                           pr.encode(), hashlib.sha256).hexdigest()
            hr = {"User-Agent": "GarenaMSDK/4.0.44(ASUS ;Android 13;en;%s;app 1.132.1 2019121229;)" % region,
                  "Accept": "application/json", "Authorization": "Signature %s" % sig,
                  "Content-Type": "application/json; charset=utf-8",
                  "Host": "100067.connect.garena.com"}
            rr = s.post("https://100067.connect.garena.com/api/v2/oauth/guest:register",
                        headers=hr, data=pr, timeout=12, verify=False)
            if rr.status_code != 200:
                if rr.status_code == 429: time.sleep(2 ** att)
                continue
            rj = rr.json()
            if rj.get("code") != 0: continue
            uid = rj["data"]["uid"]

            pt = json.dumps({"client_id": 100067,
                             "client_secret": "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3",
                             "client_type": 2,
                             "device_id": "02-%s" % hashlib.md5(str(uid).encode()).hexdigest()[:36],
                             "password": pw, "response_type": "token", "uid": uid},
                            separators=(",", ":"))
            ht = {"User-Agent": "GarenaMSDK/4.0.44(ASUS ;Android 13;en;%s;app 1.132.1 2019121229;)" % region,
                  "Accept": "application/json", "Content-Type": "application/json; charset=utf-8",
                  "Host": "100067.connect.garena.com"}
            rt = s.post("https://100067.connect.garena.com/api/v2/oauth/guest/token:grant",
                        headers=ht, data=pt, timeout=12, verify=False)
            if rt.status_code != 200: continue
            tj = rt.json()
            if tj.get("code") != 0: continue
            at = tj["data"]["access_token"]; oid = tj["data"]["open_id"]

            ks = [0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,
                  0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30]
            fld = codecs.decode("".join(chr(ord(oid[i]) ^ ks[i % len(ks)]) for i in range(len(oid)))
                                .encode("unicode_escape").decode("utf-8"), "unicode_escape").encode("latin1")

            name = gn(prefix)

            lang = rl.get(region.upper(), "en")
            pd = _bp({1: name, 2: at, 3: oid, 5: 102000007, 6: 4, 7: 1, 13: 1, 14: fld,
                      15: lang, 16: 1, 17: 1, 20: "1.132.6", 21: 1,
                      22: bytes.fromhex('474752450101010067020000a6a42db7bc5516876af3d1ba4adc337bac558af092eb3757d59d65c9323bba42c6593a48b74f33b2b5b3dc45cbd7ac02040db58f394045be4835213e12c35e5566445a5224f39d205fcf91c0e6bec797e7b3968ac00e90d7500b5865828a9d6f2091c3070f5319a130748e407ed57e6638974670ac045631b3d08c310cf1256cebcf1aed2d97d177534603d1c95d9c5d698340e797e72aa7ecc67a33122e48b0dfda050a1649586aca5e979be1fd9d99f48cd8cf59630e0ff60f67d4ed2ec4e5e7475970449a6c06329009ee0ce2567892587675781a31e4bb2774403b2f78e9811df2cb397fa602572266747704c6258077910902eb7420bcb4ab743d1610cddba9019e7867aaad3aa7ba9b04968064a409b66733f9f78c566a25ff478cba37a2ffe23203d4b05bceef826f174b0be7912d19432cc759325251fa094d70693fb672d6f9e799284081b3adb541dd8f27ef80dcf1e7f0ff30f2fd976659457ce41e175a2d6301b777981ccc16b9a8247abaab8de0867836c27de0146fe4d0e1fd39b86ba51f0b58601cfcbd7f6f3451fe4184b26ed44ac2f6f7bb4ce5d9a80f88c2cbfe7553e5ab97c8b028ae16b4f70f037753b8c229a6e5e9038fcbb9b4c2abb954894f8f2faf177bfdaab3b0ed537156633621d16b62d58ba4ebe518997c33e2304976ba6af9df7e7e34302c7910ae559c7e3d20a30d71c14f85c0e86f26291bbf18c2d9dfe9a908592eea4523e6c1e5d9bb5abfbebfccd5c4e136f9be777723e932b06c029df5125191000c90fde62a8e5f8fceb28648f0c69ec3037d09302b2ade908a20dbd42761ca449b2743fc362649e16235769d9fbd7f87cd64972b58d69c0441abb5d22ddc6ed059f7ac1bdbfaef8c60e64631809c5e08c7cb4074c8ce6170d94b411604986be4ae163a')})
            ep = bytes.fromhex(_enc(pd.hex()))
            s.post("https://loginbp.ppmainecoonghj.com/MajorRegister", headers=_hdr(), data=ep, verify=False, timeout=12)

            lr = _login(at, oid, lang)
            if not lr or not lr.get("jwt") or not lr.get("ts"): continue

            client_url = lr.get("url") or "https://clientbp.ppmainecoonghj.com"
            award_id = _claim_avatar(lr["jwt"], client_url, 102000007)
            head_pic_id = int(award_id) if award_id else 902000030
            _choose_head_pic(lr["jwt"], client_url, head_pic_id)

            bio_url = f"{client_url.rstrip('/')}/UpdateSocialBasicInfo"
            _update_bio(lr["jwt"], bio_url)

            gl = _parse(lr["login_data"])
            fa = _gv(gl, 14); ia = _gv(gl, 32)
            if not fa or not ia: continue
            try:
                fa = fa.decode() if isinstance(fa, bytes) else fa
                ia = ia.decode() if isinstance(ia, bytes) else ia
                ip, port = fa.split(":"); ip2, port2 = ia.split(":")
            except: continue
            aid = lr.get("account_uid") or 0
            st = {"online": False, "online2": False, "ready": False}
            sd = [False]
            th = threading.Thread(target=_start, args=(aid, ip, port, ip2, port2, lr["jwt"], lr["ts"], lr["key"], lr["iv"], st, sd), daemon=True)
            th.start()
            t0 = time.time()
            while not st.get("ready") and time.time() - t0 < 25:
                if stop[0]: sd[0] = True; return None
                time.sleep(0.1)
            if not st.get("ready"): sd[0] = True; continue
            return {"name": name, "uid": uid, "password": pw, "access_token": at,
                    "status": "ok", "account_id": str(aid), "state": st, "stop": sd,
                    "region": region}
        except Exception: pass
        time.sleep(0.3)
    return None

def _flush_batch(batch, stop):
    global ex
    if not batch:
        return
    for acc in batch:
        sa(acc["uid"], acc["password"], acc["name"],
           acc["account_id"], acc.get("region", "ME"))
    for acc in batch:
        try:
            if acc.get("stop"):
                acc["stop"][0] = True
        except Exception:
            pass
    if stop[0] or ex:
        return
    t0 = time.time()
    while time.time() - t0 < REST_TIME:
        if stop[0] or ex:
            return
        time.sleep(0.2)

def wk(region, prefix, target, stop, st):
    global sc, failed, save_queue
    while not ex:
        if sc >= target: break
        acc = zbiii(region, prefix, "", stop)
        if acc:
            with save_lock:
                sc += 1
                n = sc
                save_queue.append(acc)
            e = time.time() - st
            print(f" - Uid => {acc['uid']} | Pw => {acc['password']} | Name => {acc['name']}| Game Id => {acc['account_id']}| \033[97mGen => {n}")
            with save_lock:
                should_flush = (len(save_queue) >= BATCH_SIZE) or (sc >= target)
                batch_to_save = save_queue[:] if should_flush else []
                if should_flush:
                    save_queue.clear()
            if should_flush and batch_to_save:
                _flush_batch(batch_to_save, stop)
        else:
            with save_lock:
                failed += 1
        time.sleep(random.uniform(0.1, 0.3))

def main():
    global sc, failed

    try:
        from cfonts import render
        print(render('YAZAN', colors=['white', 'red'], align='center'))
    except Exception:
        print("\n\t\tYAZAN\n")

    le()

    region = input(" - Region : ").upper().strip()
    if not region:
        region = "ME"
    prefix = input(" - Name : ").strip() or "name"
    try:
        target = int(input(" - Count : ").strip() or "1")
    except ValueError:
        return

    st = time.time()

    WORKER_COUNT = 66
    W = WORKER_COUNT
    if target < W:
        W = max(1, target)

    stop = [False]

    def _sig(s=None, f=None):
        global ex
        ex = True
        stop[0] = True
        sys.exit(0)
    signal.signal(signal.SIGINT, _sig)
    signal.signal(signal.SIGTERM, _sig)

    threads = []
    for i in range(W):
        t = threading.Thread(target=wk, args=(region, prefix, target, stop, st), daemon=True)
        t.start()
        threads.append(t)

    for t in threads:
        t.join()

    e = time.time() - st
    print(f"\nCount => {sc} | Time => {int(e//60)}m {int(e%60)}s\033[0m")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
