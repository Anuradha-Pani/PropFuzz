"""Turns a SIR program into (a) an instrumented mutant-schemata build and (b) plain faulty versions.
Every mutation site is a macro call, so one source serves the original, each mutant and the probes."""
import re,sys,subprocess,pathlib,copy,concurrent.futures as cf,hashlib,json
from pycparser import c_parser,c_ast,c_generator
HERE=pathlib.Path(__file__).resolve().parent; PIL=HERE.parent
REL=['<','<=','>','>=','==','!=']; ARI={'+':'-','-':'+','*':'+'}
OPN={o:i for i,o in enumerate(REL+['+','-','*','&&','||'])}
SKIP={'main','get_line','Caseerror'}
def load(path):
    t=pathlib.Path(path).read_text(encoding='latin-1')
    t=re.sub(r'^\s*#\s*include.*$','',t,flags=re.M); t=re.sub(r'extern\s+void\s+exit\(\);','',t)
    t=t.replace('(void)fprintf','fprintf')
    r=subprocess.run(['gcc','-E','-P','-xc','-'],input=t,capture_output=True,text=True,encoding='latin-1')
    if r.returncode: raise RuntimeError(r.stderr)
    t=r.stdout
    t=re.sub(r'\bfputc\s*\(','rt_putc(',t); t=re.sub(r',\s*stdout\s*\)',')',t)
    t=re.sub(r'\bfprintf\s*\(\s*stdout\s*,','rt_printf(',t)
    for a in('abort','exit','isalnum'): t=re.sub(r'\b%s\s*\('%a,'rt_%s('%a,t)
    t=re.sub(r'^(main|patsize)\s*\(',r'int \1(',t,flags=re.M) # K&R implicit int
    return c_parser.CParser().parse(t)
def call(n,*a): return c_ast.FuncCall(c_ast.ID(n),c_ast.ExprList(list(a)))
class T:
    def __init__(s,bound): s.sites=[]; s.nc=0; s.fn=None; s.bound=bound; s.fns=[]; s.globs=set()
    def site(s,kind,op,val=0): s.sites.append((kind,op,val,s.fn)); return len(s.sites)-1
    def e(s,n):
        if n is None: return None
        t=type(n).__name__
        if t=='BinaryOp':
            l,r=s.e(n.left),s.e(n.right)
            if n.op in('&&','||'): return call('L%d'%s.site('L',n.op),l,r)
            if n.op in OPN: return call('B%d'%s.site('B',n.op),l,r)
            return c_ast.BinaryOp(n.op,l,r)
        if t=='Constant':
            if n.type=='string': return n
            v=n.value
            if n.type=='char': v=ord(eval(v)) if v!="'\\0'" else 0
            v=int(v) if isinstance(v,int) else int(v,0)
            return call('K%d'%s.site('K','k',v))
        if t=='UnaryOp':
            x=s.e(n.expr)
            if n.op=='!': return call('N%d'%s.site('N','!'),x)
            return c_ast.UnaryOp(n.op,x)
        if t=='ArrayRef': return c_ast.ArrayRef(s.e(n.name),call('CHK',s.e(n.subscript),c_ast.Constant('int',str(s.bound))))
        if t=='FuncCall':
            if n.name.name=='rt_printf': return n
            return c_ast.FuncCall(n.name,c_ast.ExprList([s.e(a) for a in n.args.exprs]) if n.args else None)
        if t=='Assignment':
            base=n.lvalue
            while hasattr(base,'name') and not isinstance(base.name,str): base=base.name
            g=isinstance(base,c_ast.ID) and base.name in s.globs
            return c_ast.Assignment(n.op,s.e(n.lvalue),call('RTG' if g else 'RTV',s.e(n.rvalue)))
        if t=='TernaryOp': return c_ast.TernaryOp(s.cond(n.cond),s.e(n.iftrue),s.e(n.iffalse))
        if t=='Cast': return c_ast.Cast(n.to_type,s.e(n.expr))
        if t=='ExprList': return c_ast.ExprList([s.e(x) for x in n.exprs])
        if t=='ID': return n
        raise NotImplementedError(t)
    def cond(s,n): i=s.nc; s.nc+=1; return call('RTC',c_ast.Constant('int',str(i)),s.e(n))
    def st(s,n):
        if n is None: return None
        t=type(n).__name__
        if t=='Compound': n.block_items=[s.st(x) for x in n.block_items or []]; return n
        if t=='If': n.cond=s.cond(n.cond); n.iftrue=s.st(n.iftrue); n.iffalse=s.st(n.iffalse); return n
        if t in('While','DoWhile'): n.cond=s.cond(n.cond); n.stmt=s.st(n.stmt); return n
        if t=='For': n.init=s.e(n.init); n.cond=s.cond(n.cond); n.next=s.e(n.next); n.stmt=s.st(n.stmt); return n
        if t=='Switch':
            i=s.nc; s.nc+=1; n.cond=call('RTS',c_ast.Constant('int',str(i)),s.e(n.cond)); n.stmt=s.st(n.stmt); return n
        if t in('Case','Default'): n.stmts=[s.st(x) for x in n.stmts or []]; return n
        if t=='Return':
            if n.expr: n.expr=call('RTR',s.e(n.expr))
            return n
        if t=='Decl':
            if n.init is None: # uninitialised locals become 0, so runs are deterministic
                td=type(n.type).__name__
                arr=td=='ArrayDecl' or (td=='TypeDecl' and getattr(n.type.type,'names',[''])[0]=='string')
                n.init=c_ast.InitList([c_ast.Constant('int','0')]) if arr else c_ast.Constant('int','0')
            else: n.init=call('RTV',s.e(n.init))
            return n
        if t in('Break','Continue','EmptyStatement'): return n
        return s.e(n)
    def run(s,ast):
        out=[]
        for x in ast.ext:
            if isinstance(x,c_ast.FuncDef):
                if x.decl.name in SKIP-{'Caseerror'}: continue
                x.decl.storage=['static']
                if x.decl.name!='Caseerror': s.fn=x.decl.name; s.fns.append(s.fn); x.body=s.st(x.body)
                x.body.block_items=[call('rt_tick')] + (x.body.block_items or []) if not any(isinstance(b,c_ast.Decl) for b in x.body.block_items or []) else x.body.block_items
            elif isinstance(x,c_ast.Decl):
                if isinstance(x.type,c_ast.FuncDecl): continue # prototypes are regenerated for every version
                x.storage=['static']
                s.globs.add(x.name)
            out.append(x)
        G=c_generator.CGenerator(); pro=[]
        for x in out:
            if isinstance(x,c_ast.FuncDef):
                rt=x.decl.type.type; ptr=''
                while isinstance(rt,c_ast.PtrDecl): ptr+='*'; rt=rt.type
                pro.append((x.decl.name,'static %s %s%s();'%(' '.join(rt.type.names),ptr,x.decl.name)))
        tds=[x for x in out if isinstance(x,c_ast.Typedef)]; rest=[x for x in out if not isinstance(x,c_ast.Typedef)]
        a=G.visit(c_ast.FileAST(tds)); b=G.visit(c_ast.FileAST(rest))
        return a+'\n'.join(q for _,q in sorted(pro))+'\n'+b
