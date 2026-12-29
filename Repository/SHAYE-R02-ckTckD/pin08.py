import os,sys,hashlib,json
from pathlib import Path
sys.path.insert(0,'scripts')
import public08 as p
from tempfile import TemporaryDirectory
root=Path(os.environ['R'])
t=Path('tests/inputs08.sha256')
rows=t.read_text().splitlines()
print('changed inputs', [row.split()[1] for row in rows if p.digest(Path(row.split()[1]).read_bytes())!=row.split()[0]])
new=''.join(p.digest(Path(row.split()[1]).read_bytes())+'  '+row.split()[1]+'\n' for row in rows)
(root/'inputs08.sha256').write_text(new)
