import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tests', 'out'); os.makedirs(OUT, exist_ok=True); os.chdir(OUT)
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        pg=await b.new_page(viewport={'width':1200,'height':760}); errs=[]
        pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('file:///'+ROOT.replace('\\','/')+'/dbg.html'); await pg.wait_for_timeout(3000)
        shots=[("()=>{const {S,V}=window.__d;S.survivor='ellis';S.c.hands='boy';S.c.warm='coat';S.c.clue='listen';V.scene='inside';}",'ig_ellis'),
               ("()=>{const {S,V}=window.__d;S.survivor='crane';S.c.warm='coat';delete S.c.clue;V.scene='inside';}",'ig_crane_sleep'),
               ("()=>{const {S,V}=window.__d;V.scene='rocks';V.figs.boy.show=1;V.figs.old.show=1;}",'ig_rocks'),
               ("()=>{const {V,ART}=window.__d;V.kx=Object.assign({},ART.chars.keeper.ex.anger);V.kName='anger';V.scene='face';}",'ig_face_anger'),
               ("()=>{const {V,ART}=window.__d;V.kx=Object.assign({},ART.chars.keeper.ex.grief);V.kName='grief';V.scene='face';}",'ig_face_grief'),
               ("()=>{const {V}=window.__d;V.scene='book';V.bookText='Night 1. Two in the water, one rope. I chose the boy. The light held until dawn.';}",'ig_book'),
               ("()=>{const {S,V,setPix}=window.__d;setPix(3);S.survivor='crane';S.c.clue='key';V.scene='inside';}",'ig_crane_large')]
        for js,n in shots:
            await pg.evaluate(js); await pg.wait_for_timeout(1500); await pg.screenshot(path=n+'.png')
        print(errs[:3]); await b.close()
asyncio.run(main())
