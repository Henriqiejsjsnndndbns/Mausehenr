#!/usr/bin/env python3
"""Controle de mouse e teclado remoto para Kali Linux (X11), via navegador na LAN."""
import http.server, json, os, secrets, shutil, socket, subprocess, sys, threading, time

PORT = int(os.getenv("MOUSE_WEB_PORT", "8765"))
TOKEN = secrets.token_urlsafe(24)
BASE = "/" + TOKEN
LOCK = threading.Lock()
PAGE = r"""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>Mouse Web Kali</title><style>
*{box-sizing:border-box}body{background:#101722;color:#edf3fa;font:16px system-ui;margin:0;padding:16px}
main{max-width:700px;margin:auto}h2{font-size:21px}.pad{height:42vh;min-height:220px;border:2px solid #49617c;border-radius:18px;background:#1a2939;display:grid;place-items:center;touch-action:none;color:#c4d3e3}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:10px}
button{background:#2b4058;color:white;border:0;border-radius:11px;padding:14px 6px;font-weight:600}
textarea{width:100%;height:120px;background:#0a111a;color:white;border:1px solid #49617c;border-radius:12px;padding:12px;font:16px system-ui}
p{color:#aebdd0;font-size:14px}#status{color:#8fdaa8;min-height:20px}
</style><main><h2>Mouse Web Kali</h2><p>Arraste o dedo na área para mover a setinha do mouse.</p>
<div id="pad" class="pad">Área de controle do mouse</div>
<div class="grid">
<button onclick="clickM('1')">Clique esquerdo</button><button onclick="clickM('3')">Clique direito</button><button onclick="clickM('1',2)">Duplo clique</button>
<button onclick="clickM('2')">Clique do meio</button><button onclick="scrollM(-4)">Rolar ↑</button><button onclick="scrollM(4)">Rolar ↓</button>
</div><h2>Digitação remota</h2><p>Ative o modo em tempo real. Digite no celular e o texto será enviado ao notebook. Primeiro selecione no notebook o campo onde deseja escrever.</p>
<button id="toggle" onclick="toggleLive()">Digitação em tempo real: OFF</button>
<textarea id="txt" placeholder="Digite aqui no celular..."></textarea>
<div class="grid"><button onclick="sendText()">Enviar texto</button><button onclick="key('Return')">Enter</button><button onclick="key('BackSpace')">Apagar</button></div>
<p id="status">Conectado. Celular e notebook devem estar na mesma rede Wi-Fi.</p></main>
<script>
const base=location.pathname.replace(/\/$/,'');let last=null,live=false,previous='';
const status=document.getElementById('status');
async function req(a,d={}){try{let r=await fetch(base+'/api/'+a,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)});let j=await r.json();if(!r.ok)throw Error(j.error);status.textContent=j.message||'Enviado';}catch(e){status.textContent='Erro: '+e.message}}
const pad=document.getElementById('pad');
function point(e){let b=pad.getBoundingClientRect();return{x:(e.clientX-b.left)/b.width,y:(e.clientY-b.top)/b.height}}
pad.onpointerdown=e=>{pad.setPointerCapture(e.pointerId);last=point(e)};
pad.onpointermove=e=>{if(!last)return;let p=point(e),dx=p.x-last.x,dy=p.y-last.y;last=p;if(Math.abs(dx)+Math.abs(dy)>.0005)req('move',{dx,dy})};
pad.onpointerup=pad.onpointercancel=()=>last=null;
function clickM(button,count=1){req('click',{button,count})}
function scrollM(amount){req('scroll',{amount})}
function key(k){req('key',{key:k})}
function toggleLive(){live=!live;previous=document.getElementById('txt').value;document.getElementById('toggle').textContent='Digitação em tempo real: '+(live?'ON':'OFF')}
let timer;
document.getElementById('txt').addEventListener('input',e=>{if(!live)return;let now=e.target.value,old=previous;clearTimeout(timer);timer=setTimeout(async()=>{let i=0;while(i<old.length&&i<now.length&&old[i]===now[i])i++;let gone=old.slice(i),added=now.slice(i);if(!gone&&added)await req('type',{text:added});else if(!added&&gone.length<40){for(let n=0;n<gone.length;n++)await req('key',{key:'BackSpace'})}else{await req('key',{key:'CTRL+A'});if(now)await req('type',{text:now})}previous=now},100)});
function sendText(){req('type',{text:document.getElementById('txt').value})}
</script></html>"""

