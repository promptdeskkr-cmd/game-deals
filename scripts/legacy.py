"""Read a restricted JS-literal subset; never evaluate repository code."""
import re, json
from pathlib import Path
class ParseError(ValueError): pass
class Literal:
    def __init__(self,s): self.s=s; self.i=0
    def ws(self):
        while True:
            m=re.match(r'\s+|//[^\n]*|/\*.*?\*/',self.s[self.i:],re.S)
            if not m: return
            self.i+=len(m.group())
    def take(self,x):
        self.ws()
        if self.s.startswith(x,self.i): self.i+=len(x); return True
        return False
    def need(self,x):
        if not self.take(x): raise ParseError(f'expected {x} at {self.i}')
    def word(self):
        self.ws(); m=re.match(r'[A-Za-z_$][\w$]*',self.s[self.i:])
        if not m: raise ParseError(f'expected identifier at {self.i}')
        self.i+=len(m.group());return m.group()
    def string(self):
        self.ws(); q=self.s[self.i]; self.i+=1; out=[]
        while self.i<len(self.s):
            c=self.s[self.i];self.i+=1
            if c==q:return ''.join(out)
            if c in '\r\n':raise ParseError('newline in string')
            if c!='\\':out.append(c);continue
            if self.i>=len(self.s):break
            c=self.s[self.i];self.i+=1
            if c in 'u x'.split():
                n=4 if c=='u' else 2;out.append(chr(int(self.s[self.i:self.i+n],16)));self.i+=n
            else:out.append({'n':'\n','r':'\r','t':'\t','b':'\b','f':'\f','v':'\v'}.get(c,c))
        raise ParseError('unterminated string')
    def seq(self,end):
        out=[]
        if self.take(end):return out
        while True:
            out.append(self.val())
            if self.take(end):return out
            self.need(',')
            if self.take(end):return out
    def val(self):
        self.ws()
        if self.i>=len(self.s):raise ParseError('unexpected end')
        c=self.s[self.i]
        if c in ('"',"'"):return self.string()
        if self.take('['):return self.seq(']')
        if self.take('{'):
            o={}
            if self.take('}'):return o
            while True:
                self.ws();k=self.string() if self.s[self.i] in ('"',"'") else self.word()
                self.need(':')
                if k in o:raise ParseError('duplicate key')
                o[k]=self.val()
                if self.take('}'):return o
                self.need(',')
                if self.take('}'):return o
        m=re.match(r'-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?',self.s[self.i:])
        if m:
            self.i+=len(m.group());return json.loads(m.group())
        w=self.word()
        if w in ('true','false','null'):return {'true':True,'false':False,'null':None}[w]
        if w not in ('req','gpuReq'):raise ParseError('unsupported expression '+w)
        self.need('(');args=self.seq(')')
        if w=='gpuReq' and len(args) in (1,2):return {'id':args[0],'vram':args[1] if len(args)==2 else None}
        if w=='req' and len(args) in (5,6):return dict(zip(('cpu','gpu','ram','storage','disk','target'),args+([''] if len(args)==5 else [])))
        raise ParseError('invalid helper arguments')
def array(text,name):
    matches=list(re.finditer(r'\b(?:const|let|var)\s+'+re.escape(name)+r'\s*=\s*(?=\[)',text))
    if len(matches)!=1:raise ParseError(f'expected exactly one {name} literal, found {len(matches)}')
    p=Literal(text[matches[0].end():]);a=p.val()
    if not isinstance(a,list):raise ParseError(f'{name} is not array')
    return a
def extract_pc(text):
    def parts(name):
        rows=array(text,name)
        return [dict(zip(('id','name','brand','score'),r)) if isinstance(r,list) and len(r)==4 else r for r in rows]
    return {'CPU':parts('CPU'),'GPU':parts('GPU')},array(text,'GAMES')
