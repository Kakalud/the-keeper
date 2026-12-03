"""Smoke test for the dev story map: loads index.html into tools/storymap.html, prints what it found, edits one line,
checks the patched file still parses and that the edit lands in the right place. Screenshot: tests/out/storymap.png.
Needs network once (the map loads the acorn parser from jsdelivr)."""
import os, asyncio
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tests', 'out'); os.makedirs(OUT, exist_ok=True)
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        pg = await b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file:///' + ROOT.replace('\\', '/') + '/tools/storymap.html'); await pg.wait_for_timeout(1500)
        await pg.set_input_files('#openFile', os.path.join(ROOT, 'index.html')); await pg.wait_for_timeout(1500)
        print('beats:', await pg.locator('details.beat').count(), 'lines:', await pg.locator('.t').count(), 'choices:', await pg.locator('.choice').count())
        print('toc:', (await pg.locator('#toc').inner_text()).replace('\n', ' | ')[:900])
        print('checks:', await pg.locator('.lint').inner_text())
        await pg.screenshot(path=os.path.join(OUT, 'storymap.png'))
        # edit the first rope prompt and verify the patch
        ok = await pg.evaluate("""()=>{const row=[...document.querySelectorAll('.t')].find(r=>r.querySelector('.ed').innerText==='One rope. The wave is coming.');
          if(!row)return 'rope prompt not found';const ed=row.querySelector('.ed');ed.innerText='One rope. The wave is coming, it\\'s "close".';ed.dispatchEvent(new Event('input',{bubbles:true}));
          const out=patched();return out.includes("prompt:'One rope. The wave is coming, it\\\\'s \\"close\\".'")?'patch ok':'patch wrong: '+out.slice(out.indexOf('One rope')-10,out.indexOf('One rope')+60);}""")
        print(ok)
        await pg.locator('#q').fill('MARGARET'); await pg.wait_for_timeout(500)
        print('search hits:', await pg.locator('.t.hit').count())
        await pg.screenshot(path=os.path.join(OUT, 'storymap_search.png'))
        print('errors', errs[:3]); await b.close()
asyncio.run(main())
