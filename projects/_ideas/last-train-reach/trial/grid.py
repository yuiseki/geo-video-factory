import sys,re
from bs4 import BeautifulSoup
def grids(p):
    t=BeautifulSoup(open(p,'rb').read(),'lxml')
    for tb in t.find_all('table'):
        if tb.find('table'): continue
        rs=tb.find_all('tr')
        if len(rs)<5: continue
        g={}
        for i,r in enumerate(rs):
            j=0
            for c in r.find_all(['td','th']):
                while (i,j) in g: j+=1
                s=re.sub(r'\s+','',c.get_text())
                for a in range(int(c.get('rowspan') or 1)):
                    for b in range(int(c.get('colspan') or 1)): g[(i+a,j+b)]=(s,a==0 and b==0)
                j+=int(c.get('colspan') or 1)
        n=max(i for i,_ in g)+1;m=max(j for _,j in g)+1
        yield [[g.get((i,j),('',0)) for j in range(m)] for i in range(n)]
if __name__=='__main__':
    for f in sys.argv[1:]:
        G=next(grids(f)); print('##',f)
        for r in G[:5]: print([c[0] for c in r])