def muts(sites):
    m=[]
    for i,(k,op,v,fn) in enumerate(sites):
        if k=='B': alts=[o for o in REL if o!=op] if op in REL else [ARI[op]]; m+=[(i,OPN[o],0,fn,f'{op} -> {o}') for o in alts]
        elif k=='L': o='||' if op=='&&' else '&&'; m.append((i,OPN[o],0,fn,f'{op} -> {o}'))
        elif k=='K': m+=[(i,20,v+d,fn,f'{v} -> {v+d}') for d in(1,-1)]
        elif k=='N': m.append((i,21,0,fn,'!x -> x'))
    return m
def plain(sites,mut=None):
    h=[]
    for i,(k,op,v,_) in enumerate(sites):
        mm=mut if mut and mut[0]==i else None
        if k in'BL':
            o=[a for a,b in OPN.items() if b==mm[1]][0] if mm else op; h.append(f'#define {k}{i}(a,b) ((a){o}(b))')
        elif k=='K': h.append(f'#define K{i}() ({mm[2] if mm else v})')
        else: h.append(f'#define N{i}(a) ({"!!" if mm else "!"}(a))')
    h.append('#define RTC(i,x) (rt_tick(),(x))\n#define RTS(i,x) (x)\n#define RTV(x) (x)\n#define RTR(x) (x)\n#define RTG(x) (x)\n')
    return '\n'.join(h)
def instr(sites):
    h=[]
    for i,(k,*_) in enumerate(sites):
        h.append({'B':f'#define B{i}(a,b) rtB({i},(a),(b))','K':f'#define K{i}() rtK({i})','N':f'#define N{i}(a) rtN({i},(a)!=0)',
          'L':f'#define L{i}(a,b) (rtLA({i},(a)!=0)?rtLB({i},(b)!=0):rtLC({i}))'}[k])
    h.append('#define RTC(i,x) rtC(i,(x)!=0)\n#define RTS(i,x) rtS(i,x)\n#define RTV(x) rtV(x)\n#define RTR(x) rtR(x)\n#define RTG(x) rtG(x)\n')
    return '\n'.join(h)
