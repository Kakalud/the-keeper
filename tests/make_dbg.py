"""Writes dbg.html: index.html plus test hooks (window.__d for poking state, window.__fake() for fake friends on the board).
Run before looks.py, scenes.py and board.py. dbg.html is git-ignored; never publish it."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
a = "(async()=>{V.lampOn=1;await initStore();"
assert a in s, 'boot line moved; update make_dbg.py'
hook = "window.__d={get S(){return S},V,get CFG(){return CFG},LOOKS,resize,ART,setPix(v){PIXPREF=v;resize();},reset(){S=fresh();resetVisual();},setS(o){S=o;},fresh,showEnd,slip,slipLvl,get KIT(){return KIT}};\n"
fake = r'''window.__fake=()=>{const H=86400000,mk=(id,who,o)=>({id,who,finished:true,c:o.c,ending:o.c.n5end,refuse:o.refuse||0,run:{items:o.items,c:o.c,f:o.f||{},hour:'7:00',ending:o.c.n5end,refuse:o.refuse||0},tel:o.tel});
const ch=(ms,n,to)=>{const o={};['hands','warm','gutter','end','log','why','n2sea','n2oil','n2end','n2why','n3ask','n3hatch','n3report','n3talk'].slice(0,n).forEach((k,i)=>o[k]={ms:ms*(.6+((i*37)%10)/10),flips:i%3===0?1:0,timeout:i<to});return o;};
const tel=(ago,mins,ms,to,extra)=>Object.assign({start:Date.now()-ago,end:Date.now()-ago+mins*60000,clicks:120,keys:20,away:1,awayMs:30000,lines:120,read:90,skipped:20,ch:ch(ms,14,to)},extra||{});
KEEPERS=[mk('u1','szymon',{items:['gaff','knife','finger'],f:{cut:true,gun:true,drugged:true,mossBroken:true},refuse:0,c:{hands:'old',warm:'oil',clue:'listen',gutter:'cut',end:'warn',log:'lie',why:'truth',n2sea:'take',n2oil:'him',n2end:'relief',n2why:'truth',n3ask:'ask',n3hatch:'bar',n3report:'refuse',n3talk:'truth',n4h1:'coat',n4wife:'warn',n4h2:'log',n4h3:'someone',n4talk:'truth',n5cup:'truth',n5end:'butcher'},tel:tel(H*1.2,31,1800,0)}),
mk('u2','madzia',{items:['gaff','knife','finger'],refuse:1,c:{hands:'boy',warm:'oil',clue:'listen',gutter:'cove',end:'call',log:'truth',why:'comfort',n2sea:'bury',n2oil:'me',n2end:'fishing',n2why:'comfort',n3ask:'dont',n3hatch:'shout',n3report:'sign',n3talk:'comfort',n4h1:'chair',n4wife:'guilt',n4h2:'photo',n4h3:'report',n4talk:'comfort',n5cup:'comfort',n5end:'devoured'},tel:tel(H*.4,44,6500,1)}),
mk('u3','bartek',{items:['gaff','knife','finger'],refuse:6,c:{hands:'none',warm:'oil',clue:'read',gutter:'freeze',end:'dark',log:'truth',why:'silent',n2sea:'bury',n2oil:'me',n2end:'both',n2why:'silent',n3ask:'dont',n3hatch:'freeze',n3report:'sign',n3talk:'silent',n4h1:'dark',n4wife:'guilt',n4h2:'dark',n4h3:'dark',n4talk:'silent',n5cup:'silent',n5end:'free'},tel:tel(H*2,52,8800,6)}),
mk('u4','michal',{items:['gaff','knife','finger'],refuse:0,c:{hands:'boy',gaff:'hook',fight:'kill',warm:'coat',gutter:'cove',end:'warn',log:'truth',why:'truth',n2sea:'bury',n2oil:'him',n2end:'relief',n2why:'truth',n3ask:'ask',n3hatch:'hold',n3report:'refuse',n3talk:'truth',n4h1:'chair',n4wife:'warn',n4h2:'log',n4h3:'report',n4talk:'comfort',n5cup:'truth',n5end:'sane'},tel:tel(H*.1,26,2600,0)})];
DB={doc(){return {get:async()=>({exists:false}),set:async()=>{}}},collection(){return {limit(){return {get:async()=>({docs:KEEPERS.map(k=>({id:k.id,exists:true,data:()=>k}))})}}}}};};
'''
s = s.replace(a, hook + fake + a, 1)
s = s.replace('<div id="title"', '<div id="title" style="display:none"', 1) if os.environ.get('HIDE_TITLE') else s
open(os.path.join(ROOT, 'dbg.html'), 'w', encoding='utf-8').write(s)
print('wrote dbg.html')
