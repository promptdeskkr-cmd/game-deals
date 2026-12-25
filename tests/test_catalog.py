import sys, unittest, tempfile, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from requirements_catalog import catalog_game,mb,split_tiers,merged_index,validate_catalog
from common import load
from collect_games import collect
from parse_requirements import Review
from test_collector import H,G,sample,deal,req
class CatalogTest(unittest.TestCase):
    def test_mb(self):
        self.assertEqual(mb('512 MB RAM','memory'),512)
        self.assertEqual(mb('3.5 GB free hard drive space','storage'),3500)
        self.assertIsNone(mb('256MB of system RAM (512 recommended for Vista)','memory'))
    def test_legacy(self):
        d=sample();d['steam_appid']=400;d['pc_requirements']={'minimum':'Minimum: 512MB RAM, 1.7 GHz Processor<br>Recommended: 1GB RAM'}
        g=catalog_game(d,'400',H,'legacy')
        self.assertEqual(g['tiers']['minimum']['ram_mb'],512)
        self.assertEqual(g['tiers']['recommended']['ram_mb'],1024)
        self.assertIsNone(g['tiers']['minimum']['storage_mb'])
    def test_partial_preserve(self):
        d=sample(cpu='Unknown CPU');d['steam_appid']=123
        c=[];calls=[]
        def prov(a):calls.append(a);return d
        gs,q,s=collect([deal(123)],H,G,{},prov,catalog=c)
        self.assertEqual(gs,G);self.assertEqual(s['partial_added'],1);self.assertEqual(q['steam:123']['state'],'partial')
        self.assertEqual(merged_index(gs,c)['123'],'steam-123')
        gs2,q2,s2=collect([deal(123)],H,gs,q,prov,catalog=c)
        self.assertEqual(len(c),1);self.assertEqual(calls,['123']);self.assertEqual(q,q2)
    def test_identity(self):
        d=sample();d['steam_appid']=124
        with self.assertRaises(Review):catalog_game(d,'123',H,'unknown')
    def test_dlc(self):
        d=sample();d['steam_appid']=123;d['type']='dlc'
        with self.assertRaises(Review):catalog_game(d,'123',H,'unknown')
    def test_transport_preserves_catalog(self):
        c=[];d=sample(cpu='Unknown CPU');d['steam_appid']=123
        def prov(a):
            if a=='123':return d
            raise OSError('transport')
        gs,q,s=collect([deal(123),deal(124)],H,G,{},prov,catalog=c)
        self.assertEqual(c,[]);self.assertEqual(s['transient'],1)
    def test_absent_recommended(self):
        d=sample();d['steam_appid']=123;d['pc_requirements'].pop('recommended')
        g=catalog_game(d,'123',H,'missing')
        self.assertNotIn('recommended',g['tiers'])
    def test_real_staged(self):
        c=load(ROOT/'tests/fixtures/v11/requirements-catalog.json')
        self.assertTrue(validate_catalog(c));self.assertEqual(len(c),28)
        self.assertEqual(sum(x['tiers'].get('minimum',{}).get('ram_mb') is not None for x in c),27)
        self.assertEqual(sum(x['tiers'].get('minimum',{}).get('storage_mb') is not None for x in c),26)
        self.assertEqual(load(ROOT/'tests/fixtures/v11/games.json'),G)
        self.assertEqual(len(load(ROOT/'tests/fixtures/v11/game-index.json')),34)
        self.assertEqual(len(load(ROOT/'tests/fixtures/v11/needs_review.json')),56)
if __name__=='__main__':unittest.main()
