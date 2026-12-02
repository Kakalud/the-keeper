import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tests', 'out'); os.makedirs(OUT, exist_ok=True); os.chdir(OUT)
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        pg=await b.new_page(viewport={'width':1280,'height':800}); errs=[]
        pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('file:///'+ROOT.replace('\\','/')+'/index.html'); await pg.wait_for_timeout(2500)
        await pg.click('#studioBtn'); await pg.wait_for_timeout(800)
        await pg.click('#dLooks button:has-text("Papers")'); await pg.wait_for_timeout(600)
        await pg.screenshot(path='desk2_a.png')
        await pg.evaluate("document.querySelector('.sp').scrollTop=600"); await pg.wait_for_timeout(300)
        await pg.screenshot(path='desk2_b.png')
        await pg.click('#sClose'); await pg.wait_for_timeout(600)
        await pg.click('#go')
        for i in range(3):
            await pg.wait_for_timeout(1500); await pg.screenshot(path=f'txt_{i}.png'); await pg.keyboard.press('Space')
        print(errs[:3]); await b.close()
asyncio.run(main())
