#!/usr/bin/env python3
"""Verify a local FTP ZIP or returned index.html against this qualified HTML. No network."""
from pathlib import Path
import hashlib,sys,zipfile
R=Path(__file__).resolve().parent
expected=(R/'SHAYE-Content-Desk-V2.5.2.html').read_bytes()
if len(sys.argv)!=2: raise SystemExit('Usage: python verify_ftp.py <ZIP or index.html>')
p=Path(sys.argv[1])
if p.suffix.lower()=='.zip':
 with zipfile.ZipFile(p) as z:
  if z.namelist()!=['index.html'] or z.testzip() is not None: raise SystemExit('FAIL: unexpected archive entries or CRC failure')
  actual=z.read('index.html')
else:actual=p.read_bytes()
if actual!=expected:raise SystemExit('FAIL: content mismatch')
print('PASS',p.name,'index.html',hashlib.sha256(actual).hexdigest())
