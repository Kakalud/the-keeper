"""The owner summary over http against tests/fakedb.py: seeded players in each state, copy buttons, add a keeper,
desktop and phone screenshots (tests/out/adm_*.png). Usage: OWNER_PASS=... python tests/admin.py"""
import os, sys, json, asyncio, subprocess, time, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'tests', 'out')
from playwright.async_api import async_playwright
PORT = 8781; BASE = f'http://localhost:{PORT}/index.html'
def put(path, v): urllib.request.urlopen(urllib.request.Request(f'http://localhost:{PORT}/db/{path}.json', method='PUT', data=json.dumps({'j': json.dumps(v)}).encode()))
def ok(c, m): print(('PASS ' if c else 'FAIL ') + m)
async def main():
    srv = subprocess.Popen([sys.executable, os.path.join(ROOT, 'tests', 'fakedb.py'), str(PORT)]); time.sleep(1.2)
    try:
        now = int(time.time() * 1000)
        put('keepers/misiu', {'who': 'misiu', 'finished': True, 'updatedAt': now - 3600e3, 'c': {}, 'tel': {'readMs': 1500e3, 'ch': {'hands': {'ms': 4000}}}, 'run': {'v': 2, 'who': 'misiu', 'night': 5, 'ending': 'free', 'c': {'log': 'truth'}, 'f': {}, 'tel': {}}})
        put('keepers/szymon', {'who': 'szymon', 'finished': False, 'updatedAt': now - 600e3, 'c': {}, 'run': {'v': 2, 'who': 'szymon', 'night': 3, 'hour': '3:00', 'c': {}, 'f': {}}})
        put('keepers/owner', {'who': 'owner', 'finished': False, 'run': {'v': 2, 'who': 'owner', 'night': 2, 'c': {}, 'f': {}}})
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path=os.environ.get('CHROME') or None); errs = []
            ctx = await b.new_context(viewport={'width': 1200, 'height': 860}); await ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin=f'http://localhost:{PORT}')
            o = await ctx.new_page(); o.on('pageerror', lambda e: errs.append(str(e)))
            await o.goto(f"{BASE}#owner-{os.environ['OWNER_PASS']}"); await o.wait_for_timeout(1500)
            ok(await o.locator('#adminBtn').is_visible(), 'owner sees the Owner summary button')
            await o.click('#adminBtn'); await o.wait_for_timeout(1500); t = await o.locator('#adminPage').inner_text()
            ok('1\nfinished' in t or '1finished' in t.replace('\n', ''), 'counts: 1 finished'); ok('On watch: night 3' in t, 'Szymon shows as on night 3'); ok('Not started' in t, 'others not started')
            ok('Night 2' in t and 'Delete my test run' in t, 'test run is listed')
            ok(await o.locator('.arow').count() == 9, f"9 players listed ({await o.locator('.arow').count()})")
            await o.locator('.arow[data-id="jacek"] [data-a="msg"]').click(); await o.wait_for_timeout(300)
            clip = await o.evaluate('navigator.clipboard.readText()'); ok('Hi Jacek!' in clip and '#jacek-' in clip, 'Copy message: ' + clip[:70] + '…')
            await o.fill('#admName', 'Kasia'); await o.click('#admAdd'); await o.wait_for_timeout(1200)
            ok(await o.locator('.arow[data-id="kasia"]').count() == 1, 'added Kasia from the summary')
            await o.screenshot(path=os.path.join(OUT, 'adm_d.png'), full_page=False)
            await o.evaluate("document.getElementById('admin').scrollTop=9999"); await o.wait_for_timeout(300); await o.screenshot(path=os.path.join(OUT, 'adm_d2.png'))
            await o.set_viewport_size({'width': 390, 'height': 844}); await o.evaluate("document.getElementById('admin').scrollTop=0"); await o.wait_for_timeout(400); await o.screenshot(path=os.path.join(OUT, 'adm_m.png'))
            g = await (await b.new_context()).new_page(); await g.goto(BASE); await g.wait_for_timeout(1500)
            ok(not await g.locator('#adminBtn').is_visible(), 'a stranger has no summary button')
            ok(not errs, f'no page errors {errs[:2]}'); await b.close()
    finally: srv.terminate()
asyncio.run(main())
