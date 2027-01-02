import sys, unittest, copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from group_owner_register import group

def row(i, kind='use', asset='m-test', rights='unknown', route='/work/', source='a'*64):
    return dict(useId=kind+'-'+f'{i:024x}',route=route,subjectId='study',role='source' if kind=='origin' else 'image',assetId=asset,contentHash='b'*64,sourceHash=source,rights=rights)

class Tests(unittest.TestCase):
    def setUp(self):
        self.rows=[row(1),row(2,'use',rights='restricted',route='/'),row(3,'preview',rights='HOLD',source='b'*64),row(4,'origin',route='source:fixture'),row(5,asset='',rights='OPEN',source=''),row(6,asset='m-other')]
    def test_lossless(self):
        o=group(self.rows); self.assertEqual(o['recordCount'],6);self.assertEqual(o['groupCount'],3)
        actual=[{k:v for k,v in r.items() if k!='recordType'} for g in o['groups'] for r in g['members']];self.assertCountEqual([str(sorted(r.items())) for r in actual],[str(sorted(r.items())) for r in self.rows])
    def test_no_approvals(self):
        o=group(self.rows);self.assertEqual((o['status'],o['release'],o['approvals']),('DRAFT','HOLD',0));self.assertTrue(all(g['status']=='REVIEW_ONLY' for g in o['groups']))
    def test_mixed_rights_and_types(self):
        g=next(g for g in group(self.rows)['groups'] if g['key']==['asset','m-test']);self.assertEqual(g['rightsCounts'],{'HOLD':1,'restricted':1,'unknown':2});self.assertEqual(g['typeCounts'],{'CANDIDATE':2,'OBSERVATION':1,'ORIGIN':1});self.assertEqual(g['candidateSourceHashes'],['a'*64])
    def test_deterministic(self):self.assertEqual(group(self.rows),group(list(reversed(self.rows))))
    def test_duplicate(self):
        with self.assertRaises(ValueError):group(self.rows+[self.rows[0]])
    def test_bad_hash(self):
        r=copy.deepcopy(self.rows);r[0]['contentHash']='bad'
        with self.assertRaises(ValueError):group(r)
    def test_unknown_type(self):
        r=copy.deepcopy(self.rows);r[0]['useId']='approved-123'
        with self.assertRaises(ValueError):group(r)
    def test_unexpected_approval_field(self):
        r=copy.deepcopy(self.rows);r[0]['approved']=True
        with self.assertRaises(ValueError):group(r)
    def test_missing_source(self):
        r=copy.deepcopy(self.rows);r[0]['sourceHash']=''
        with self.assertRaises(ValueError):group(r)
    def test_origin_requires_source_route(self):
        r=copy.deepcopy(self.rows);r[3]['route']='/work/'
        with self.assertRaises(ValueError):group(r)
    def test_empty(self):
        with self.assertRaises(ValueError):group([])

if __name__=='__main__':unittest.main(verbosity=2)
