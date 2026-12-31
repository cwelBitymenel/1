# pip install pywebview minecraft-launcher-lib
import base64, json, subprocess, time, webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import minecraft_launcher_lib as mll
import webview

NAZWA = "NOVA CLIENT"                      # nazwa klienta
CLIENT_ID = "WKLEJ_SWOJE_AZURE_CLIENT_ID"  # z portal.azure.com
REDIRECT = "http://localhost:8765"
WERSJA = "1.21.4"
FOLDER = Path.home() / ".nova_client"
FOLDER.mkdir(exist_ok=True)
SESJA = FOLDER / "sesja.json"  # token logowania: nikomu nie wysyłaj tego pliku


def zaloguj_w_przegladarce():
    url, state, verifier = mll.microsoft_account.get_secure_login_data(CLIENT_ID, REDIRECT)
    wynik = {}

    class Odbior(BaseHTTPRequestHandler):
        def do_GET(self):
            if "code=" in self.path or "error=" in self.path:
                wynik["url"] = REDIRECT + self.path
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write("Możesz wrócić do klienta.".encode())

        def log_message(self, *a):
            pass

    with HTTPServer(("localhost", 8765), Odbior) as serwer:
        serwer.timeout = 5
        webbrowser.open(url)
        koniec = time.time() + 180
        while "url" not in wynik and time.time() < koniec:
            serwer.handle_request()
    if "url" not in wynik:
        raise RuntimeError("Nie dokończono logowania")
    kod = mll.microsoft_account.parse_auth_code_url(wynik["url"], state)
    return mll.microsoft_account.complete_login(CLIENT_ID, None, REDIRECT, kod, verifier)


class Api:
    def __init__(self):
        self.konto = None
        self.okno_ = None

    def _zapisz(self, dane):
        self.konto = dane
        SESJA.write_text(json.dumps({"refresh": dane["refresh_token"]}))
        return {"nick": dane["name"]}

    def auto(self):
        try:
            token = json.loads(SESJA.read_text())["refresh"]
            return self._zapisz(mll.microsoft_account.complete_refresh(CLIENT_ID, None, REDIRECT, token))
        except Exception:
            return {}

    def login(self):
        try:
            return self._zapisz(zaloguj_w_przegladarce())
        except mll.exceptions.AccountNotOwnMinecraft:
            return {"blad": "To konto nie ma kupionego Minecrafta"}
        except mll.exceptions.AzureAppNotPermitted:
            return {"blad": "Twoja aplikacja Azure nie ma jeszcze zgody Mojang"}
        except Exception as e:
            return {"blad": f"Błąd logowania: {e}"}

    def logout(self):
        self.konto = None
        SESJA.unlink(missing_ok=True)

    def graj(self, ram):
        if not self.konto:
            return "Najpierw się zaloguj"
        try:
            mc = str(FOLDER / "minecraft")
            mll.install.install_minecraft_version(WERSJA, mc)
            opcje = {"username": self.konto["name"], "uuid": self.konto["id"],
                     "token": self.konto["access_token"], "jvmArguments": [f"-Xmx{int(ram)}G"]}
            subprocess.Popen(mll.command.get_minecraft_command(WERSJA, mc, opcje), cwd=mc)
            return "Gra uruchomiona"
        except Exception as e:
            return f"Błąd: {e}"

    def minimalizuj(self):
        self.okno_.minimize()

    def zamknij(self):
        self.okno_.destroy()


