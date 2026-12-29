"""Saved-suite experiment, fresh seeds 21-30. Plan fixed before running. Resumable."""
import subprocess,json,pathlib,concurrent.futures as cf
P=pathlib.Path(__file__).resolve().parent.parent; f=P/'results/saved.jsonl'; BUD={'tcas':100000,'replace':50000}
D=json.loads
done={(d['program'],d['config'],d['seed']) for d in map(D,f.read_text().splitlines())} if f.exists() else set()
def one(p,c,s,i,gate,fill):
    r=subprocess.run([str(P/'build'/p/'fuzz.exe'),p,s,str(i),str(BUD[p]),str(P/'build'/p/'seeds.txt'),'10','0.5','2000',str(gate),'0',str(fill)],capture_output=True,text=True)
    if r.returncode: raise RuntimeError((p,c,i,r.stderr))
    d=D(r.stdout); d['config']=c; return d
def go(j):
    p,i=j; g=one(p,'gated','propfuzz',i,1,0)      # coverage is topped up to this run's suite size
    return [g,one(p,'coverage','coverage',i,0,g['saved']),one(p,'killonly_gated','killonly',i,1,0),one(p,'propfuzz','propfuzz',i,0,0)]
jobs=[(p,i) for p in('tcas','replace') for i in range(21,31) if (p,'gated',i) not in done]
with cf.ThreadPoolExecutor(3) as ex, open(f,'a') as h:
    for x in ex.map(go,jobs):
        for d in x: h.write(json.dumps(d)+'\n')
        h.flush()
print('complete',len(jobs)*4)