DRV={'tcas':'''
int ENTRY(const int*v,const char*p,const char*u){(void)p;(void)u;initialize();Cur_Vertical_Sep=v[0];High_Confidence=v[1];Two_of_Three_Reports_Valid=v[2];
Own_Tracked_Alt=v[3];Own_Tracked_Alt_Rate=v[4];Other_Tracked_Alt=v[5];Alt_Layer_Value=v[6];Up_Separation=v[7];Down_Separation=v[8];
Other_RAC=v[9];Other_Capability=v[10];Climb_Inhibit=v[11];rt_printf("%d\\n",alt_sep_test());return 0;}''','replace':'''
int ENTRY(const int*v,const char*p,const char*u){static char P[100],S[100],a[100],b[100];int i;(void)v;for(i=0;i<100;i++)P[i]=S[i]=a[i]=b[i]=0;
for(i=0;p[i]&&i<99;i++)a[i]=p[i];for(i=0;u[i]&&i<99;i++)b[i]=u[i];
if(!getpat(a,P)){rt_printf("illegal from\\n");return 2;}if(!getsub(b,S)){rt_printf("illegal to\\n");return 3;}change(P,S);return 0;}'''}
CF=['gcc','-std=gnu89','-O2','-w','-I',str(HERE)]
def main(p):
    b=PIL/'build'/p; b.mkdir(parents=True,exist_ok=True); bound={'tcas':4,'replace':100}[p]
    root=PIL/'sir'/p; t=T(bound); body=t.run(load(root/'source.alt/source.orig'/f'{p}.c')); ms=muts(t.sites)
    src=lambda h,body,e:'#include "rt.h"\n'+h+'\n'+body+DRV[p].replace('ENTRY',e)
    (b/'body.c').write_text(body,encoding='latin-1')
    (b/'orig_instr.c').write_text(src(instr(t.sites),body,'entry_instr')); (b/'orig_plain.c').write_text(src(plain(t.sites),body,'entry_plain'))
    # Trivial Compiler Equivalence: compare optimised assembly with the original and with other mutants
    def asm(m):
        r=subprocess.run(CF+['-S','-xc','-','-o','-'],input=src(plain(t.sites,m),body,'entry_x'),capture_output=True,text=True)
        if r.returncode: raise RuntimeError(r.stderr[:500])
        return hashlib.sha1(r.stdout.encode()).hexdigest()
    with cf.ThreadPoolExecutor(4) as ex: hs=list(ex.map(asm,[None]+ms))
    seen={hs[0]}; keep=[]; eq=dup=0
    for m,h in zip(ms,hs[1:]):
        if h==hs[0]: eq+=1
        elif h in seen: dup+=1
        else: seen.add(h); keep.append(m)
    # seeded faults
    vs=[];ex_=[]; ref=body+plain(t.sites)
    d=root/'versions.alt/versions.orig'
    for v in sorted(d.iterdir(),key=lambda x:int(x.name[1:])):
        q=T(bound)
        try: vb=q.run(load(v/f'{p}.c'))
        except Exception as e: ex_.append((v.name,repr(e)[:80])); continue
        if p=='tcas' and v.name=='v38': ex_.append((v.name,'array-size fault: undefined behaviour, needs a memory checker')); continue
        if p=='replace' and v.name=='v19': ex_.append((v.name,'fault is in get_line, which the harness replaces')); continue
        if vb+plain(q.sites)==ref: ex_.append((v.name,'change is outside the tested functions')); continue
        (b/f'{v.name}.c').write_text(src(plain(q.sites),vb,'entry_'+v.name),encoding='latin-1'); vs.append(v.name)
    fns=t.fns; L=['#include "tab.h"',f'const int NS={len(t.sites)},NM={len(keep)},NF={len(fns)},NV={len(vs)},NC={t.nc};']
    L.append('const Site sites[]={'+','.join('{%d,%d}'%({'B':OPN.get(o,0),'L':OPN.get(o,0),'K':20,'N':21}[k],v) for k,o,v,_ in t.sites)+'};')
    L.append('const Mut muts[]={'+','.join('{%d,%d,%d,%d}'%(m[0],m[1],m[2],fns.index(m[3])) for m in keep)+'};')
    L+=['int entry_%s(const int*,const char*,const char*);'%v for v in vs]+['Entry vers[]={'+','.join('entry_'+v for v in vs)+'};']
    (b/'tab.c').write_text('\n'.join(L))
    json.dump(dict(program=p,sites=len(t.sites),generated=len(ms),tce_equivalent=eq,tce_duplicate=dup,mutants=len(keep),functions=fns,versions=vs,excluded=ex_,desc=[f'{m[3]}: {m[4]}' for m in keep]),open(b/'info.json','w'),indent=1)
    print(p,'sites',len(t.sites),'generated',len(ms),'equiv',eq,'dup',dup,'kept',len(keep),'versions',len(vs),'excluded',ex_)
main(sys.argv[1])