HTML = """<!doctype html><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;font-family:Segoe UI,sans-serif;color:#fff}
body{height:100vh;display:flex;overflow:hidden;background:TLO;background-size:cover}
nav{width:230px;background:#08102aee;padding:24px 12px;display:flex;flex-direction:column;gap:8px}
h2{font-style:italic;text-align:center;margin-bottom:24px}
button{border:1px solid #2b3d75;background:#0b1434e6;border-radius:12px;padding:14px 18px;font-size:16px;cursor:pointer;transition:.15s}
button:hover{transform:translateY(-2px);box-shadow:0 0 18px #1877ff88}
button:disabled{opacity:.5;cursor:wait}
nav button{text-align:left;border-color:transparent;background:none}
.main{background:linear-gradient(#1f8bff,#0755d9)!important;border-color:#5cb0ff}
main{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;position:relative}
h1{font-size:74px;font-style:italic;text-shadow:0 6px 0 #0a2a78,0 0 30px #1877ff;margin-bottom:20px}
main>.b{width:420px}
.gora{position:absolute;top:14px;right:14px;display:flex;gap:8px;align-items:center}
.gora button{padding:8px 14px}
.karta{position:absolute;right:18px;bottom:18px;background:#08102aee;border:1px solid #1877ff;border-radius:14px;padding:16px 22px;line-height:1.8}
#ust{display:none;text-align:center;background:#08102aee;padding:12px 20px;border-radius:12px}
</style>
<nav><h2>◆ NAZWA</h2>
<button class="main">⌂ Start</button>
<button onclick="ustawienia()">⚙ Ustawienia</button>
<button onclick="pywebview.api.zamknij()">⇥ Wyjście</button></nav>
<main>
<div class="gora pywebview-drag-region"><span id="nick">Niezalogowany</span>
<button id="konto" onclick="konto()">Zaloguj Premium</button>
<button onclick="pywebview.api.minimalizuj()">–</button>
<button onclick="pywebview.api.zamknij()">✕</button></div>
<h1>NAZWA</h1>
<button class="b main" id="graj" onclick="graj()">▶ Graj</button>
<button class="b" onclick="ustawienia()">⚙ Ustawienia</button>
<button class="b" onclick="pywebview.api.zamknij()">⇥ Wyjście</button>
<div id="ust">RAM: <b id="ile">4</b> GB<br><input id="ram" type="range" min="2" max="8" value="4" oninput="ile.textContent=this.value"></div>
<div id="info"></div>
<div class="karta"><b>ⓘ Informacje</b><br>Wersja klienta: v1.0.0<br>Minecraft: WERSJA</div>
</main>
<script>
let zalogowany=false;
const el=id=>document.getElementById(id);
function pokaz(w){zalogowany=!!w.nick;el('nick').textContent=w.nick?'● '+w.nick:'Niezalogowany';
el('konto').textContent=w.nick?'Wyloguj':'Zaloguj Premium';el('info').textContent=w.blad||''}
function ustawienia(){el('ust').style.display=el('ust').style.display==='block'?'none':'block'}
async function konto(){
 if(zalogowany){await pywebview.api.logout();return pokaz({})}
 el('konto').disabled=true;el('info').textContent='Dokończ logowanie w przeglądarce...';
 pokaz(await pywebview.api.login());el('konto').disabled=false}
async function graj(){
 el('graj').disabled=true;el('info').textContent='Przygotowuję grę (pierwszy raz potrwa dłużej)...';
 el('info').textContent=await pywebview.api.graj(el('ram').value);el('graj').disabled=false}
addEventListener('pywebviewready',async()=>pokaz(await pywebview.api.auto()))
</script>"""

if __name__ == "__main__":
    tlo = Path(__file__).with_name("tlo.png")  # opcjonalny własny screen jako tło
    css = (f"url(data:image/png;base64,{base64.b64encode(tlo.read_bytes()).decode()}) center"
           if tlo.exists() else "linear-gradient(#10184d,#4b3b8f 50%,#e8896a 68%,#14391f 69%,#07150d)")
    api = Api()
    api.okno_ = webview.create_window(
        NAZWA, html=HTML.replace("TLO", css).replace("NAZWA", NAZWA).replace("WERSJA", WERSJA),
        js_api=api, width=1200, height=700, frameless=True, easy_drag=False)
    webview.start()
