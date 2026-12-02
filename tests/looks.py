import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tests', 'out'); os.makedirs(OUT, exist_ok=True); os.chdir(OUT)
import asyncio,sys
from playwright.async_api import async_playwright
LOOKS=sys.argv[1].split(',')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        pg=await b.new_page(viewport={'width':1200,'height':760}); errs=[]
        pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('file:///'+ROOT.replace('\\','/')+'/dbg.html'); await pg.wait_for_timeout(2500)
        await pg.evaluate("()=>{const {S,V}=window.__d;document.getElementById('title').classList.add('gone');S.items=['gaff','teeth','fat','laudanum','knife'];S.survivor='ellis';S.c.hands='boy';S.c.warm='coat';S.c.clue='listen';V.figs.boy.show=1;V.figs.old.show=1;}")
        for lk in LOOKS:
          await pg.evaluate("lk=>{const d=window.__d;const l=d.LOOKS.find(q=>q[0]===lk);if(l){Object.assign(d.CFG,l[1]);d.setPix(d.CFG.pix);}}",lk)
          for sc in ['inside','rocks','face']:
            await pg.evaluate("sc=>{window.__d.V.scene=sc;}",sc)
            if sc=='face': await pg.evaluate("()=>{}")
            await pg.wait_for_timeout(500);await pg.screenshot(path=f'lk_{lk}_{sc}.png')
        print(errs[:3]);await b.close()
asyncio.run(main())