BACKEND = None
YDOTOOL_SOCKET = None

def run_input(args):
    with LOCK:
        if BACKEND == "x11":
            return subprocess.run(["xdotool", *map(str,args)], check=True, capture_output=True, text=True)
        env = os.environ.copy()
        env["YDOTOOL_SOCKET"] = YDOTOOL_SOCKET
        return subprocess.run(["ydotool", *map(str,args)], check=True, capture_output=True, text=True)

def detect_backend():
    session = os.getenv("XDG_SESSION_TYPE", "").lower()
    if session == "wayland" or os.getenv("WAYLAND_DISPLAY"):
        return "wayland"
    if session == "x11" or os.getenv("DISPLAY"):
        return "x11"
    sys.exit("ERRO: sessão gráfica não detectada. Abra o terminal no desktop.")

def socket_is_active(path):
    probe = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
    try:
        probe.connect(path)
        return True
    except OSError:
        return False
    finally:
        probe.close()

def start_wayland_daemon():
    global YDOTOOL_SOCKET
    runtime = os.getenv("XDG_RUNTIME_DIR")
    if not runtime:
        sys.exit("ERRO: XDG_RUNTIME_DIR ausente na sessão Wayland.")
    YDOTOOL_SOCKET = os.path.join(runtime, "mouse-web-ydotool.sock")
    env = os.environ.copy()
    env["YDOTOOL_SOCKET"] = YDOTOOL_SOCKET

    if socket_is_active(YDOTOOL_SOCKET):
        return

    print("Wayland usa /dev/uinput para criar mouse e teclado virtuais.")
    if os.geteuid() != 0:
        subprocess.run(["sudo", "-v"], check=True)
        daemon = ["sudo", "-n", "ydotoold"]
    else:
        daemon = ["ydotoold"]
    daemon += ["--socket-path", YDOTOOL_SOCKET, "--socket-perm", "0600",
               "--socket-own", str(os.getuid()) + ":" + str(os.getgid())]
    process = subprocess.Popen(daemon, stdin=subprocess.DEVNULL,
                               stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                               text=True, start_new_session=True)
    for _ in range(40):
        if process.poll() is not None:
            detail = process.stderr.read().strip() if process.stderr else ""
            sys.exit("ERRO ao iniciar ydotoold. Confira /dev/uinput. " + detail)
        if os.path.exists(YDOTOOL_SOCKET) and socket_is_active(YDOTOOL_SOCKET):
            return
        time.sleep(0.2)
    sys.exit("ERRO: ydotoold não criou o socket. Verifique as permissões de /dev/uinput.")

def install():
    global BACKEND
    session = os.getenv("XDG_SESSION_TYPE", "").lower()
    BACKEND = detect_backend()
    if BACKEND == "x11":
        if not shutil.which("xdotool"):
            if input("Instalar xdotool via sudo apt? [s/N] ").strip().lower() != "s":
                sys.exit("Instalação cancelada.")
            subprocess.run(["sudo", "apt-get", "update"], check=True)
            subprocess.run(["sudo", "apt-get", "install", "-y", "xdotool"], check=True)
        return
    missing = [p for p, binary in (("ydotool","ydotool"),("ydotoold","ydotoold")) if not shutil.which(binary)]
    if missing:
        print("Wayland precisa instalar: " + ", ".join(missing))
        if input("Instalar pelo apt agora? [s/N] ").strip().lower() != "s":
            sys.exit("Instalação cancelada.")
        subprocess.run(["sudo", "apt-get", "update"], check=True)
        for package in missing:
            result = subprocess.run(["sudo", "apt-get", "install", "-y", package])
            if result.returncode:
                sys.exit("Não foi possível instalar " + package + ". Instale pelo gerenciador do Kali.")
    if not os.path.exists("/dev/uinput"):
        print("O dispositivo /dev/uinput não existe. Vou tentar carregar o módulo do kernel.")
        if input("Executar sudo modprobe uinput agora? [s/N] ").strip().lower() != "s":
            sys.exit("Ative o módulo uinput e execute novamente.")
        subprocess.run(["sudo", "modprobe", "uinput"], check=True)
    if not os.path.exists("/dev/uinput"):
        sys.exit("ERRO: /dev/uinput continua ausente. Este kernel pode não oferecer o módulo uinput.")
    start_wayland_daemon()

def cmd(*args):
    return run_input(args)

