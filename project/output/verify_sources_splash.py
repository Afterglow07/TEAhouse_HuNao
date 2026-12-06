import base64,json,subprocess,shutil,sys,time
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
CLI=str(Path(shutil.which('agent-browser')).parent/'node_modules/agent-browser/bin/agent-browser-win32-x64.exe')
S='verify-src-splash'
URL='http://127.0.0.1:8140/index.html'
OUT=Path(r'D:/交大/传播 大一\知乎黑客松\output')
def run(*a,timeout=180):
    p=subprocess.run([CLI,'--session',S,*a],capture_output=True,text=True,encoding='utf-8',timeout=timeout)
    if p.returncode: raise RuntimeError((p.stderr or p.stdout)[:1500])
    return p.stdout.strip()
def ev(c): return run('eval','-b',base64.b64encode(c.encode()).decode())
def read(c):
    v=json.loads(ev('JSON.stringify('+c+')')); return json.loads(v) if isinstance(v,str) else v
def wait(c): return run('wait','--fn',c)
def check(n,c):
    print(('PASS' if c else 'FAIL'),n); assert c,n

run('set','viewport','1280','800'); run('open',URL)
wait('!!window.teahouse')
wait('document.getElementById("opening-enter") && !document.getElementById("opening-enter").disabled')
ev('document.getElementById("opening-enter").click()')
wait('document.getElementById("opening-skip") && !document.getElementById("opening-skip").disabled')
ev('document.getElementById("opening-skip").click()')
wait('window.TeaOpening && !TeaOpening.active')

check('helper-exists', read('typeof window.TeaSourceLabels')=='function')
labels=read('window.TeaSourceLabels(TEA_DECOR_CONTENT.fan.sources).map(function(s){return s.label;})')
print('fan labels:',labels)
check('fan-two-distinct-labels', len(labels)==2 and labels[0]!=labels[1])
check('fan-author-shown', all('·' in l for l in labels))
check('fan-urls-distinct', len(set(read('window.TeaSourceLabels(TEA_DECOR_CONTENT.fan.sources).map(function(s){return s.url;})')))==2)

scroll=read('window.TeaSourceLabels(TEA_DECOR_CONTENT.scroll.sources).map(function(s){return s.label;})')
print('scroll labels:',scroll)
check('scroll-distinct', len(scroll)==2 and scroll[0]!=scroll[1])

hargow=read('window.TeaSourceLabels(TEA_DECOR_CONTENT["dish-har-gow"].sources).map(function(s){return s.label;})')
print('har-gow labels:',hargow)
check('har-gow-distinct-noauthor', len(hargow)==2 and hargow[0]!=hargow[1] and '第 1 条回答' in hargow[0])

# dedupe identical URL
dup=read('window.TeaSourceLabels([{title:"A",url:"u1"},{title:"A",url:"u1"}]).length')
check('dedupe-same-url', dup==1)

# open the fan reading panel and inspect rendered links
ev('window.TeaDecorKnowledge.open("fan")')
wait('!document.getElementById("decor-reading").hidden')
links=read('Array.from(document.querySelectorAll("#decor-reading-body a")).map(function(a){return a.textContent;})')
print('渲染链接:',links)
check('render-two-links', len(links)==2)
check('render-distinct-text', links[0]!=links[1])
check('render-has-author', all('·' in t for t in links))
run('screenshot',str(OUT/'fix-source-links.png'))
ev('document.getElementById("decor-reading-close").click()')

# engine splash must be removed even if re-created
ev('''(function(){var w=document.createElement('div');w.id='application-splash-wrapper';
 var s=document.createElement('div');s.id='application-splash';w.appendChild(s);document.body.appendChild(w);})()''')
check('splash-injected', read('!!document.getElementById("application-splash-wrapper")'))
time.sleep(1.2)
check('splash-auto-removed', read('!document.getElementById("application-splash-wrapper")'))
print('\nALL CHECKS PASSED')
