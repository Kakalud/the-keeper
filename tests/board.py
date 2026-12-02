"""Renders the board with fake friends (tests/make_dbg.py hooks), one screenshot per tab: board_<d|m>_<tab>.png."""
import os, asyncio
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tests', 'out'); os.makedirs(OUT, exist_ok=True); os.chdir(OUT)
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        for (w, h, tag) in [(1200, 900, 'd'), (400, 820, 'm')]:
            pg = await b.new_page(viewport={'width': w, 'height': h}); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto('file:///' + ROOT.replace('\\', '/') + '/dbg.html'); await pg.wait_for_timeout(2000)
            await pg.evaluate("window.__fake()"); await pg.click('#boardBtn'); await pg.wait_for_timeout(1200)
            await pg.screenshot(path=f'board_{tag}_top.png')
            for t in ['styles', 'choices', 'scales', 'keepers', 'numbers']:
                await pg.click(f'.btabs button[data-t="{t}"]'); await pg.wait_for_timeout(300)
                await pg.evaluate("()=>{const el=document.querySelector('.btabs');document.getElementById('board').scrollTop=el.offsetTop-20}")
                await pg.wait_for_timeout(200); await pg.screenshot(path=f'board_{tag}_{t}.png')
            print(tag, 'errors', errs[:3]); await pg.close()
        await b.close()
asyncio.run(main())
