"""Summary tables and tests from results/raw.jsonl."""
import json,pathlib,itertools,statistics as st
from scipy.stats import mannwhitneyu
P=pathlib.Path(__file__).resolve().parent.parent
R=[json.loads(l) for l in (P/'results/raw.jsonl').read_text().splitlines()]
ORD=['random','coverage','killonly','roundrobin','propfuzz','propfuzz_b0']; out=[]
def p(*a): out.append(' '.join(map(str,a)))
def med(x): return st.median(x)
def iqr(x): q=st.quantiles(x,n=4,method='inclusive'); return f'{q[0]:g}-{q[2]:g}'
def a12(x,y): return sum((a>b)+.5*(a==b) for a in x for b in y)/(len(x)*len(y))
for pr in('tcas','replace'):
    I=json.load(open(P/f'build/{pr}/info.json')); NM=I['mutants'];NV=len(I['versions'])
    G={s:sorted([r for r in R if r['program']==pr and r['strategy']==s],key=lambda r:r['seed']) for s in ORD}
    p(f'\n## {pr}: {NM} mutants after TCE ({I["generated"]} generated, {I["tce_equivalent"]} equivalent, {I["tce_duplicate"]} duplicate), {NV} seeded faults')
    alive=set.intersection(*[set(r['alive']) for r in R if r['program']==pr]); p('mutants never killed by any run:',len(alive))
    p('| strategy | runs | inputs (median) | mutants killed @1% | @5% | @10% | @50% | @100% (IQR) | score % | faults @10% | @100% (IQR) |'); p('|'+'---|'*11)
    for s in ORD:
        g=G[s]; m=lambda k,i:[r[k][i] for r in g]; f=lambda i:f"{med(m('mut',i)):g}"
        p('|',s,'|',len(g),'|',f"{med([r['inputs'] for r in g]):g}",'|',f(0),'|',f(1),'|',f(2),'|',f(3),'|',f(4),f"({iqr(m('mut',4))})",'|',f"{100*med(m('mut',4))/NM:.1f}",'|',f"{med(m('fault',2)):g}",'|',f"{med(m('fault',4)):g} ({iqr(m('fault',4))})",'|')
    for k in('mut','fault'):
        T=[]
        for s in ORD:
            if s=='propfuzz': continue
            x=[r[k][4] for r in G['propfuzz']];y=[r[k][4] for r in G[s]]
            T.append((mannwhitneyu(x,y,alternative='two-sided').pvalue if len(set(x+y))>1 else 1.,s,a12(x,y)))
        T.sort();mx=0; p(f'\nPropFuzz vs others, {k} at 100% budget (Mann-Whitney, Holm within program and metric; A12>0.5 favours PropFuzz)')
        for i,(q,s,a) in enumerate(T): mx=max(mx,min(1,q*(len(T)-i))); p(f'- {s}: p={q:.4f}, Holm p={mx:.4f}, A12={a:.2f}')
    p('\nLevel reached at 10% budget -> killed later (PropFuzz runs pooled, mutants still alive at 10%)')
    for l in range(5):
        a=sum(r['lev'][l][0] for r in G['propfuzz']);b=sum(r['lev'][l][1] for r in G['propfuzz']); p(f'- level {l}: {b}/{a}'+(f' = {100*b/a:.0f}%' if a else ''))
(P/'results/summary.md').write_text('# PropFuzz pilot results\n'+'\n'.join(out),encoding='utf-8'); print('\n'.join(out))
