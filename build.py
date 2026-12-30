"""Build the profile README, responsive theme-specific diagrams and a standalone Pages site."""
import argparse
from base64 import b64encode
from html import escape as h
import json
import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
SRC = ROOT / 'src'
D = json.loads((ROOT / 'content.json').read_text(encoding='utf-8'))
HOME = D['homepage'].rstrip('/') + '/' if D['homepage'] else ''
GH = 'https://github.com/' + D['account']
W = D['works']
P = D['paper']
TOOLS = D['tools']
PALETTES = {
    'light': ['#F8F7F1','#142E2C','#425E58','#D5DED5','#086B59','#C95130','#C1DDD2','#E8C98A'],
    'dark': ['#112422','#F0F1E9','#B4CAC0','#334943','#81D9B8','#FF9371','#315E50','#967340']
}
def sub(s, **keys):
    for key, value in keys.items():
        s = s.replace('@'+key+'@', str(value))
    if re.search(r'@[A-Z_]+@', s):
        raise ValueError('Unresolved template variable ' + re.search(r'@[A-Z_]+@',s)[0])
    return s

def portrait(theme, compact=False):
    ticks = []
    for i in range(72):
        a = i * math.pi / 36
        p = lambda r: f'{r*math.cos(a):.2f},{r*math.sin(a):.2f}'
        ticks.append('M'+p(134 if i%6==0 else 141)+'L'+p(146))
    colors = dict(zip(['BG','INK','MUTED','GRID','PINE','ACCENT','PALE','GOLD'], PALETTES[theme]))
    s = sub((SRC/'portrait.svg').read_text('utf-8'), TICKS=''.join(ticks), **colors)
    if compact:
        # Retain just the signature and the task diagram on narrow screens.
        s = s.replace('width="1000" height="326"', 'width="660" height="276"').replace('viewBox="0 0 1000 326"', 'viewBox="0 0 660 276"')
        s = s.replace('x="475"', 'x="291"').replace('width="998.8" height="324.8"', 'width="658.8" height="274.8"')
        start = s.index('    <g class="sans"')
        end = s.index('    <g transform="translate(780 163)">',start)
        label = f"""    <g class="sans" fill="{colors['INK']}">
      <path d="M32 48H72" stroke="{colors['ACCENT']}" stroke-width="5"/>
      <text x="92" y="58" fill="{colors['PINE']}" font-size="31" letter-spacing="4">SJTU</text>
      <text x="28" y="152" class="serif" font-size="76" letter-spacing="-2">Jiaxi Guo</text>
      <text x="31" y="231" font-size="45" letter-spacing="7" fill="{colors['PINE']}">郭佳熹</text>
    </g>
"""
        s = s[:start]+label+s[end:].replace('translate(780 163)','translate(510 138) scale(.84)')
    ET.fromstring(s)
    assert '<script' not in s and 'href=' not in s
    return s

def bi(zh, en):
    return '<span lang="zh-CN">'+h(zh)+'</span><span lang="en">'+h(en)+'</span>'

def link(text,url):
    assert url.startswith('https://'), url
    return '<a href="'+h(url)+'" target="_blank" rel="noopener noreferrer">'+text+'</a>'

def md_link(label,url):
    return '['+label+']('+url+')'

def profile(preview=False):
    home = '#home' if preview else HOME
    title = '郭佳熹 · Jiaxi Guo，上海交通大学。工作记忆、机器学习与科研工具。'
    def asset(theme, slim=False):
        if preview:
            return 'data:image/svg+xml;base64,'+b64encode(portrait(theme,slim).encode()).decode()
        return './assets/profile-'+theme+('-compact' if slim else '')+'.svg'
    if preview:
        picture = (f'<img class="cover" alt="{title}" src="{asset("light")}" data-dark="{asset("dark")}" '
                   f'data-mobile="{asset("light",True)}" data-mobile-dark="{asset("dark",True)}">')
    else:
        picture = f"""<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="{asset('dark',True)}">
  <source media="(max-width: 600px) and (prefers-color-scheme: light)" srcset="{asset('light',True)}">
  <source media="(prefers-color-scheme: dark)" srcset="{asset('dark')}">
  <img alt="{title}" src="{asset('light')}" width="100%">
</picture>"""
    if home:
        picture = '<a href="'+h(home)+'">'+picture+'</a>'
    if not preview:
        # Keep every source and the linked image inside one raw HTML block in GFM.
        picture = '<div align="center">\n'+picture+'\n</div>'
    rows = []
    for w in W:
        url = w['links'][0][2] if w['links'] else (home+'#'+w['id'] if home else './projects/'+w['id']+'.md')
        if preview and not w['links']: url = '#'+w['id']
        text = w['short']
        if preview:
            part = link(h(text),url) if url.startswith('https:') else '<a href="'+h(url)+'">'+h(text)+'</a>'
            rows.append('<tr><td><strong>'+part+'</strong></td><td>'+h(w['summary'])+'</td></tr>')
        else:
            rows.append('| **'+md_link(text,url)+'** | '+w['summary']+' |')
    # Use compact labels for the narrowest GitHub profile column.
    labels = {"Canvas 作业助手": "Canvas 助手", "SJTU 课堂实录助手": "课堂实录", "SJTU HPC Agent": "HPC\u00a0Agent"}
    tools = [(labels.get(t[0], t[0].removeprefix('SJTU ')), t[4]) for t in TOOLS[:3]]
    links = [('论文 DOI',P['url']),('全部仓库',GH+'?tab=repositories')]
    if home:
        links.insert(0,('体验六盏灯',home))
    if preview:
        anchors = lambda pairs: '　·　'.join(link(h(name),url) if url.startswith('https:') else '<a href="#home">'+h(name)+'</a>' for name,url in pairs)
        return (picture+'<p>'+h(D['intro'][0])+'</p><h3>精选项目</h3><div class="tablebox"><table><thead><tr><th>项目</th><th>我的工作</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table></div><h3>常用工具</h3><p>'+anchors(tools)+'</p><p>'+anchors(links)+'</p>')
    md = lambda pairs: ' · '.join(md_link(*pair) for pair in pairs)
    return '\n\n'.join([picture,D['intro'][0],'### 精选项目','| 项目 | 我的工作 |\n| :--- | :--- |\n'+'\n'.join(rows),'### 常用工具',md(tools),md(links)])+'\n'

