"""Plays the game headless. Usage:
  python tests/paths.py LLRLLLLLL tag gaff,pistol,finger [N2/N3/N4/N5]
Each plan is one letter per choice: L, R, or T (let the timer run out). Night plans after the first are joined with '/',
e.g. LRLLL/LRRLL/LLLLR/RL plays all five nights. Prints prompts, the chain, the keeper's lines, the ending and errors.
Screenshots: tests/out/p_<tag>_n<night>c<choice>.png at every choice, plus the dawn pages."""
import os, sys, asyncio
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tests', 'out'); os.makedirs(OUT, exist_ok=True); os.chdir(OUT)
from playwright.async_api import async_playwright
plan1 = sys.argv[1]; tag = sys.argv[2]; items = (sys.argv[3] if len(sys.argv) > 3 else 'gaff,knife,finger').split(',')
later = (sys.argv[4].split('/') if len(sys.argv) > 4 and sys.argv[4] else [])
async def play_night(pg, night, plan, errs, shots=True):
    n = 0; t = 0; prompts = []; bigs = []
    while t < 900:
        await pg.wait_for_timeout(200); t += 1
        if await pg.locator('#end.on').count(): break
        if await pg.locator('#who.on').count():
            await pg.wait_for_timeout(400); await pg.click('#whoGrid .wc:not([disabled])'); await pg.wait_for_timeout(800); continue
        if await pg.locator('#pick:not([hidden])').count():
            await pg.wait_for_timeout(700)
            for idx, k in enumerate(items):
                for _ in range(1 if idx < 3 else 3): await pg.click(f'#pick .it[data-k="{k}"]'); await pg.wait_for_timeout(120)
            await pg.click('#pickGo'); await pg.wait_for_timeout(2000); continue
        if await pg.locator('.opt.on').count():
            await pg.wait_for_timeout(300)
            prompts.append(await pg.locator('#text').inner_text())
            c = plan[n] if n < len(plan) else 'L'
            if shots: await pg.screenshot(path=f'p_{tag}_n{night}c{n}.png')
            if c == 'T':
                while await pg.locator('.opt.on').count(): await pg.wait_for_timeout(500)
            else:
                k = 'ArrowLeft' if c == 'L' else 'ArrowRight'
                await pg.keyboard.press(k); await pg.wait_for_timeout(250); await pg.keyboard.press(k)
            await pg.wait_for_timeout(950)
            if shots: await pg.screenshot(path=f'p_{tag}_n{night}c{n}_after.png')
            n += 1; await pg.wait_for_timeout(350)
        else:
            bt = await pg.locator('#big').inner_text()
            if bt and bt not in bigs and not any(b.startswith(bt) for b in bigs): bigs = [b for b in bigs if not bt.startswith(b)] + [bt]
            await pg.keyboard.press('Space')
    await pg.wait_for_timeout(700); await pg.screenshot(path=f'p_{tag}_end{night}.png', full_page=True)
    print(f'--- night {night}: choices {n}, ended {await pg.locator("#end.on").count()}, errors {errs[:3]}')
    print('   ' + ' | '.join(x.replace('\n', ' ')[:48] for x in prompts))
    print('   KEEPER: ' + ' / '.join(bigs))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        pg = await b.new_page(viewport={'width': 1200, 'height': 760}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file:///' + ROOT.replace('\\', '/') + '/index.html'); await pg.wait_for_timeout(1200); await pg.click('#go')
        await play_night(pg, 1, plan1, errs)
        for i, pl in enumerate(later, start=2):
            if not await pg.locator('#toNext').count(): print('no next-night button'); break
            await pg.click('#toNext'); await play_night(pg, i, pl, errs)
        for i,y in enumerate([0,700,1400,2100,2800]):
            await pg.evaluate(f"document.getElementById('end').scrollTop={y}"); await pg.wait_for_timeout(250); await pg.screenshot(path=f'p_{tag}_final{i}.png')
        print('DAWN PAGE:', (await pg.locator('#endPage').inner_text())[:900].replace('\n', ' | '))
        st = await pg.evaluate("()=>{const r=JSON.parse(localStorage.getItem('keeper-run'));return {c:r.c,refuse:r.refuse,ending:r.ending,oil:r.oil}}")
        print('STATE', st)
        await b.close()
asyncio.run(main())
