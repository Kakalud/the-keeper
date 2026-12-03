"""Renders the final page (after night 5) for several endings from hand-made run states.
Needs dbg.html (python tests/make_dbg.py). Screenshots: tests/out/final_<ending>_<d|m>.png (full page).
python tests/final.py [free,butcher,...]   (FAKE=1 adds fake friends; NOIMG=1 = no captured shot, as after a reload)"""
import os, sys, json, asyncio
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tests', 'out'); os.makedirs(OUT, exist_ok=True)
from playwright.async_api import async_playwright

N1 = {'hands': 'boy', 'warm': 'oil', 'clue': 'listen', 'gutter': 'cove', 'end': 'warn', 'payoff': 1}
RUNS = {
 'free': dict(c={**N1, 'log': 'truth', 'why': 'truth', 'n2sea': 'bury', 'n2oil': 'me', 'n2end': 'fishing', 'n2why': 'truth', 'n3ask': 'ask', 'n3hatch': 'hold', 'n3report': 'refuse', 'n3talk': 'truth', 'n4h1': 'chair', 'n4wife': 'warn', 'n4h2': 'log', 'n4h3': 'report', 'n4talk': 'truth', 'n5cup': 'truth', 'n5end': 'free'},
              f={'oilTruth': 'me', 'n2keeper': 'ellis', 'mossBelieves': True}, survivor='ellis', orig='ellis', shot='sink'),
 'butcher': dict(c={'hands': 'old', 'warm': 'oil', 'clue': 'steal', 'gutter': 'cut', 'end': 'warn', 'payoff': 1, 'log': 'lie', 'why': 'comfort', 'n2sea': 'take', 'n2oil': 'him', 'n2end': 'relief', 'n2why': 'comfort', 'n3ask': 'dont', 'n3hatch': 'bar', 'n3report': 'refuse', 'n3talk': 'silent', 'n4h1': 'coat', 'n4wife': 'warn', 'n4h2': 'photo', 'n4h3': 'someone', 'n4talk': 'comfort', 'n5cup': 'comfort', 'n5end': 'butcher'},
              f={'oilTruth': 'me', 'n2keeper': 'crane', 'cut': True, 'took': True, 'mossBroken': True, 'mossGone': True, 'burnPhoto': True}, survivor=None, orig='crane', shot='fallen'),
 'devoured': dict(c={**N1, 'log': 'truth', 'why': 'comfort', 'n2sea': 'bury', 'n2oil': 'me', 'n2end': 'relief', 'n2why': 'comfort', 'n3ask': 'dont', 'n3hatch': 'wait', 'n3report': 'sign', 'n3talk': 'comfort', 'n4h1': 'chair', 'n4wife': 'guilt', 'n4h2': 'photo', 'n4h3': 'report', 'n4talk': 'silent', 'n5cup': 'comfort', 'n5end': 'devoured'},
              f={'oilTruth': 'him', 'n2keeper': 'ellis', 'burnPhoto': True}, survivor='ellis', orig='ellis', shot='eaten'),
 'stairs': dict(c={'hands': 'none', 'warm': 'oil', 'clue': 'read', 'gutter': 'freeze', 'end': 'dark', 'payoff': 1, 'log': 'truth', 'why': 'silent', 'n2sea': 'bury', 'n2oil': 'me', 'n2end': 'both', 'n2why': 'silent', 'n3ask': 'dont', 'n3hatch': 'freeze', 'n3report': 'sign', 'n3talk': 'silent', 'n4h1': 'dark', 'n4wife': 'guilt', 'n4h2': 'dark', 'n4h3': 'dark', 'n4talk': 'silent', 'n5cup': 'silent', 'n5end': 'stairs'},
              f={'oilTruth': 'me', 'n5miss': 'The rope he needed was not on the stairs'}, survivor=None, orig=None, shot='stairsAfter'),
 'fight': dict(c={**N1, 'log': 'lie', 'why': 'truth', 'n2sea': 'bury', 'n2oil': 'me', 'n2end': 'fishing', 'n2why': 'comfort', 'n3ask': 'ask', 'n3hatch': 'break', 'n3report': 'sign', 'n3talk': 'truth', 'n4h1': 'chair', 'n4wife': 'warn', 'n4h2': 'log', 'n4h3': 'report', 'n4talk': 'comfort', 'n5cup': 'truth', 'n5end': 'fight'},
              f={'oilTruth': 'me', 'n2keeper': 'ellis', 'held5': True}, survivor='ellis', orig='ellis', shot='fall2'),
}
for k, sh in [('sane', 'hold'), ('puppet', 'leash'), ('taken', 'eaten')]:
    base = RUNS['butcher' if k == 'puppet' else 'free']
    RUNS[k] = dict(base, c={**base['c'], 'n5end': k}, shot=sh)
BACK = [{'n': 2, 't': 'Because you pulled Ellis from the sea, he kept the light while the keeper slept.'},
        {'n': 3, 't': 'You saved the fishing boat, so Moss turned back and came again in daylight.'},
        {'n': 4, 't': 'The oil on his hands on night two was his own. He spilled it in his sleep.'},
        {'n': 5, 't': 'You told him the truth in every talk. On the gallery, he knew what you were.'}]

async def main():
    only = sys.argv[1].split(',') if len(sys.argv) > 1 else list(RUNS)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        for end in only:
            r = RUNS[end]
            for (w, h, tag) in [(1200, 900, 'd'), (390, 844, 'm')]:
                pg = await b.new_page(viewport={'width': w, 'height': h}); errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)))
                await pg.goto('file:///' + ROOT.replace('\\', '/') + '/dbg.html'); await pg.wait_for_timeout(1500)
                if os.environ.get('FAKE'): await pg.evaluate("window.__fake()")
                st = dict(v=2, items=['gaff', 'knife', 'finger'], c=r['c'], oil=2, trust={'ellis': 1, 'crane': 0, 'moss': 1}, f=r['f'], chain=['You threw the rope.'],
                          chain2=['Ellis kept the light.'], chain3=['Moss took the lamp.'], chain4=['You burned the chair.'],
                          chain5=['He climbed the stairs.', 'He stood at the rail with it.'], survivor=r['survivor'], orig=r['orig'], night=5, nd=5,
                          ending=end, finished=True, refuse=3, back=BACK, log='', stains=[], lean={}, unease=0, burned=None)
                await pg.evaluate("""([st,shot])=>{const d=window.__d;const S=Object.assign(d.fresh(),st);d.setS(S);document.getElementById('title').classList.add('gone');
                  d.V.scene='gallery';d.V.endShot=shot;d.V.snapShot=0;d.V.beast=1;if(!shot){d.V.endImg=null;d.V.snapShot='x';}}""", [st, None if os.environ.get('NOIMG') else r['shot']])
                await pg.wait_for_timeout(500)
                await pg.evaluate("window.__d.showEnd()"); await pg.wait_for_timeout(900)
                hgt = await pg.evaluate("document.getElementById('endPage').scrollHeight+120")
                await pg.set_viewport_size({'width': w, 'height': min(hgt, 9000)}); await pg.wait_for_timeout(300)
                await pg.screenshot(path=os.path.join(OUT, f'final_{end}_{tag}.png'))
                ov = await pg.evaluate("document.documentElement.scrollWidth>innerWidth||document.getElementById('end').scrollWidth>document.getElementById('end').clientWidth")
                print(end, tag, 'errors', errs[:3], 'hscroll' if ov else '')
                await pg.close()
        await b.close()
asyncio.run(main())
