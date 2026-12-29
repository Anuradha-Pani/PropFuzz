"""Follow-up experiments. Comparisons were fixed before the results: Holm correction covers all 10 per program and metric."""
import json,pathlib,statistics as st
from scipy.stats import mannwhitneyu
P=pathlib.Path(__file__).resolve().parent.parent
R=[json.loads(l) for l in (P/'results/followup.jsonl').read_text().splitlines()]
CMP=[('propfuzz','coverage'),('eq_propfuzz_free','eq_coverage'),('gated','propfuzz'),('gated','coverage'),('k1','propfuzz'),('k3','propfuzz'),('beta0','propfuzz'),('beta2','propfuzz'),('W500','propfuzz'),('W8000','propfuzz')]
o=['# Follow-up experiments (seeds 11-20, 10 runs each)','`eq_*`: equal number of inputs, mutant runs free. `gated`: mutants run only when the original run raised a level or added coverage.']
def a12(x,y): return sum((a>b)+.5*(a==b) for a in x for b in y)/(len(x)*len(y))
for p in('tcas','replace'):
    G={}
    for r in R:
        if r['program']==p: G.setdefault(r['config'],[]).append(r)
    o+=[f'\n## {p}','| config | runs | inputs | mutant runs | mutants killed | faults |','|---|---|---|---|---|---|']
    for c,g in G.items(): o.append(f"| {c} | {len(g)} | {st.median([r['inputs'] for r in g]):g} | {st.median([r['mruns'] for r in g]):g} | {st.median([r['mut'][4] for r in g]):g} | {st.median([r['fault'][4] for r in g]):g} |")
    for k in('mut','fault'):
        T=[]
        for a,b in CMP:
            x=[r[k][4] for r in G[a]];y=[r[k][4] for r in G[b]]
            T.append((mannwhitneyu(x,y,alternative='two-sided').pvalue if len(set(x+y))>1 else 1.,a,b,a12(x,y)))
        T.sort();mx=0;o.append(f'\n{k}: first vs second (A12>0.5 favours the first)')
        for i,(q,a,b,e) in enumerate(T): mx=max(mx,min(1,q*(len(T)-i)));o.append(f'- {a} vs {b}: p={q:.4f}, Holm p={mx:.4f}, A12={e:.2f}')
t='\n'.join(o);(P/'results/followup_summary.md').write_text(t.replace('all 9','all 10'),encoding='utf-8');print(t)
