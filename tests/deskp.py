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
        await pg.click('#studioBtn'); await pg.wait_for_timeout(600)
        await pg.click('#sChars button:has-text("Szymon")'); await pg.wait_for_timeout(400)
        await pg.set_input_files('#sFile',ROOT+'/tests/portrait.jpg'); await pg.wait_for_timeout(1500)
        await pg.evaluate("document.querySelector('#sChars').scrollIntoView()"); await pg.wait_for_timeout(300)
        await pg.screenshot(path='deskp.png')
        await pg.click('#sClose'); await pg.wait_for_timeout(500); await pg.click('#go'); await pg.wait_for_timeout(1200)
        await pg.screenshot(path='whop.png')
        print(errs[:3]); await b.close()
asyncio.run(main())
