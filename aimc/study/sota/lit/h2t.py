import sys, html.parser, re
class P(html.parser.HTMLParser):
    def __init__(s):
        super().__init__(); s.o=[]; s.skip=0
    def handle_starttag(s,t,a):
        if t in('script','style','noscript'): s.skip+=1
        if t in('p','br','div','li','h1','h2','h3','h4','tr','td','th','section','figcaption','title'): s.o.append('\n')
        if t=='meta':
            d=dict(a)
            if d.get('name','').startswith(('citation_','description','dc.')) or d.get('property','').startswith('og:'):
                s.o.append('\n[meta %s] %s\n'%(d.get('name') or d.get('property'), d.get('content','')))
    def handle_endtag(s,t):
        if t in('script','style','noscript') and s.skip: s.skip-=1
    def handle_data(s,d):
        if not s.skip: s.o.append(d)
p=P(); p.feed(open(sys.argv[1],errors='replace').read())
t=''.join(p.o); t=re.sub(r'[ \t\r\f\v]+',' ',t); t=re.sub(r'\n\s*\n+','\n',t)
print(t)
