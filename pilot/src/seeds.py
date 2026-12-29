import re,pathlib
P=pathlib.Path(__file__).resolve().parent.parent
u=(P/'sir/tcas/testplans.alt/universe').read_text().splitlines(); (P/'build/tcas/seeds.txt').write_text('\n'.join(u))
out=[]
for l in (P/'sir/replace/testplans.alt/universe').read_text(encoding='latin-1').splitlines():
    m=re.match(r"\s*'([^']*)'\s+'([^']*)'\s*<",l)
    if m and m[1] and m[2] and all(32<=ord(c)<127 for c in m[1]+m[2]): out.append(m[1]+'\x01'+m[2])
(P/'build/replace/seeds.txt').write_text('\n'.join(out),encoding='latin-1'); print(len(u),len(out))
