"""Every screen an invited player meets, over http against tests/fakedb.py, at one viewport.
Usage: OWNER_PASS=... python tests/screens_open.py <port> <w> <h> <tag>   -> tests/out/so_<tag>_*.png and the texts it saw."""
import os, sys, json, asyncio, subprocess, time, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'tests', 'out')
sys.path.insert(0, os.path.join(ROOT, 'tests'))
from playwright.async_api import async_playwright
PORT, W, H, TAG = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; BASE = f'http://localhost:{PORT}/index.html'
PLANS = 'LLRLLLLLL/LRLLL/LLLLR/LRRR/LLLLLLL'.split('/')
async def shot(pg, name): await pg.screenshot(path=os.path.join(OUT, f'so_{TAG}_{name}.png'))
async def main():
    srv = subprocess.Popen([sys.executable, os.path.join(ROOT, 'tests', 'fakedb.py'), str(PORT)]); time.sleep(1.2)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path=os.environ.get('CHROME') or None); errs = []
            mob = W < 600
            o = await (await b.new_context(viewport={'width': W, 'height': H})).new_page()
            await o.goto(f"{BASE}#owner-{os.environ['OWNER_PASS']}"); await o.wait_for_timeout(1500); await o.click('#studioBtn'); await o.wait_for_timeout(1500)
            link = [v for v in await o.eval_on_selector_all('#invList input', 'e=>e.map(x=>x.value)') if '#szymon-' in v][0]
            await shot(o, 'desk')
            m = await (await b.new_context(viewport={'width': W, 'height': H}, is_mobile=mob, has_touch=mob)).new_page(); m.on('pageerror', lambda e: errs.append(str(e)))
            await m.goto(BASE); await m.wait_for_timeout(1500); await shot(m, 'gate')
            await m.goto(link); await m.reload(); await m.wait_for_timeout(1800); await shot(m, 'title')
            print('TITLE board button visible:', await m.locator('#boardBtn').is_visible())
            await m.click('#go'); await m.wait_for_timeout(900); await shot(m, 'welcome'); await m.click('#whoGrid .wc')
            for night, plan in enumerate(PLANS, 1):
                if night > 1: await m.click('#toNext')
                n = 0; big = 0
                for _ in range(1500):
                    await m.wait_for_timeout(150)
                    if await m.locator('#end.on').count(): break
                    if await m.locator('.opt.on').count():
                        await m.wait_for_timeout(250)
                        if n in (0, 3): await shot(m, f'n{night}c{n}')
                        c = plan[n] if n < len(plan) else 'L'; k = 'ArrowLeft' if c == 'L' else 'ArrowRight'
                        await m.keyboard.press(k); await m.wait_for_timeout(200); await m.keyboard.press(k); await m.wait_for_timeout(900); n += 1
                    else:
                        if big < 2 and await m.locator('#big').inner_text() and night in (1, 5): await shot(m, f'n{night}big{big}'); big += 1
                        if await m.locator('#intro.on').count() and night == 2 and big < 3: await shot(m, 'n2intro'); big = 3
                        await m.keyboard.press('Space')
                await m.wait_for_timeout(900); await shot(m, f'dawn{night}')
                await m.evaluate("document.getElementById('end').scrollTop=99999"); await m.wait_for_timeout(300); await shot(m, f'dawn{night}_bottom')
                print(f'night {night}: {n} choices, board button on dawn page: {await m.locator("#toBoard").count()}')
            for i in range(6):
                await m.evaluate(f"document.getElementById('end').scrollTop={i*H*0.9}"); await m.wait_for_timeout(250); await shot(m, f'final{i}')
            await m.click('#toBoard'); await m.wait_for_timeout(1500)
            for i in range(3):
                await m.evaluate(f"document.getElementById('board').scrollTop={i*H*0.9}"); await m.wait_for_timeout(250); await shot(m, f'board{i}')
            # overflow check: anything wider than the viewport
            print('wide elements:', await m.evaluate("()=>[...document.querySelectorAll('#endPage *,#boardPage *')].filter(e=>e.getBoundingClientRect().right>innerWidth+2).slice(0,5).map(e=>e.tagName+'.'+e.className)"))
            print('errors:', errs[:3]); await b.close()
    finally: srv.terminate()
asyncio.run(main())
