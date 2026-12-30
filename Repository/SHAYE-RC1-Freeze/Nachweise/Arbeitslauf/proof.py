from pathlib import Path
import os,json,shutil,subprocess
root=Path(os.environ['F'])/'proof'
e=Path(os.environ['R'])/'evidence'
a=next(Path(os.environ['A']).glob('*/images'))
before=[15,10,10,6,4,5,7,0,0,13,0,1,14,12,16,16,0,17,8,0,2,9,3]
after=['01','02','02','04-rift-home-futr','05-manifest-rest','06','07','08','09','10','', '12','13','09','02','02','17-ulmer-tester-140','18','10','20','21','22','23-kontakt-hover']
proof={}
for i,(b,c) in enumerate(zip(before,after),1):
 d=proof[f'OA-RC1-{i:02}']={}
 if b:
  p=a/f'image{b}.png'
  d['Audit']=p.name
  shutil.copyfile(p,root/p.name)
 else:d['V0.9.4']=f'vor-{i}.png'
 if c and i!=7:
  p=next(e.glob(f'rc1-{c}*.png'))
  d['RC1']=p.name
  shutil.copyfile(p,root/p.name)
 else:d['RC1']=f'neu-{i}.png'
(root/'reference.json').write_text(json.dumps(dict(commit=subprocess.check_output(['git','rev-parse','a0f94cf'],text=True).strip(),version='1.0.0-RC1',origin='http://127.0.0.1:4364',belege=proof),indent=2))
