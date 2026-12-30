from html.parser import HTMLParser
from pathlib import Path
import re
from xml.etree import ElementTree
from urllib.parse import urlsplit
root = Path(__file__).resolve().parents[1]

class Check(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links = [], []
    def handle_starttag(self, t, a):
        d = dict(a)
        if d.get("id"): self.ids.append(d["id"])
        if t == 'a': self.links.append(d['href'])
        if t == 'script': assert not d.get("src")
        if t == 'link': assert d['rel']=='icon' and d['href'].startswith('data:image/svg+xml,')
        if t in ('img','iframe','object'): raise AssertionError('Unexpected external resource')

page = (root/'dist/index.html').read_text('utf-8')
readme=(root/'README.md').read_text('utf-8')
c=Check()
c.feed(page)
assert set(c.ids) >= {'home','cyp','memory','mpdd','tools','paper','research'}
assert len(c.ids)==len(set(c.ids)) and 'readme' not in c.ids
for a in c.links:
    if a.startswith('#'): assert a[1:] in c.ids, a
    else: assert urlsplit(a).scheme=='https',a
for a in re.findall(r'(?:src|srcset)="(.*?)"',readme):
    assert a.startswith('./assets/') and (root/a).exists()
    ElementTree.parse(root/a)
for path in (root/'dist').rglob('*'):
    assert path.is_file() and path.name=='index.html' and not path.is_symlink()
assert not re.search(r'chatgpt\.site|file://|/mnt/|/workspace/|127\.0\.0\.1',page+readme,re.I)
for a in re.findall(r'\]\((\./[^)]+)\)',readme):
    assert (root/a).is_file(), a
print('Page structure and local links OK')
# Markdown may wrap inline HTML across source tags in separate paragraphs.
assert readme.startswith('<div align="center">\n')
assert readme.count('<source media=')==3 and '</picture>' in readme
assert len(re.findall(r'!\[|<img ', readme))==1
# The project name is also its link, keeping the native table narrow on phones.
rows = [line for line in readme.splitlines() if line.startswith('| ')]
assert len(rows) >= 3 and all(line.count('|') == 3 for line in rows)
assert all('**[' in line and '](' in line for line in rows[2:])
