"""Saved suites: gated PropFuzz vs three controls (Holm over the 3 comparisons, per program and metric)."""
import json,pathlib,statistics as st
from scipy.stats import mannwhitneyu
P=pathlib.Path(__file__).resolve().parent.parent
R=[json.loads(l) for l in (P/'results/saved.jsonl').read_text().splitlines()]; o=['# Saved-suite experiment (seeds 21-30, 10 runs each)']
for p in('tcas','replace'):
    g=lambda c,k:[r[k] for r in R if r['program']==p and r['config']==c]
    rows={'PropFuzz gated':('gated','saved','smut','sfault'),'Coverage':('coverage','saved','smut','sfault'),'Coverage + random, same size':('coverage','fsize','fmut','ffault'),'Kill-only gated':('killonly_gated','saved','smut','sfault'),'PropFuzz default':('propfuzz','saved','smut','sfault')}
    o+=[f'\n## {p}','| suite | runs | tests saved | mutants killed | faults detected |','|---|---|---|---|---|']
    for n,(c,a,b,d) in rows.items(): o.append(f'| {n} | {len(g(c,a))} | {st.median(g(c,a)):g} | {st.median(g(c,b)):g} | {st.median(g(c,d)):g} |')
    for m,ix in(('mutants',2),('faults',3)):
        x=g('gated',rows['PropFuzz gated'][ix]);T=[]
        for n in list(rows)[1:4]:
            y=g(rows[n][0],rows[n][ix]);T.append((mannwhitneyu(x,y,alternative='two-sided').pvalue if len(set(x+y))>1 else 1.,n,sum((a>b)+.5*(a==b) for a in x for b in y)/len(x)/len(y)))
        T.sort();mx=0
        for i,(q,n,e) in enumerate(T): mx=max(mx,min(1,q*(3-i)));o.append(f'- {m}: PropFuzz gated vs {n}: Holm p={mx:.4f}, A12={e:.2f}')
t='\n'.join(o);(P/'results/saved_summary.md').write_text(t,encoding='utf-8');print(t)
