"""Renders the story's tableaux: each scene drawn from a run state, so you can check that what happened is visible.
Usage: HIDE_TITLE=1 python tests/make_dbg.py && python tests/scenes.py [name,name,...]
Screenshots: tests/out/sc_<name>.png."""
import os, sys, asyncio
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tests', 'out'); os.makedirs(OUT, exist_ok=True); os.chdir(OUT)
from playwright.async_api import async_playwright

# name: (scene, JS that sets S and V; S is reset to a fresh run first)
SCENES = {
  'rope':        ('rocks',  "V.figs.boy.show=1;V.figs.old.show=1;V.rope.show=1;"),
  'rope_after':  ('rocks',  "V.figs.boy.show=1;V.figs.old.show=1;V.figs.boy.state='rocks';V.figs.old.state='under';"),
  'rope_after2': ('rocks',  "V.figs.boy.show=1;V.figs.old.show=1;V.figs.old.state='rocks';V.figs.boy.state='under';"),
  'room_ellis':  ('inside', "S.survivor='ellis';S.orig='ellis';V.hour='1:30';"),
  'room_crane':  ('inside', "S.survivor='crane';S.orig='crane';S.items=['gaff','knife','pistol','laudanum','fat'];S.c.warm='oil';S.oil=4;V.hour='1:30';"),
  'room_fight':  ('inside', "S.survivor='crane';S.orig='boy';S.f.both=true;S.items=['gaff','knife','finger'];V.hour='1:15';"),
  'room_sided':  ('inside', "S.survivor='crane';S.orig='boy';S.f.both=true;S.f.sided=true;S.c.fight='side';S.c.warm='coat';V.sleepHold=true;V.hour='2:30';"),
  'room_killed': ('inside', "S.survivor='ellis';S.orig='boy';S.f.both=true;S.f.craneKilled=true;S.c.fight='kill';S.c.warm='fat';S.items=['pistol','fat','gaff'];S.f.gunKill=true;V.hour='1:30';"),
  'room_sent':   ('inside', "S.survivor=null;S.orig='ellis';S.f.sentLost=true;S.c.warm='oil';S.c.clue='search';V.hour='3:12';"),
  'room_away':   ('inside', "S.survivor='ellis';S.orig='ellis';V.away=1;V.hour='3:12';"),
  'room_took':   ('inside', "S.survivor='crane';S.orig='crane';S.items=['knife','pistol','laudanum'];S.f.took=true;S.f.cut=true;S.f.gun=true;S.f.key=true;S.f.drugged=true;S.c.warm='endure';V.hour='3:12';"),
  'room_none':   ('inside', "S.survivor=null;S.orig=null;S.c.hands='none';S.c.clue='read';S.c.gutter='stair';S.f.note=true;S.oil=7;S.burned='photo';V.hour='3:12';"),
  'cove':        ('cove',   "V.barrels=3;V.sailorBody=1;V.sailorKind='sailor';"),
  'cove_n2old':  ('cove',   "S.night=2;V.sailorBody=1;V.sailorKind='old';V.boxOpen=1;"),
  'cove_n2boy':  ('cove',   "S.night=2;V.sailorBody=1;V.sailorKind='boy';"),
  'cove_cairn':  ('cove',   "S.night=2;V.cairn=1;"),
  'face_anger':  ('face',   "V.kName='anger';S.items=['finger'];"),
  'face_grief':  ('face',   "V.kName='grief';"),
  'face_sorry':  ('face',   "V.kName='sorry';"),
  'end_wreck':   ('rocks',  "S.f.wreck=true;S.c.end='dark';V.lampOn=0;"),
  'end_flare':   ('rocks',  "V.ship=1;V.shipNear=.5;V.flare=.8;V.lightning=.6;"),
  'end_bell':    ('rocks',  "S.c.end='call';S.c.why='sorry';V.ship=1;V.shipNear=.9;"),
  'end_confront': ('gallery', "S.night=5;S.items=['gaff','knife'];V.weapon='gaff';V.beast=2;V.lampOn=1;V.endShot='confront';"),
  'end_strike': ('gallery', "S.night=5;S.items=['gaff','knife'];V.weapon='gaff';V.beast=2;V.lampOn=1;V.endShot='strike';"),
  'end_strike2': ('gallery', "S.night=5;S.items=['gaff','knife'];V.weapon='gaff';V.beast=2;V.lampOn=1;V.endShot='strike2';"),
  'end_fallen': ('gallery', "S.night=5;S.items=['gaff','knife'];V.weapon='gaff';V.beast=2;V.lampOn=1;V.endShot='fallen';"),
  'end_burn': ('gallery', "S.night=5;S.items=['gaff','knife'];V.weapon='gaff';V.beast=2;V.lampOn=1;V.endShot='burn';"),
  'end_ash': ('gallery', "S.night=5;S.items=['gaff','knife'];V.weapon='gaff';V.beast=2;V.lampOn=1;V.endShot='ash';"),
  'end_leash': ('gallery', "S.night=5;S.items=['gaff','knife'];V.weapon='gaff';V.beast=2;V.lampOn=1;V.endShot='leash';"),
  'end_eaten': ('gallery', "S.night=5;S.items=['gaff','knife'];V.weapon='gaff';V.beast=2;V.lampOn=1;V.endShot='eaten';"),
  'end_empty': ('gallery', "S.night=5;S.items=['gaff','knife'];V.weapon='gaff';V.beast=2;V.lampOn=1;V.endShot='empty';"),
  'end_rail': ('gallery', "S.night=5;S.items=['gaff','knife'];V.weapon='gaff';V.beast=2;V.lampOn=1;V.endShot='rail';"),
  'end_hold': ('gallery', "S.night=5;S.items=['gaff','knife'];V.weapon='gaff';V.beast=2;V.lampOn=1;V.endShot='hold';"),
  'end_fell': ('gallery', "S.night=5;S.items=['gaff','knife'];V.weapon='gaff';V.beast=2;V.lampOn=1;V.endShot='fell';"),
  'end_sink': ('gallery', "S.night=5;S.items=['gaff','knife'];V.weapon='gaff';V.beast=2;V.lampOn=1;V.endShot='sink';"),
  'end_stairs': ('gallery', "S.night=5;S.items=['gaff','knife'];V.weapon='gaff';V.beast=2;V.lampOn=1;V.endShot='stairs';"),
  'end_stairsAfter': ('gallery', "S.night=5;S.items=['gaff','knife'];V.weapon='gaff';V.beast=2;V.lampOn=1;V.endShot='stairsAfter';"),
  'end_grab': ('gallery', "S.night=5;V.beast=2;V.lampOn=1;V.endShot='grab';"),
  'end_fall1': ('gallery', "S.night=5;V.beast=2;V.lampOn=1;V.endShot='fall1';"),
  'end_fall2': ('gallery', "S.night=5;V.beast=2;V.lampOn=1;V.endShot='fall2';"),
  'end_mface': ('mface', ""),
  'n2_boats': ('rocks', "S.night=2;V.ship=1;V.shipNear=.45;V.fishBoat=1;"),
  'n2_relief':   ('rocks',  "S.night=2;S.f.relief=true;S.c.n2end='relief';V.ship=1;V.shipNear=.9;"),
  'room_upstairs': ('inside', "S.night=2;S.survivor='ellis';S.orig='ellis';V.upstairs='ellis';V.spill=1;V.hour='5:00';"),
  'room_prints': ('inside', "S.night=2;S.survivor=null;S.c.n2oil='thing';V.spill=1;V.hour='5:00';"),
  'room_mossup': ('inside', "S.night=3;S.survivor='crane';S.orig='crane';V.mossAway=1;V.upstairs='moss';V.hour='3:00';"),
  'room_moss':   ('inside', "S.night=3;S.survivor='crane';S.orig='crane';S.f.relief=true;V.hour='1:00';"),
  'room_moss_e': ('inside', "S.night=3;S.survivor='ellis';S.orig='ellis';S.f.relief=true;V.hour='1:00';"),
  'room_nochair': ('inside', "S.night=4;S.survivor='crane';S.orig='crane';S.c.n4h1='chair';V.hour='2:30';"),
  'room_beastin': ('inside', "S.night=5;S.survivor='ellis';S.orig='ellis';S.c.n5s2='cost';V.sleepHold=true;V.hour='3:20';"),
  'lamp_fire': ('lamp', "S.night=4;S.oil=0;V.fuel='chair';V.beast=1;"),
  'lamp_self': ('lamp', "S.night=4;S.oil=0;V.fuel='self';V.beast=1;"),
}
async def main():
    want = sys.argv[1].split(',') if len(sys.argv) > 1 else list(SCENES)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        for vp in [(1200, 760), (390, 844)] if os.environ.get('MOBILE') else [(1200, 760)]:
            pg = await b.new_page(viewport={'width': vp[0], 'height': vp[1]}); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto('file:///' + ROOT.replace('\\', '/') + '/dbg.html'); await pg.wait_for_timeout(1500)
            await pg.evaluate("()=>{document.getElementById('title').classList.add('gone');}")
            for name in want:
                sc, js = SCENES[name]
                await pg.evaluate("([sc,js])=>{const d=window.__d;d.reset();const S=d.S,V=d.V;V.scene=sc;V.lightning=0;new Function('S','V',js)(S,V);}", [sc, js])
                await pg.wait_for_timeout(450)
                await pg.screenshot(path=f'sc_{name}{"_m" if vp[0] < 600 else ""}.png')
            print(vp, 'errors', errs[:3]); await pg.close()
        await b.close()
asyncio.run(main())
