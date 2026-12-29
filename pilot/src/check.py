# new binary with default settings must reproduce the first pilot exactly
import json,subprocess,pathlib
P=pathlib.Path('..'); n=0
for l in open('../results/raw.jsonl'):
    d=json.loads(l)
    if d['seed']<=(3 if d['program']=='tcas' else 1) and d['strategy'] in('propfuzz','killonly','propfuzz_b0') or (d['program']=='tcas' and d['strategy']=='coverage' and d['seed']<=3):
        r=json.loads(subprocess.run([f"../build/{d['program']}/fuzz.exe",d['program'],d['strategy'],str(d['seed']),str({'tcas':100000,'replace':50000}[d['program']]),f"../build/{d['program']}/seeds.txt"],capture_output=True,text=True).stdout); [r.pop(k) for k in('mruns','saved','smut','sfault')]; assert r==d,d; n+=1
print('reproduced',n,'pilot runs exactly')
