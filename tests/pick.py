import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tests', 'out'); os.makedirs(OUT, exist_ok=True); os.chdir(OUT)
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        for (w,h,tag) in [(1200,760,'d'),(400,800,'m')]:
          pg=await b.new_page(viewport={'width':w,'height':h}); errs=[]
          pg.on('pageerror',lambda e: errs.append(str(e)))
          await pg.goto('file:///'+ROOT.replace('\\','/')+'/index.html'); await pg.wait_for_timeout(1200);await pg.click('#go')
          for i in range(40):
            await pg.wait_for_timeout(300)
            if await pg.locator('#pick:not([hidden])').count():break
            await pg.keyboard.press('Space')
          await pg.wait_for_timeout(900);await pg.screenshot(path=f'pk0_{tag}.png')
          for k in ['finger','teeth']: await pg.click(f'#pick .it[data-k="{k}"]')
          await pg.hover('#pick .it[data-k="laudanum"]');await pg.wait_for_timeout(500);await pg.screenshot(path=f'pk1_{tag}.png')
          print(tag,errs[:3])
        await b.close()
asyncio.run(main())
