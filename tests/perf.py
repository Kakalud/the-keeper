import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tests', 'out'); os.makedirs(OUT, exist_ok=True); os.chdir(OUT)
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        pg=await b.new_page(viewport={'width':1920,'height':1080})
        await pg.goto('file:///'+ROOT.replace('\\','/')+'/index.html'); await pg.wait_for_timeout(2000)
        n=await pg.evaluate("()=>new Promise(r=>{let c=0,t0=performance.now();function f(){c++;if(performance.now()-t0<3000)requestAnimationFrame(f);else r(c/3)}requestAnimationFrame(f)})")
        print('fps',n); await b.close()
asyncio.run(main())
