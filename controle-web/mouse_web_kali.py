#!/usr/bin/env python3
"""Controle de mouse e teclado remoto para Kali Linux (X11), via navegador na LAN."""
import http.server, json, os, secrets, shutil, socket, subprocess, sys, threading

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

def cmd(*args):
    with LOCK:
        return subprocess.run(["xdotool", *map(str,args)], check=True, capture_output=True, text=True)

def install():
    if not os.getenv("DISPLAY"):
        sys.exit("ERRO: abra o terminal dentro do desktop gráfico X11 (DISPLAY ausente).")
    if os.getenv("XDG_SESSION_TYPE","").lower()=="wayland":
        sys.exit("ERRO: esta versão requer sessão X11; Wayland não é suportado.")
    if not shutil.which("xdotool"):
        if input("Instalar xdotool via sudo apt? [s/N] ").strip().lower()!="s":
            sys.exit("Instalação cancelada.")
        subprocess.run(["sudo","apt-get","update"],check=True)
        subprocess.run(["sudo","apt-get","install","-y","xdotool"],check=True)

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
                cmd("mousemove_relative","--",round(dx*1100),round(dy*850))
            elif a=="click":
                b=str(d.get("button","1"))
                if b not in ("1","2","3"):raise ValueError("Botão inválido")
                cmd("click","--repeat",max(1,min(2,int(d.get("count",1)))),"--delay",90,b)
            elif a=="scroll":
                v=max(-12,min(12,int(d.get("amount",0))))
                for _ in range(abs(v)):cmd("click","4" if v<0 else "5")
            elif a=="type":
                t=d.get("text","")
                if not isinstance(t,str) or len(t)>4000:raise ValueError("Texto inválido ou muito longo")
                cmd("type","--clearmodifiers","--delay","0","--",t)
            elif a=="key":
                k=d.get("key","")
                if k=="CTRL+A":cmd("key","ctrl+a")
                elif k in {"Return","BackSpace","Tab","Escape","Delete","Left","Right","Up","Down"}:cmd("key",k)
                else:raise ValueError("Tecla não permitida")
            else:return self.reply(404,{"error":"Ação desconhecida"})
            self.reply(200,{"ok":True,"message":"Enviado"})
        except Exception as e:self.reply(400,{"error":str(e)[:400]})

def main():
    install()
    server=http.server.ThreadingHTTPServer(("0.0.0.0",PORT),Handler)
    print("\nMOUSE WEB KALI iniciado")
    print("Abra no navegador do celular, na mesma rede Wi-Fi:")
    print(f"http://{get_ip()}:{PORT}{BASE}/")
    print("Mantenha o link privado. Ctrl+C encerra o servidor.")
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()

if __name__=="__main__":main()
