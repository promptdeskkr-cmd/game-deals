"""Conservative Steam Windows requirement parser. Unknown text -> review, not guessed."""
import re
from html.parser import HTMLParser
class Review(ValueError):pass
class Plain(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.parts=[]
    def handle_starttag(self,tag,attrs):
        if tag in ('br','li','p','div','tr'):self.parts.append('\n')
    def handle_endtag(self,tag):
        if tag in ('li','p','div','tr'):self.parts.append('\n')
    def handle_data(self,data):self.parts.append(data)
def plain(raw):
    if not isinstance(raw,str) or len(raw)>50000:raise Review('invalid requirement text')
    p=Plain();p.feed(raw);return ''.join(p.parts).replace('\xa0',' ')
LABELS=r'Minimum|Recommended|OS(?:\s*\*)?|Processor|Memory|Graphics|DirectX|Network|Storage|Sound Card|Additional Notes|VR Support'
def fields(raw):
    s=plain(raw)
    hits=list(re.finditer(r'(?im)(?:^|\n)\s*('+LABELS+r')\s*:\s*',s))
    if not hits:raise Review('no recognizable labels')
    prefix=s[:hits[0].start()].strip()
    if prefix and not re.fullmatch(r'Requires a 64-bit processor and operating system',prefix,re.I):raise Review('unknown requirement header')
    out={}
    for i,m in enumerate(hits):
        k=re.sub(r'\s*\*$','',m.group(1).lower()).strip()
        if k in out:raise Review('duplicate label '+k)
        out[k]=' '.join(s[m.end():hits[i+1].start() if i+1<len(hits) else len(s)].split())
    if 'minimum' in out or 'recommended' in out:
        for k in ('minimum','recommended'):
            if k in out and out.pop(k) not in ('','Requires a 64-bit processor and operating system'):raise Review('unknown tier header')
    if not {'os','processor','memory','graphics','storage'}<=out.keys():raise Review('missing core Windows fields')
    return out
def norm(s):return re.sub(r'[^a-z0-9]','',s.lower())
def aliases(h,kind):
    out={}
    for m in h[kind]:
        if m['brand']=='ARM':continue
        n=m['name']; names={n}
        if kind=='CPU':
            names.add(re.sub(r'^(Intel Core|AMD Ryzen|AMD)\s+','',n,flags=re.I))
            names.add(re.sub(r'^Intel\s+','',n,flags=re.I))
            names.add(re.sub(r'^AMD\s+','',n,flags=re.I))
        else:
            names|={re.sub(r'^Radeon\s+','',n,flags=re.I),re.sub(r'\s+\d+GB$','',n,flags=re.I),re.sub(r'^(GTX|RTX) ',r'GeForce \1 ',n,flags=re.I)}
            for x in list(names):
                names|={m['brand']+' '+x}
        for a in names:
            k=norm(a);out.setdefault(k,set()).add(m['id'])
    return out
def alternatives(text,h,kind):
    a=aliases(h,kind);result=[]
    # Explicit OR only: commas, "equivalent", laptop, clocks, generic cores and mixed conditions reviewed.
    for seg in re.split(r'\s+(?:or)\s+|\s*/\s*',text,flags=re.I):
        seg=seg.replace('®','').replace('™','').strip();v=None
        if kind=='GPU':
            match=re.search(r'\s*\(?\s*(\d+)\s*GB(?:\s+VRAM)?\s*\)?\s*$',seg,re.I)
            if match:
                v=int(match.group(1));base=seg[:match.start()].strip()
                if not 1<=v<=128:raise Review('invalid VRAM')
                # exact variant name first, then unambiguous base.
                hits=a.get(norm(seg),set()) or a.get(norm(base),set())
            else:hits=a.get(norm(seg),set())
        else:hits=a.get(norm(seg),set())
        if len(hits)!=1:raise Review('unregistered or ambiguous '+kind+': '+seg[:100])
        mid=next(iter(hits))
        if kind=='GPU':
            # A named capacity variant must not conflict with explicit capacity.
            named=next(x['name'] for x in h[kind] if x['id']==mid)
            cap=re.search(r'(\d+)\s*GB$',named,re.I)
            if cap and (v is None or int(cap.group(1))!=v):raise Review('GPU variant capacity ambiguity')
            result.append({'id':mid,'vram':v})
        else:result.append(mid)
    if not result or len(result)>8:raise Review('invalid alternatives')
    return result
def amount(s,kind):
    pattern=r'(\d+)\s*GB(?:\s+RAM)?' if kind=='ram' else r'(\d+)\s*GB(?:\s+available\s+space)?(?:\s*\(?SSD(?:\s+required)?\)?)?'
    m=re.fullmatch(pattern,s,re.I)
    if not m or not 0<int(m.group(1))<=100000:raise Review('ambiguous '+kind)
    return int(m.group(1))
def tier(raw,h):
    f=fields(raw)
    f['os']=f['os'].replace('®','').replace('™','')
    # Explicit Windows 10/11 only. Unsupported requirements and extra notes never auto-pass.
    if not re.fullmatch(r'Windows\s+(?:10|11)(?:\s*(?:/|or|and)\s*(?:Windows\s+)?(?:10|11))?(?:\s*\(?64[- ]?bit\)?)?',f['os'],re.I):raise Review('OS or architecture ambiguous')
    if f.get('additional notes') or f.get('vr support') or f.get('network') or f.get('sound card'):raise Review('additional compatibility requirements')
    if f.get('directx') and not re.fullmatch(r'(?:Version\s+)?(?:11|12)',f['directx'],re.I):raise Review('DirectX requirement ambiguous')
    return {'cpu':alternatives(f['processor'],h,'CPU'),'gpu':alternatives(f['graphics'],h,'GPU'),'ram':amount(f['memory'],'ram'),'storage':amount(f['storage'],'storage'),'disk':'ssd' if re.search(r'\bSSD\b',f['storage'],re.I) else 'any','target':''}
def game(data,app,h):
    if data.get('type')!='game' or not data.get('platforms',{}).get('windows'):raise Review('not base Windows game')
    title=data.get('name')
    if not isinstance(title,str) or not 0<len(title)<=250:raise Review('missing title')
    raw=data.get('pc_requirements')
    if not isinstance(raw,dict):raise Review('no Windows requirement table')
    mn=tier(raw.get('minimum'),h);rc=tier(raw.get('recommended'),h)
    if rc['ram']<mn['ram'] or rc['storage']<mn['storage'] or (mn['disk']=='ssd' and rc['disk']!='ssd'):raise Review('nonmonotonic requirements')
    return {'id':'steam-'+app,'name':title,'en':title,'url':'https://store.steampowered.com/app/'+app+'/','min':mn,'rec':rc,'note':'Steam Windows 요구 사양 자동 구조화 · 추가 호환성/실제 FPS는 공식 페이지 확인.','source_type':'steam_store','review_state':'auto_parsed','directx':{'min':fields(raw['minimum']).get('directx',''),'rec':fields(raw['recommended']).get('directx','')}}