def research():
    items=[]
    for w in W:
        detail=''
        if w['id']=='memory':
            detail='<p>'+bi(*w['note'])+'</p><div class="e5"><div class="condition">'+bi('读出层留出组合 · 六折完整还原次数','Exact reconstructions on combinations held out from the readout · Six folds')+'</div>'
            for yes,cn,en in [(False,'普通读出','Ordinary readout'),(True,'位置参数共享','Tied position readout')]:
                detail+='<div class="result">'+bi(cn,en)+'<span class="tiles '+('full' if yes else '')+'" aria-hidden="true">'+'<i></i>'*6+'</span><strong>'+('120' if yes else '0')+' / 120</strong></div>'
            detail+='</div>'
        labels=[link(bi(cn,en),url) for cn,en,url in w['links']]
        items.append('<article id="'+w['id']+'"><div class="meta">'+bi(*w['type'])+'</div><div><h3>'+bi(*w['name'])+'</h3><p>'+bi(*w['body'])+'</p>'+detail+('<div class="refs">'+''.join(labels)+'</div>' if labels else '')+'</div></article>')
    return ''.join(items)

def page(preview=False):
    tools=''.join('<a class="tool" href="'+h(url)+'" target="_blank" rel="noopener noreferrer"><b>'+bi(cn,en)+'</b><span>'+bi(a,b)+'</span><small>'+h(platform)+'</small></a>' for cn,en,a,b,url,platform in TOOLS)
    other=''.join(link(bi(a,b),u) for a,b,u in D['other'])
    authors=', '.join('<strong>'+h(a)+'</strong>' if a=='Jiaxi Guo' else h(a) for a in P['authors'])
    paper='<h3>'+link(h(P['title']),P['url'])+'</h3><p>'+authors+'<br><em>'+h(P['journal'])+'</em> · '+h(P['citation'])+'</p>'
    wrap=''
    if preview:
        wrap='''<div id="preview"><div class="modebar"><div><button data-view="gh" aria-pressed="true">GitHub 资料页</button><button data-view="web" aria-pressed="false">Pages 主页</button></div><button class="tone">深色</button></div><section id="readme"><div class="filetitle">Totheinfinity66y <span>/</span> README.md</div>'''+profile(True)+'</section></div>'
    return sub((SRC/'index.html').read_text('utf-8'), CSS=(SRC/'style.css').read_text('utf-8'), JS=(SRC/'app.js').read_text('utf-8'), PREVIEW=wrap, HIDE='hidden' if preview else '', RESEARCH=research(), TOOLS=tools, OTHER=other, PAPER=paper, GH=GH)

def write(name,s,check):
    path=ROOT/name
    if check:
        if not path.is_file() or path.read_bytes()!=s.encode():
            raise SystemExit('Refresh generated file with python3 build.py : '+name)
    else:
        path.parent.mkdir(exist_ok=True,parents=True)
        path.write_bytes(s.encode())

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--preview',type=Path)
    opt=parser.parse_args()
    assert not HOME or (HOME.startswith('https://') and not re.search(r'[\s<>")#?]',HOME))
    for theme in PALETTES:
        write('assets/profile-'+theme+'.svg',portrait(theme),opt.check)
        write('assets/profile-'+theme+'-compact.svg',portrait(theme,True),opt.check)
    for w in W:
        if w['links']:
            continue
        assert re.fullmatch('[a-z0-9-]+',w['id'])
        note = '\n\n'.join(['# '+w['name'][0], w['type'][0], w['body'][0], '## '+w['name'][1], w['body'][1]])+'\n'
        write('projects/'+w['id']+'.md',note,opt.check)
    write('README.md',profile(),opt.check)
    write('dist/index.html',page(),opt.check)
    if opt.preview:
        opt.preview.write_bytes(page(True).encode())
    print('All generated files match.' if opt.check else 'Built README.md, four SVGs and dist/index.html.')
