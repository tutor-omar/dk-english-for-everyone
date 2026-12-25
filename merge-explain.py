import json,io,glob,os,re,sys
# merge content patches + isolate Latin runs inside the Arabic translation (bidi)
WRAP='<bdi dir="ltr">%s</bdi>'
LAT=re.compile(r"[A-Za-z][A-Za-z0-9'’\-\.\,\!\?\:\;\"\(\)/ ]*[A-Za-z0-9\.\!\?\)]|[A-Za-z]")
def wrap_ar(s):
    if not s: return s
    if '<bdi' in s or '<span dir="ltr"' in s: return s   # already isolated
    def rep(m):
        t=m.group(0)
        lead=t[:len(t)-len(t.lstrip())]; trail=t[len(t.rstrip()):]
        core=t.strip()
        return (lead or '')+ (WRAP % core) + (trail or '')
    return LAT.sub(rep,s)
out={}
files=sorted(glob.glob('/downloads/u[0-9]*.json'))
for f in files:
    d=json.load(io.open(f,encoding='utf-8'))
    for c in d.get('cards',[]):
        out[c['id']]={'en':c.get('explain_en','').strip(),'ar':wrap_ar(c.get('explain_ar','').strip())}
io.open('assets/dk-explain.js','w',encoding='utf-8').write('window.DK_EXPLAIN='+json.dumps(out,ensure_ascii=False)+';\n')
print('files',len(files),'cards',len(out),'bytes',os.path.getsize('assets/dk-explain.js'))
