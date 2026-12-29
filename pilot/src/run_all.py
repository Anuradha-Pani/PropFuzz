"""Runs the pilot: 10 runs x 6 strategies x 2 programs, shared seeds 1..10. Resumable."""
import subprocess,json,pathlib,concurrent.futures as cf,sys
P=pathlib.Path(__file__).resolve().parent.parent; O=P/'results'; O.mkdir(exist_ok=True)
ST=['random','coverage','killonly','roundrobin','propfuzz','propfuzz_b0']; BUD={'tcas':100000,'replace':50000}
f=O/'raw.jsonl'; done={(d['program'],d['strategy'],d['seed']) for d in map(json.loads,f.read_text().splitlines())} if f.exists() else set()
jobs=[(p,s,i) for i in range(1,11) for p in BUD for s in ST if (p,s,i) not in done]
def go(j):
    p,s,i=j; r=subprocess.run([str(P/'build'/p/'fuzz.exe'),p,s,str(i),str(BUD[p]),str(P/'build'/p/'seeds.txt')],capture_output=True,text=True)
    if r.returncode: raise RuntimeError((j,r.returncode,r.stderr))
    return r.stdout.strip()
with cf.ThreadPoolExecutor(3) as ex, open(f,'a') as h:
    for x in ex.map(go,jobs): h.write(x+'\n'); h.flush()
print('complete',len(jobs))
