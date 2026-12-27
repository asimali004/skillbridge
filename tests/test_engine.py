import json, subprocess, unittest
from pathlib import Path
from skillbridge import load, resolve, compare, rank
class EngineTest(unittest.TestCase):
    def setUp(self):
        self.d={'features':[['a','A','skills'],['b','B','knowledge']],
                'roles':[['a','Source',[[5,2],[5,4]]],['b','Target',[[5,4],[5,2]]]]}
    def test_direction_and_weight(self):
        a,b=self.d['roles']; x=compare(self.d,a,b)
        self.assertAlmostEqual(x['score'],100*2/3)
        self.assertEqual(x['gaps'][0]['name'],'A')
        self.assertEqual(x['coverage'],100)
    def test_missing_not_zero(self):
        a,b=self.d['roles'];a[2][0]=[None,None]
        x=compare(self.d,a,b)
        self.assertIsNone(x['score']);self.assertEqual(x['missing_target_features'],1)
        self.assertAlmostEqual(x['coverage'],100/3)
    def test_self_and_reverse(self):
        d=load();a=resolve(d,'15-1252.00');b=resolve(d,'15-2051.00')
        self.assertAlmostEqual(compare(d,a,a)['score'],100)
        self.assertNotEqual(compare(d,a,b)['score'],compare(d,b,a)['score'])
    def test_real_dataset(self):
        d=load();self.assertEqual(len(d['roles']),910);self.assertEqual(len(d['features']),68)
        self.assertEqual(len({r[0] for r in d['roles']}),910)
        for r in d['roles']:
            self.assertEqual(len(r[2]),68)
            for i,l in r[2]:
                self.assertTrue(i is None or 1<=i<=5)
                self.assertTrue(l is None or 0<=l<=7)
        self.assertEqual(len(d['sources']),4)
    def test_ranked(self):
        d=load();a=resolve(d,'15-1252.00');rows=rank(d,a,'engineer')
        self.assertGreater(len(rows),5)
        self.assertEqual(rows,sorted(rows,key=lambda r:(-r['score'],-r['coverage'],r['code'])))
    def test_ambiguous(self):
        with self.assertRaises(ValueError):resolve(load(),'engineer')
    def test_offline_web_data_identical(self):
        p=Path(__file__).resolve().parents[1]
        j=(p/'docs/data.js').read_text().strip()
        self.assertEqual(json.loads(j[len('window.SKILLBRIDGE_DATA='):-1]),load())
    def test_js_python_parity(self):
        p=Path(__file__).resolve().parents[1]
        d=load();pairs=[(0,1),(12,83),(32,501),(410,807),(900,909)]
        js="const fs=require('fs'),e=require('./docs/engine.js'),d=JSON.parse(fs.readFileSync('skillbridge/data/onet.json'));console.log(JSON.stringify("+json.dumps(pairs)+".map(([a,b])=>e.compare(d,d.roles[a],d.roles[b]))))"
        out=json.loads(subprocess.check_output(['node','-e',js],cwd=p,text=True))
        for (a,b),j in zip(pairs,out):
            x=compare(d,d['roles'][a],d['roles'][b])
            if x['score'] is None:self.assertIsNone(j['score'])
            else:self.assertAlmostEqual(x['score'],j['score'])
            self.assertAlmostEqual(x['coverage'],j['coverage'])
            self.assertEqual([r['feature_id'] for r in x['gaps']],[r['feature_id'] for r in j['gaps']])
if __name__=='__main__':unittest.main()
