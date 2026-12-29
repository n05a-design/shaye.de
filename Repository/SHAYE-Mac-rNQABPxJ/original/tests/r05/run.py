import os,tempfile
os.environ["TMPDIR"]=os.path.realpath(tempfile.gettempdir())
import json,sys,subprocess
from pathlib import Path
src=Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
rows=[]
for file in sorted(Path(__file__).parent.glob('probe_*')):
    rows.extend(json.loads(subprocess.check_output([sys.executable if file.suffix=='.py' else 'node',str(file),str(src)],timeout=70)))
rows.sort(key=lambda x:x['test'])
print(json.dumps(rows,ensure_ascii=False,indent=2))
if [r['test'][:3] for r in rows]!=[f'S{i:02}' for i in range(1,15)] or not all(r['expected_met'] is True for r in rows):sys.exit(1)
