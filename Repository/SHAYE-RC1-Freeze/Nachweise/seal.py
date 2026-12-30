from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
with (root/'SHA256SUMS').open('x') as out:
 for folder in ('site-private','proof','preview','Nachweise','.'):
  for p in sorted((root/folder).glob('*' if folder=='.' else '**/*')):
   if p.is_symlink() or not p.is_file() or 'Arbeitslauf' in p.parts or p.name in ('session.log','session.err','SHA256SUMS','START.md'):continue
   print(hashlib.sha256(p.read_bytes()).hexdigest(),p.relative_to(root),sep='  ',file=out)
