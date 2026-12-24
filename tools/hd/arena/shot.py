import sys,time,json,threading,http.server,functools,os
from playwright.sync_api import sync_playwright
R='/home/claude/doom-ball';N='/home/claude/npm/node_modules/three/'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8123),functools.partial(Q,directory=R));threading.Thread(target=srv.serve_forever,daemon=True).start()
VIEWS=json.loads(sys.argv[1]) if len(sys.argv)>1 else ["broadcast","action","splash"]
W_,H_=[int(x) for x in (sys.argv[2] if len(sys.argv)>2 else "1280x720").split('x')]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_page(viewport={'width':W_,'height':H_})
    def cdn(r):
        u=r.request.url
        f=N+('build/three.min.js' if 'three.min.js' in u else u.split('three@0.128.0/')[1]); r.fulfill(path=f,content_type='text/javascript')
    pg.route('**/cdnjs.cloudflare.com/**',cdn);pg.route('**/cdn.jsdelivr.net/**',cdn)
    log=[];pg.on('console',lambda m:log.append(m.text[:900]) if m.type in('error','warning') and 'GPU stall' not in m.text else None);pg.on('pageerror',lambda e:log.append('ERR '+str(e)[:600]))
    pg.add_init_script("window.__raf=[];window.requestAnimationFrame=f=>{window.__raf.push(f);return 1};window.HDSTEP=t=>{const q=window.__raf;window.__raf=[];q.forEach(f=>f(t))};")
    pg.goto('http://127.0.0.1:8123/index.html'); 
    t0=time.time()
    try: pg.evaluate("()=>{window.__k=setInterval(()=>{if(window.HDA&&HDA.ready)clearInterval(window.__k);else HDSTEP(performance.now())},300)}");pg.wait_for_function('window.HDA&&(HDA.ready&&Object.values(MODELS).every(m=>m.scene||m.failed))',timeout=150000,polling=500)
    except Exception as e: print('NOT READY','\n'.join(dict.fromkeys(log))[:5000]); sys.exit()
    print('ready',round(time.time()-t0,1))
    pg.add_style_tag(content='#splash,#menu,#locker,#bar,h1,#touch,.sub{display:none!important}canvas#game,canvas#hud{position:fixed!important;inset:0;width:100vw!important;height:100vh!important;max-width:none!important;z-index:50}canvas#hud{z-index:51;display:none}')
    pg.evaluate("()=>{const g=document.getElementById('game');document.body.appendChild(g);save.equip.p1.char='dino';save.equip.p2.char='alien';HDA.quality="+(sys.argv[3] if len(sys.argv)>3 else '.9')+"}")
    T=5000
    for v in VIEWS:
        name=v if isinstance(v,str) else v['n']; js='' if isinstance(v,str) else v.get('js','')
        pg.evaluate("""([v,js])=>{ if(v==='splash'){screen='splash'}else{ if(screen!=='game')startGame(); camMode=['broadcast','action','overhead'].includes(v)?v:camMode; players[0].x=430;players[0].y=300;players[1].x=560;players[1].y=250;ball.x=450;ball.y=300; const k={broadcast:[480,450,1040,480,0,290],action:[450,175,660,450,40,290],overhead:[480,900,330,480,0,270]}[v]; if(k){camPos.set(k[0],k[1],k[2]);camLook.set(k[3],k[4],k[5]);} } devFreeze=true; if(js)eval(js); }""",[name,js])
        pg.evaluate("()=>{const o=renderFrame;window.__rf=o;renderFrame=()=>{}}"); 
        for i in range(3): T+=16;pg.evaluate(f'HDSTEP({T})')
        t0=time.time();pg.evaluate("()=>{renderFrame=window.__rf}");T+=16;pg.evaluate(f'HDSTEP({T})')
        d=pg.evaluate("()=>{return document.getElementById('game').toDataURL('image/jpeg',.92)}") if False else None
        pg.screenshot(path=f'/tmp/s_{name}.png',timeout=240000); print(name,round(time.time()-t0,1))
    print(pg.evaluate("()=>JSON.stringify(renderer.info.memory)"));print('\n'.join(dict.fromkeys(log)))
