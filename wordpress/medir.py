"""Medição da demonstração isolada. Inicie o laboratório antes de executar."""
import re, csv, json, hashlib, platform, sys
from datetime import datetime, timezone
from pathlib import Path
from importlib.metadata import version
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:18371/"
OUT = Path(sys.argv[1])
OUT.mkdir(exist_ok=False)
def medir():
    rows = []
    renderizados = set()
    copia = None
    html = None
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True)
        meta = dict(chrome=browser.version, python=platform.python_version(), sistema=platform.system(),
                    playwright=version("playwright"), inicio=datetime.now(timezone.utc).isoformat())
        for par in range(1,11):
            for perfil,w,h in [('computador',1366,768),('celular',390,844)]:
                ordem = ['direta','copia'] if par%2 else ['copia','direta']
                for i,modo in enumerate(ordem,1):
                    ctx = browser.new_context(viewport=dict(width=w,height=h),device_scale_factor=1,
                                              is_mobile=perfil=='celular',has_touch=perfil=='celular')
                    page = ctx.new_page()
                    page.add_init_script("""window.medida = null;
                    new PerformanceObserver(list=>{for(const e of list.getEntries()){
                        window.medida = [e.startTime, e.element?.tagName, e.url.split('/').pop()]
                    }}).observe({type:'largest-contentful-paint',buffered:true})""")
                    for visita in (1,2):
                        start = datetime.now(timezone.utc).isoformat()
                        r=page.goto(BASE+'?serie='+modo,wait_until='load',timeout=15000)
                        assert r.status==200 and r.url==BASE+'?serie='+modo
                        token=r.headers['x-ensaio']
                        estado=r.headers.get('x-litespeed-cache',r.headers.get('x-litespeed-cache-control'))
                        if modo=='direta':
                            assert estado=='no-cache' and token not in renderizados
                            renderizados.add(token)
                        elif estado=='hit':
                            if not copia: copia=token
                            assert copia==token
                        else: raise ValueError('Aqueça o cache da cópia antes da coleta')
                        # O antivírus local pode acrescentar um identificador variável ao próprio script.
                        corpo=re.sub(rb'(src="http[s]?://gc\.kis\.v2\.scr\.kaspersky-labs\.com/[^"]+\?attr=)[^"]+',rb'\1',r.body())
                        sha=hashlib.sha256(corpo).hexdigest()
                        if not html: html=sha
                        assert html==sha, 'O HTML mudou'
                        page.wait_for_function('window.medida !== null',timeout=5000)
                        page.wait_for_timeout(550)
                        d=page.evaluate("""() => {
                           const n=performance.getEntriesByType('navigation')[0];
                           const rr=performance.getEntriesByType('resource').filter(e=>e.name.startsWith(location.origin+'/')&&!e.name.endsWith('favicon.ico'));
                           const imgs=rr.filter(e=>e.initiatorType==='img');
                           return {ttfb_ms:n.responseStart, lcp_ms:window.medida[0],
                              elemento:window.medida[2]||window.medida[1], load_ms:n.loadEventEnd,
                              bytes:n.transferSize+rr.reduce((s,r)=>s+r.transferSize,0),
                              imagens:imgs.length, reutilizadas:imgs.filter(e=>!e.transferSize&&e.decodedBodySize>0).length,
                              wordpress:document.querySelector('meta[name=generator]').content,
                              completas:[...document.images].every(e=>e.complete && e.naturalWidth>0)}
                        }""")
                        assert d.pop('completas') and d['imagens']==3 and d['reutilizadas']==(visita-1)*3 and min(d['ttfb_ms'],d['lcp_ms'],d['load_ms'])>0,d
                        row=dict(utc=start,perfil=perfil,par=par,ordem=i,servidor=estado,visita=visita,**d)
                        rows.append(row)
                        print(len(rows),perfil,estado,visita,d['lcp_ms'],d['bytes'],flush=True)
                        page.goto('about:blank')
                    ctx.close()
            if len(sys.argv)>2 and sys.argv[2]=='piloto':break
        browser.close()
    meta.update(fim=datetime.now(timezone.utc).isoformat(),html_normalizado_sha256=html,visitas=rows)
    (OUT/'serie.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    with (OUT/'visitas.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

if __name__=='__main__': medir()
