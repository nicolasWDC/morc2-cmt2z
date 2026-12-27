import csv
import tempfile
import unittest
from pathlib import Path
from analysis import ROOT, adjust, contrasts, exact, movement, run
from transport import cycle, scenarios


class Checks(unittest.TestCase):
    def test_exact(self):
        self.assertAlmostEqual(exact([0]*3+[1]*3), .1)
        self.assertEqual(exact([1]*8), 1)
        with self.assertRaises(ValueError):
            exact([1, 2])

    def test_bh(self):
        a = adjust(dict(a=.01, b=.04, c=.03))
        self.assertEqual(a, dict(a=.03,b=.04,c=.04))

    def test_contrasts(self):
        records = {(n,g):(p,raw,q) for n,g,p,raw,q in contrasts()}
        for name, value in [('dee2',-28.75),('recount3',-29.74)]:
            p,raw,q = records[name+'_RW_vs_WT','ARMCX1/SNPH']
            self.assertAlmostEqual(p,value,places=2)
            self.assertEqual((raw,q),('',''))
        self.assertGreater(records['CKp25_6wk','ARMCX1/SNPH'][0],0)
        self.assertNotIn(('organoid_E2_1706','ESR1'), records)

    def test_separate_endpoints(self):
        rows = {(line,compound):(v,p) for line,compound,v,p in movement()}
        self.assertEqual(rows['S135F','TubA_5'], (31.579,-4.64))

    def test_no_coupling(self):
        self.assertEqual(cycle(capture=0),cycle(capture=0,dephos=1,nf=.7))
        self.assertEqual(cycle()[1],cycle(forward=1.5)[1])
        with self.assertRaises(ValueError):
            cycle(restart=0)

    def test_scenarios(self):
        rows = list(scenarios())
        self.assertEqual(len(rows),30)
        self.assertIn([.5,'combined',-24.26,85.996],rows)
        for length,name,x,y in rows:
            self.assertGreater(min(x,y),-100)
            if name=='reference':
                self.assertEqual((x,y),(0.,0.))

    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as folder:
            run(Path(folder))
            for filename in ['contrasts.csv','transport.csv','mobility.csv']:
                def rows(root):
                    with (root/filename).open(encoding='utf-8',newline='') as f:
                        return list(csv.reader(f))
                a,b = rows(ROOT/'results'),rows(Path(folder))
                self.assertEqual(len(a),len(b))
                for row,expected in zip(b,a,strict=True):
                    for x,y in zip(row,expected,strict=True):
                        try:
                            self.assertAlmostEqual(float(x),float(y),places=8)
                        except ValueError:
                            self.assertEqual(x,y)
