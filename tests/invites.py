"""The open (no-Claude) mode end to end, over http, against tests/fakedb.py:
the invitation gate, the owner's invite panel, one invited player through all five nights, the one-watch lock,
then four more keepers (cloned and varied) so the trophies open. Screenshots: tests/out/inv_*.png
Usage: OWNER_PASS=... python tests/invites.py [N1/N2/N3/N4/N5 plans]"""
import os, sys, json, asyncio, subprocess, time, random, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tests', 'out'); os.makedirs(OUT, exist_ok=True)
from playwright.async_api import async_playwright
PORT = 8765; BASE = f'http://localhost:{PORT}/index.html'; PW = os.environ['OWNER_PASS']
PLANS = (sys.argv[1] if len(sys.argv) > 1 else 'LLRLLLLLL/LRLLL/LLLLR/LRRR/LLLLLLL').split('/')
def ok(cond, msg): print(('PASS ' if cond else 'FAIL ') + msg); return cond
async def night(pg, plan, errs):
    n = 0
    for _ in range(1200):
        await pg.wait_for_timeout(150)
        if await pg.locator('#end.on').count(): return n
        if await pg.locator('#who.on').count(): await pg.click('#whoGrid .wc:not([disabled])'); await pg.wait_for_timeout(600); continue
        if await pg.locator('.opt.on').count():
            await pg.wait_for_timeout(200); c = plan[n] if n < len(plan) else 'L'; k = 'ArrowLeft' if c == 'L' else 'ArrowRight'
            await pg.keyboard.press(k); await pg.wait_for_timeout(200); await pg.keyboard.press(k); await pg.wait_for_timeout(900); n += 1
        else: await pg.keyboard.press('Space')
    return n
def db(path, val=None, method='GET'):
    req = urllib.request.Request(f'http://localhost:{PORT}/db/{path}.json', method=method, data=None if val is None else json.dumps(val).encode())
    return json.loads(urllib.request.urlopen(req).read() or b'null')
