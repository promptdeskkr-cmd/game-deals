import sys, unittest, tempfile, json, shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from common import load,validate,steam_id,index_for
from legacy import array,extract_pc,ParseError
from parse_requirements import tier,game,Review
from collect_games import collect
from install_seed import install
H=load(ROOT/'tests/fixtures/hardware.json');G=load(ROOT/'tests/fixtures/games.json')
def req(cpu='Intel Core i5-6600',gpu='NVIDIA GTX 960 (4 GB)',ram=16,space=85,os='Windows 10 64-bit',extra='',storage=None):
    return '<ul><li><strong>OS:</strong> '+os+'</li><li><strong>Processor:</strong> '+cpu+'</li><li><strong>Memory:</strong> '+str(ram)+' GB RAM</li><li><strong>Graphics:</strong> '+gpu+'</li><li><strong>DirectX:</strong> Version 12</li><li><strong>Storage:</strong> '+(storage or str(space)+' GB available space')+'</li>'+extra+'</ul>'
def sample(**kw):return {'type':'game','name':'Synthetic test only','platforms':{'windows':True},'pc_requirements':{'minimum':req(**kw),'recommended':req(**kw)}}
def deal(n):return {'id':str(n),'title':'test','url':'https://store.steampowered.com/app/'+str(n)+'/'}
class Test(unittest.TestCase):
    def test_seed(self):self.assertTrue(validate(H,G));self.assertEqual(len(G),6)
    def test_id(self):self.assertEqual(steam_id('https://store.steampowered.com/app/123/foo/?x=1'),'123')
    def test_invalid_urls(self):
        for u in ['https://store.steampowered.com.evil.test/app/123','http://store.steampowered.com/app/123','https://store.steampowered.com/sub/123','https://user@store.steampowered.com/app/123']:
            self.assertIsNone(steam_id(u))
    def test_parse(self):
        r=tier(req(),H);self.assertEqual(r['cpu'],['i5-6600']);self.assertEqual(r['gpu'],[{'id':'gtx960','vram':4}])
    def test_ssd(self):self.assertEqual(tier(req(storage='85 GB available space (SSD required)'),H)['disk'],'ssd')
    def test_os_asterisk(self):self.assertEqual(tier(req().replace('<strong>OS:</strong>','<strong>OS *:</strong>'),H)['cpu'],['i5-6600'])
    def test_or(self):self.assertEqual(tier(req(cpu='Intel Core i5-6600 or AMD Ryzen 5 1400'),H)['cpu'],['i5-6600','r5-1400'])
    def test_variant(self):
        r=tier(req(gpu='GTX 1060 6GB'),H);self.assertEqual(r['gpu'][0],{'id':'gtx1060-6','vram':6})
    def test_ambiguous(self):
        for kw in [{'cpu':'4 cores or equivalent'},{'gpu':'GTX 1060'},{'gpu':'RTX 9999'},{'gpu':'GTX 960 or equivalent'},{'os':'Windows 7'},{'extra':'<li>Additional Notes: AVX2 required</li>'},{'storage':'85 GB SSD or HDD'},{'ram':0}]:
            with self.subTest(kw=kw):
                with self.assertRaises(Review):tier(req(**kw),H)
    def test_non_game(self):
        d=sample();d['type']='dlc'
        with self.assertRaises(Review):game(d,'123',H)
    def test_no_rec(self):
        d=sample();del d['pc_requirements']['recommended']
        with self.assertRaises(Review):game(d,'123',H)
    def test_nonmonotonic(self):
        d=sample();d['pc_requirements']['recommended']=req(ram=8)
        with self.assertRaises(Review):game(d,'123',H)
    def test_legacy(self):self.assertEqual(array("const DEALS=[{id:'x',title:'a\\'b',url:'https://x',},];",'DEALS')[0]['title'],"a'b")
    def test_no_eval(self):
        with self.assertRaises(ParseError):array("const DEALS=[evil()]",'DEALS')
    def test_duplicate_once(self):
        calls=[]
        def p(a):calls.append(a);return sample()
        gs,q,s=collect([deal(123),deal(123),deal(990080)],H,G,{},p)
        self.assertEqual(calls,['123']);self.assertEqual(len(gs),7);self.assertEqual(gs[:6],G);self.assertEqual(s['existing'],1)
        gs2,q2,s2=collect([deal(123)],H,gs,q,p)
        self.assertEqual(gs2,gs);self.assertEqual(calls,['123'])
    def test_review_no_repeat(self):
        calls=[]
        def p(a):calls.append(a);return sample(cpu='Unknown CPU')
        gs,q,s=collect([deal(123)],H,G,{},p)
        gs2,q2,s2=collect([deal(123)],H,gs,q,p)
        self.assertEqual(gs,G);self.assertEqual(q,q2);self.assertEqual(calls,['123']);self.assertEqual(s2['queued_skip'],1)
    def test_epic_queue(self):
        d={'id':'epic1','title':'x','url':'https://store.epicgames.com/en-US/p/x'}
        gs,q,s=collect([d,d],H,G,{},lambda _:self.fail('should not fetch'))
        self.assertEqual(len(q),1);self.assertEqual(gs,G)
    def test_transport_stop(self):
        def p(a):raise OSError('network')
        gs,q,s=collect([deal(123),deal(124)],H,G,{},p)
        self.assertEqual(gs,G);self.assertEqual(q,{});self.assertEqual(s['attempted'],1);self.assertEqual(s['transient'],1)
    def test_limit(self):
        gs,q,s=collect([deal(123),deal(124)],H,G,{},lambda _:sample(),max_new=1)
        self.assertEqual(len(gs),7);self.assertEqual(s['deferred'],1)
    def test_index(self):self.assertEqual(index_for(G)['990080'],'hogwarts')
    def test_zero_purchase(self):
        gs,q,s=collect([],H,G,{},lambda _:self.fail('no requests'))
        self.assertEqual(gs,G);self.assertEqual(s['attempted'],0)
    def test_invalid_data_abort(self):
        with self.assertRaises(AssertionError):collect([],H,G[:1],{},lambda _:None)
if __name__=='__main__':unittest.main()
