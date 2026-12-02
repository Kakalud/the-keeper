"""Syntax check without Node: compiles the inline script of index.html in a headless browser.
Usage: python tests/syntax.py   (prints 'ok' or the first error with its line in index.html)"""
import os, re, asyncio, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from playwright.async_api import async_playwright
async def main():
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = re.search(r'<script>([\s\S]*)</script>', html); off = html[:m.start(1)].count('\n')
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME') or None); pg = await b.new_page()
        r = await pg.evaluate("""src=>{try{new Function(src);return 'ok'}catch(e){const s=document.createElement('script');let line=null;
          window.onerror=(m,u,l)=>{line=l;return true};s.textContent=src;document.head.appendChild(s);return e.message+' @line '+line}}""", m.group(1))
        if r != 'ok':
            mm = re.search(r'@line (\d+)', r)
            if mm: r += f' (index.html line {int(mm.group(1)) + off})'
        print(r); await b.close()
asyncio.run(main())