async def main():
    srv = subprocess.Popen([sys.executable, os.path.join(ROOT, 'tests', 'fakedb.py'), str(PORT)]); time.sleep(1.2)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path=os.environ.get('CHROME') or None); errs = []
            # 1. no link: the gate
            c0 = await b.new_context(viewport={'width': 1200, 'height': 760}); g = await c0.new_page(); g.on('pageerror', lambda e: errs.append(str(e)))
            await g.goto(BASE); await g.wait_for_timeout(1500)
            ok(await g.locator('#go').is_disabled() and 'invitation' in (await g.locator('#go').inner_text()).lower(), 'no link: the watch is by invitation only')
            await g.screenshot(path=os.path.join(OUT, 'inv_gate.png'))
            # 2. the owner: invite panel, add a keeper
            co = await b.new_context(viewport={'width': 1200, 'height': 800}); o = await co.new_page(); o.on('pageerror', lambda e: errs.append(str(e)))
            await o.goto(f'{BASE}#owner-{PW}'); await o.wait_for_timeout(1500)
            ok('#owner' not in o.url, 'owner key is wiped from the address bar')
            await o.click('#studioBtn'); await o.wait_for_timeout(1500)
            rows = await o.locator('#invList .invrow').count(); ok(rows == 9, f'owner sees 9 invite links ({rows})')
            await o.fill('#invName', 'Łukasz'); await o.click('#invAdd'); await o.wait_for_timeout(1200)
            rows = await o.locator('#invList .invrow').count(); ok(rows == 10 and db('invites/lukasz') is not None, f'added a keeper: Łukasz -> lukasz ({rows} links)')
            links = await o.eval_on_selector_all('#invList input', 'els=>els.map(e=>e.value)')
            link = {l.split('#')[1].split('-')[0]: l for l in links}
            await o.screenshot(path=os.path.join(OUT, 'inv_desk.png'))
            # 3. a bad key does not open the gate
            await g.goto(BASE + '#misiu-wrongkey'); await g.reload(); await g.wait_for_timeout(1500)
            ok(await g.locator('#go').is_disabled(), 'a made-up key stays at the gate')
            # 4. Misiu plays all five nights
            c1 = await b.new_context(viewport={'width': 1200, 'height': 760}); m = await c1.new_page(); m.on('pageerror', lambda e: errs.append(str(e)))
            await m.goto(link['misiu']); await m.wait_for_timeout(1500)
            ok('Welcome, Misiu' in await m.locator('.plate p').inner_text(), 'Misiu is welcomed by name')
            await m.click('#go'); await m.wait_for_timeout(800)
            ok('Welcome, Misiu' in await m.locator('#who h2').inner_text(), 'welcome card, no roster to pick from')
            await m.screenshot(path=os.path.join(OUT, 'inv_welcome.png'))
            for i, pl in enumerate(PLANS, start=1):
                if i > 1: await m.click('#toNext')
                n = await night(m, pl, errs); print(f'   night {i}: {n} choices')
            doc = db('keepers/misiu'); run = json.loads(doc['j']) if doc else {}
            ok(run.get('finished') and run.get('who') == 'misiu', f"Misiu's run is in the shared store, finished ({run.get('run',{}).get('ending')})")
            # 5. the same browser cannot switch to Szymon
            await m.goto(link['szymon']); await m.reload(); await m.wait_for_timeout(2000)
            ok(await m.evaluate("localStorage.getItem('keeper-me')").then(lambda v: v.startswith('misiu')) if False else (await m.evaluate("localStorage.getItem('keeper-me')")).startswith('misiu'), 'this browser stays Misiu')
            ok(db('keepers/szymon') is None, "Szymon's watch was not started by Misiu's browser")
            # 6. Misiu on another device: same link resumes, finished
            c2 = await b.new_context(viewport={'width': 1200, 'height': 760}); m2 = await c2.new_page()
            await m2.goto(link['misiu']); await m2.wait_for_timeout(2500)
            ok(await m2.locator('#end.on').count() == 1, "Misiu's link on another device opens the finished watch, not a new one")
            # 7. board before five: locked
            await m2.click('#toBoard'); await m2.wait_for_timeout(1500)
            ok('1 of 5' in await m2.locator('#boardPage').inner_text(), 'trophies locked: 1 of 5 so far')
            # 8. four more keepers, cloned from Misiu and varied
            rnd = random.Random(7)
            for who in ['szymon', 'jacek', 'bartek', 'madzia']:
                r = json.loads(json.dumps(run)); r['who'] = who; r['run']['who'] = who; t = r['tel']; f = rnd.uniform(.4, 2.6)
                for k, ch in (t.get('ch') or {}).items():
                    if isinstance(ch, dict): ch['ms'] = int(ch.get('ms', 2000) * f); ch['timeout'] = rnd.random() < .15
                t['clicks'] = int(t.get('clicks', 50) * rnd.uniform(.5, 2)); t['read'] = int(t.get('lines', 100) * rnd.uniform(.05, .9)); t['readMs'] = int(t.get('readMs', 60000) * rnd.uniform(.5, 2))
                r['run']['refuse'] = rnd.randint(0, 4); c = r['run']['c']
                c['log'] = rnd.choice(['truth', 'lie']); c['n4wife'] = rnd.choice(['warn', 'guilt']); r['c'] = c
                if who == 'jacek': r['run']['f']['cut'] = True; r['run']['f']['sentLost'] = True
                db('keepers/' + who, {'j': json.dumps(r), 'at': 0}, 'PUT')
            await m2.click('#boardBack'); await m2.wait_for_timeout(800); await m2.click('#toBoard'); await m2.wait_for_timeout(1800)
            tro = await m2.locator('.trophies .tro').count(); ks = await m2.locator('.kstats').count()
            ok(tro >= 5 and ks == 5, f'five finished: {tro} trophies, numbers on {ks} keeper cards')
            await m2.screenshot(path=os.path.join(OUT, 'inv_board.png'), full_page=True)
            for y, nm in [(0, 'a'), (900, 'b')]:
                await m2.evaluate(f"document.getElementById('board').scrollTop={y}"); await m2.wait_for_timeout(300); await m2.screenshot(path=os.path.join(OUT, f'inv_board_{nm}.png'))
            print('TROPHIES:', ' | '.join(x.replace('\n', ' ') for x in await m2.eval_on_selector_all('.tro', 'els=>els.map(e=>e.innerText)')))
            await m2.set_viewport_size({'width': 390, 'height': 844}); await m2.wait_for_timeout(500)
            await m2.evaluate("document.getElementById('board').scrollTop=0"); await m2.screenshot(path=os.path.join(OUT, 'inv_board_mobile.png'))
            # 9. owner: statuses and clearing a run
            await o.reload(); await o.wait_for_timeout(1500); await o.click('#studioBtn'); await o.wait_for_timeout(1500)
            print('OWNER LIST:', ' | '.join(x.split('\n')[0] for x in await o.eval_on_selector_all('#invList .invrow', 'els=>els.map(e=>e.innerText)')))
            btn = o.locator('[data-clear="madzia"]'); await btn.click(); await btn.click(); await o.wait_for_timeout(1200)
            ok(db('keepers/madzia') is None, "owner cleared Madzia's run (two clicks)")
            ok(db('keepers/owner') is None, 'the owner never wrote a run just by opening the desk')
            ok(not errs, f'no page errors {errs[:3]}')
            await b.close()
    finally:
        srv.terminate()
asyncio.run(main())
