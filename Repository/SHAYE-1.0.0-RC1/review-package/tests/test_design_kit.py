import copy,json,tempfile,unittest,shutil
from pathlib import Path
from verify_kit import validate,render,check_skills,ROOT,CONTRACT,CSS

class ContractTests(unittest.TestCase):
    def setUp(self): self.data=json.loads(CONTRACT.read_text())
    def change(self, name, key, value):
        next(r for r in self.data['roles'] if r['name']==name)[key]=value
    def reject(self):
        with self.assertRaises(ValueError): validate(self.data)
    def test_valid(self): self.assertEqual(len(validate(self.data)),16)
    def test_duplicate_role(self): self.data['roles'].append(copy.deepcopy(self.data['roles'][0]));self.reject()
    def test_duplicate_css(self): self.data['roles'][1]['css']=self.data['roles'][0]['css'];self.reject()
    def test_missing_owner(self): self.data['roles'][0]['owner']='';self.reject()
    def test_css_injection(self): self.data['roles'][0]['css']='--studio-x; body{';self.reject()
    def test_bad_number(self): self.data['roles'][0]['value']=-1;self.reject()
    def test_touch_target(self): self.change('control.touch','value',1);self.reject()
    def test_ui_motion(self): self.change('motion.ui','value',151);self.reject()
    def test_missing_theme(self): self.change('color.canvas','value',{'dark':'#121212'});self.reject()
    def test_contrast_failure(self): self.change('color.ink','value',{'dark':'#121212','light':'#e0e0e0'});self.reject()
    def test_css_reproducible(self): self.assertEqual(render(self.data),CSS.read_text())
    def test_skill_mirror(self): self.assertEqual(check_skills(),4)
    def test_skill_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'integrations'
            for k in ['.agents','.claude']: shutil.copytree(ROOT/k,p/k)
            (p/'.claude/skills/shaye-design/SKILL.md').write_text('drift')
            with self.assertRaises(ValueError): check_skills(p)
if __name__=='__main__': unittest.main(verbosity=2)