def send_mouse_move(dx, dy):
    if BACKEND == "x11":
        cmd("mousemove_relative", "--", round(dx*1100), round(dy*850))
    else:
        cmd("mousemove", "-x", round(dx*1100), "-y", round(dy*850))

def send_click(button, count):
    if BACKEND == "x11":
        cmd("click", "--repeat", count, "--delay", 90, button)
    else:
        code = {"1":"0xC0", "3":"0xC1", "2":"0xC2"}[button]
        cmd("click", "--repeat", count, "--next-delay", 90, code)

def send_scroll(amount):
    if BACKEND == "x11":
        for _ in range(abs(amount)):
            cmd("click", "4" if amount < 0 else "5")
    else:
        cmd("mousemove", "-w", "-x", "0", "-y", amount)

def send_text(value):
    if BACKEND == "x11":
        cmd("type", "--clearmodifiers", "--delay", "0", "--", value)
    else:
        cmd("type", value)

def send_key(key):
    if BACKEND == "x11":
        cmd("key", "ctrl+a" if key == "CTRL+A" else key)
        return
    keycodes = {
        "Return":["28:1","28:0"], "BackSpace":["14:1","14:0"],
        "Tab":["15:1","15:0"], "Escape":["1:1","1:0"],
        "Delete":["111:1","111:0"], "Left":["105:1","105:0"],
        "Right":["106:1","106:0"], "Up":["103:1","103:0"],
        "Down":["108:1","108:0"], "CTRL+A":["29:1","30:1","30:0","29:0"]
    }
    cmd("key", *keycodes[key])

def get_ip():
    s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    try:
        s.connect(("1.1.1.1",80)); return s.getsockname()[0]
    except OSError: return "127.0.0.1"
    finally: s.close()

class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def reply(self,status,obj,ctype="application/json; charset=utf-8"):
        b=obj.encode() if isinstance(obj,str) else json.dumps(obj,ensure_ascii=False).encode()
        self.send_response(status);self.send_header("Content-Type",ctype);self.send_header("Content-Length",str(len(b)))
        self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff");self.end_headers();self.wfile.write(b)
    def do_GET(self):
        if self.path.rstrip("/") == BASE:self.reply(200,PAGE,"text/html; charset=utf-8")
        else:self.reply(404,{"error":"Não encontrado"})
    def do_POST(self):
        if not self.path.startswith(BASE+"/api/"):return self.reply(404,{"error":"Não encontrado"})
        try:
            n=int(self.headers.get("Content-Length","0"))
            if n<0 or n>12000:return self.reply(413,{"error":"Requisição muito grande"})
            d=json.loads(self.rfile.read(n) or b"{}");a=self.path[len(BASE+"/api/"):]
            if a=="move":
                dx=max(-1,min(1,float(d["dx"])));dy=max(-1,min(1,float(d["dy"])))
                send_mouse_move(dx, dy)
            elif a=="click":
                b=str(d.get("button","1"))
                if b not in ("1","2","3"):raise ValueError("Botão inválido")
                send_click(b, max(1,min(2,int(d.get("count",1)))))
            elif a=="scroll":
                v=max(-12,min(12,int(d.get("amount",0))))
                send_scroll(v)
            elif a=="type":
                t=d.get("text","")
                if not isinstance(t,str) or len(t)>4000:raise ValueError("Texto inválido ou muito longo")
                send_text(t)
            elif a=="key":
                k=d.get("key","")
                if k not in {"CTRL+A","Return","BackSpace","Tab","Escape","Delete","Left","Right","Up","Down"}:raise ValueError("Tecla não permitida")
                send_key(k)
            else:return self.reply(404,{"error":"Ação desconhecida"})
            self.reply(200,{"ok":True,"message":"Enviado"})
        except Exception as e:self.reply(400,{"error":str(e)[:400]})

def main():
    install()
    server=http.server.ThreadingHTTPServer(("0.0.0.0",PORT),Handler)
    print("\nMOUSE WEB KALI iniciado (" + BACKEND.upper() + ")")
    print("Abra no navegador do celular, na mesma rede Wi-Fi:")
    print(f"http://{get_ip()}:{PORT}{BASE}/")
    if BACKEND == "wayland": print("Backend Wayland: ydotool + ydotoold.")
    print("Mantenha o link privado. Ctrl+C encerra o servidor.")
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()

if __name__=="__main__":main()
