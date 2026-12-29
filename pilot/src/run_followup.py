"""Four follow-up experiments, fresh seeds 11-20. Configurations fixed before running. Resumable."""
import subprocess,json,pathlib,concurrent.futures as cf
P=pathlib.Path(__file__).resolve().parent.parent; f=P/'results/followup.jsonl'
BUD={'tcas':100000,'replace':50000}; EQ={'tcas':20000,'replace':10000}
#        name: (strategy, equal_inputs, kmax, beta, W, gate, free)
C={'coverage':('coverage',0,10,.5,2000,0,0),'propfuzz':('propfuzz',0,10,.5,2000,0,0),
 'eq_coverage':('coverage',1,10,.5,2000,0,0),'eq_propfuzz_free':('propfuzz',1,10,.5,2000,0,1),   # E1
 'gated':('propfuzz',0,10,.5,2000,1,0),                                                           # E2
 'k1':('propfuzz',0,1,.5,2000,0,0),'k3':('propfuzz',0,3,.5,2000,0,0),                              # E3
 'beta0':('propfuzz',0,10,0,2000,0,0),'beta2':('propfuzz',0,10,2,2000,0,0),                        # E4
 'W500':('propfuzz',0,10,.5,500,0,0),'W8000':('propfuzz',0,10,.5,8000,0,0)}
done={(d['program'],d['config'],d['seed']) for d in map(json.loads,f.read_text().splitlines())} if f.exists() else set()
jobs=[(p,c,i) for i in range(11,21) for p in BUD for c in C if (p,c,i) not in done]
def go(j):
    p,c,i=j; s,e,*a=C[c]; r=subprocess.run([str(P/'build'/p/'fuzz.exe'),p,s,str(i),str((EQ if e else BUD)[p]),str(P/'build'/p/'seeds.txt'),*map(str,a)],capture_output=True,text=True)
    if r.returncode: raise RuntimeError((j,r.returncode,r.stderr))
    d=json.loads(r.stdout); d['config']=c; return json.dumps(d)
with cf.ThreadPoolExecutor(3) as ex, open(f,'a') as h:
    for x in ex.map(go,jobs): h.write(x+'\n'); h.flush()
print('complete',len(jobs))
