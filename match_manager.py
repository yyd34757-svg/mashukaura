# -*- coding: utf-8 -*-
"""BR EVO match manager: manual tournament/match administration only.
Does not connect to Free Fire game servers or automate gameplay/XP farming.
"""
from __future__ import annotations
import json, os, secrets
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

BASE = Path(__file__).resolve().parent
DATA = BASE / 'data' / 'br_evo_matches.json'
HOST = os.getenv('MATCH_MANAGER_HOST', '127.0.0.1')
PORT = int(os.getenv('MATCH_MANAGER_PORT', '8765'))
ADMIN_TOKEN = os.getenv('MATCH_MANAGER_TOKEN', '')


def load_matches():
    DATA.parent.mkdir(parents=True, exist_ok=True)
    if not DATA.exists(): return []
    try:
        value = json.loads(DATA.read_text(encoding='utf-8'))
        return value if isinstance(value, list) else []
    except (OSError, json.JSONDecodeError): return []


def save_matches(items):
    DATA.parent.mkdir(parents=True, exist_ok=True)
    tmp = DATA.with_suffix('.tmp')
    tmp.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding='utf-8')
    tmp.replace(DATA)


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, payload, content_type='application/json; charset=utf-8'):
        body = payload if isinstance(payload, bytes) else json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(code); self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body))); self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers(); self.wfile.write(body)

    def authorized(self):
        if not ADMIN_TOKEN: return True
        return secrets.compare_digest(self.headers.get('X-Admin-Token', ''), ADMIN_TOKEN)

    def do_GET(self):
        if urlparse(self.path).path == '/':
            self.reply(200, PAGE.encode(), 'text/html; charset=utf-8'); return
        if urlparse(self.path).path == '/api/matches':
            if not self.authorized(): self.reply(401, {'error':'Unauthorized'}); return
            self.reply(200, load_matches()); return
        self.reply(404, {'error':'Not found'})

    def do_POST(self):
        if not self.authorized(): self.reply(401, {'error':'Unauthorized'}); return
        if urlparse(self.path).path != '/api/matches': self.reply(404, {'error':'Not found'}); return
        try:
            n = int(self.headers.get('Content-Length', '0'))
            if n < 2 or n > 20000: raise ValueError('Invalid request size')
            obj = json.loads(self.rfile.read(n))
            title = str(obj.get('title','')).strip()[:80]
            if not title: raise ValueError('Match title is required')
            mode = str(obj.get('mode','BR EVO')).strip()[:30]
            status = str(obj.get('status','Scheduled')).strip()
            if status not in ('Scheduled','Live','Completed','Cancelled'): raise ValueError('Invalid status')
            players = obj.get('players', [])
            if not isinstance(players, list): raise ValueError('Players must be a list')
            item = {'id': secrets.token_hex(5), 'title':title, 'mode':mode,
                    'status':status, 'scheduled_at':str(obj.get('scheduled_at',''))[:40],
                    'players':[str(x).strip()[:40] for x in players[:100] if str(x).strip()],
                    'room_note':str(obj.get('room_note',''))[:120],
                    'result':str(obj.get('result',''))[:500],
                    'created_at':datetime.now(timezone.utc).isoformat()}
            items=load_matches(); items.insert(0,item); save_matches(items)
            self.reply(201,item)
        except (ValueError, TypeError, json.JSONDecodeError) as e: self.reply(400, {'error':str(e)})

    def do_DELETE(self):
        if not self.authorized(): self.reply(401, {'error':'Unauthorized'}); return
        ident=urlparse(self.path).path.rsplit('/',1)[-1]
        items=load_matches(); kept=[x for x in items if x.get('id') != ident]
        if len(kept)==len(items): self.reply(404, {'error':'Match not found'}); return
        save_matches(kept); self.reply(200, {'deleted':ident})

    def log_message(self, fmt, *args): print('[match-manager] '+fmt%args)

PAGE = r'''<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>MASHUKAURA BR EVO Manager</title><style>
body{font:16px system-ui;background:#101827;color:#edf2f7;margin:0;padding:20px}main{max-width:850px;margin:auto}section{background:#1d293b;padding:18px;border-radius:14px;margin:14px 0}input,select,textarea,button{box-sizing:border-box;width:100%;padding:11px;margin:6px 0;border-radius:8px;border:1px solid #526078;background:#111c2c;color:#fff}button{background:#2563eb;border:0;font-weight:700;cursor:pointer}.match{border:1px solid #526078;padding:12px;border-radius:10px;margin:10px 0}.muted{color:#aab7ca;font-size:13px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:8px}@media(max-width:560px){.grid{grid-template-columns:1fr}}</style></head><body><main><h2>🎮 MASHUKAURA · BR EVO Match Manager</h2><p class="muted">Manual match/tournament administration. This tool does not join or play matches in-game.</p>
<section><h3>Create match</h3><input id="token" type="password" placeholder="Admin token (if configured)"><input id="title" placeholder="Match title"><div class="grid"><select id="mode"><option>BR EVO</option><option>Custom Room</option><option>Tournament</option></select><select id="status"><option>Scheduled</option><option>Live</option><option>Completed</option><option>Cancelled</option></select></div><input id="when" placeholder="Schedule (e.g. 2026-12-01 20:00)"><textarea id="players" placeholder="Player names/UIDs, one per line"></textarea><input id="room" placeholder="Room details note (do not put passwords here)"><textarea id="result" placeholder="Result / placement notes"></textarea><button onclick="createMatch()">Save match</button><p id="msg" class="muted"></p></section>
<section><h3>Matches</h3><button onclick="refresh()">Refresh</button><div id="list"></div></section></main><script>
const headers=()=>({'Content-Type':'application/json','X-Admin-Token':document.querySelector('#token').value});
async function refresh(){let r=await fetch('/api/matches',{headers:headers()});let d=await r.json();if(!r.ok){document.querySelector('#list').textContent=d.error||'Unable to load';return}let box=document.querySelector('#list');box.innerHTML='';d.forEach(m=>{let e=document.createElement('div');e.className='match';let h=document.createElement('b');h.textContent=m.title+' · '+m.mode;e.append(h);let p=document.createElement('p');p.textContent=m.status+' | '+(m.scheduled_at||'No schedule')+' | Players: '+m.players.length;e.append(p);let q=document.createElement('p');q.textContent=(m.players||[]).join(', ')+' '+(m.result||'');e.append(q);let b=document.createElement('button');b.textContent='Delete';b.onclick=async()=>{await fetch('/api/matches/'+m.id,{method:'DELETE',headers:headers()});refresh()};e.append(b);box.append(e)})}
async function createMatch(){let o={title:title.value,mode:mode.value,status:status.value,scheduled_at:when.value,players:players.value.split('\n'),room_note:room.value,result:result.value};let r=await fetch('/api/matches',{method:'POST',headers:headers(),body:JSON.stringify(o)});let d=await r.json();msg.textContent=r.ok?'Saved.':'Error: '+d.error;if(r.ok){title.value='';players.value='';room.value='';result.value='';refresh()}}
refresh();</script></body></html>'''

if __name__ == '__main__':
    print(f'BR EVO Match Manager: http://{HOST}:{PORT}')
    if not ADMIN_TOKEN: print('WARNING: set MATCH_MANAGER_TOKEN before exposing this service beyond localhost.')
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
