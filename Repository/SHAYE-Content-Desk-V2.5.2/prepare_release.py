#!/usr/bin/env python3
"""One verified HOLD archive. Only FTP-Upload/index.html is a deployable candidate; no network."""
from pathlib import Path
import hashlib,json,zipfile,tempfile,os,subprocess,sys,stat
if not __debug__: raise SystemExit('Do not use python -O; integrity checks require assertions.')
R=Path(__file__).resolve().parent; OUT=R.parent; H=R/'SHAYE-Content-Desk-V2.5.2.html';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
refs={'1.1':'eed72cc0c09f3a9aa3221b60b0f98457613855d204f5cfed7dd5db64396d22b5','1.2':'06f6914317ed14a30c392be2cac0c71a6dfa66726e1fcd049f3d9529e3d2c9f9','1.3':'fed64dee6a89a7508bfb1ca60efe830c8867d435307c52f0c198be7ff305c3f7','1.4':'54d0c7e09b24288c110bc3bda33b06a20845407524921aa7adb3ce71ef0a43f9','1.5':'0485fb65df39a8e5c9c260445bd730eaa49bcdc92e6c4a1e8a333d4e0b6474f2','1.6':'3ed60885685527303f859caa4fa08945ec1073f00b7e07813d5d2ad29e133047','2.0':'25c3c18676014d96505bd4d091cbb10219924ff273f789ff01dd37e6ad81bbd9','2.0.1':'16b1a50c40e77b4bd33c8945cfd895f62a51408e66d6dca8804a7449a2e06918','2.1':'d40cf15c53f84e30953a992652706cac726dc415b1f4644527eab405f3db56bc','2.2':'b1c1985c3d7caa1f4ba5e59b0d2811592b67f2d2fa4c69aca518a0ddf65945b7','2.3':'002eda284ba619c4eea4a2bb3dde941dfe4c50dc0ffa25d2f20466de91279d5c','2.4':'e24e238982ed4477276bad609832c6a71b90a9a32cac1cd6e7a4b200ce78a42b','2.5':'f294f82cbfca18777f673df8f37f00a7c621f93a6d9277a9b00648d1cac2c2a5','2.5.1':'3389a4e95952b8db81b2c3b2a26689e887554b757f6dd4f1581d652925645ad8'}
for v,h in refs.items():assert sha(R/f'reference/SHAYE-Content-Desk-V{v}.html')==h
subprocess.run(['node',str(R/'generate_contract.js'),'--check'],check=True,cwd=R)
qualified=sha(H);subprocess.run([sys.executable,str(R/'build.py')],check=True);assert sha(H)==qualified
for name,key,count in [('test-results.json','results',22),('revision-results.json','checks',7),('projects-results.json','results',11),('media-results.json','results',13),('composition-results.json','results',12),('agent-results.json','results',16),('product-results.json','results',10),('hardening-results.json','results',11),('foundation-bridge-results.json','results',12),('lifecycle-results.json','results',10),('editorial-results.json','results',11),('creative-results.json','results',11),('creative-delivery-results.json','results',2),('daily-driver-results.json','results',8),('daily-rollback-results.json','results',1),('real-hardening-results.json','results',3),('host-evidence-results.json','results',8)]:
 data=json.loads((R/'evidence'/name).read_text());assert data['sha256']==qualified and len(data[key])==count and all(x['status']=='PASS' for x in data[key]),name
assert json.loads((R/'evidence/foundation-bridge-results.json').read_text())['bridgeSha256']==sha(R/'foundation_bridge.py')
assert json.loads((R/'evidence/creative-results.json').read_text())['referenceToolSha256']==sha(R/'creative_reference.py')
native=json.loads((R/'evidence/native-results.json').read_text());assert native['sha256']==qualified and all(x['status'] in {'PASS','BLOCKED'} for x in native['results'].values())
platform=json.loads((R/'evidence/platform-results.json').read_text());assert platform['sha256']==qualified and set(platform['results'])=={'chromium','firefox','webkit'} and platform['results']['chromium']['status']=='PASS' and all(x['status'] in {'PASS','BLOCKED'} for x in platform['results'].values())
native_recovery=json.loads((R/'evidence/native-recovery-results.json').read_text());assert native_recovery['sha256']==qualified and set(native_recovery['results'])=={'chromium','firefox','webkit'}
assert all(set(v)=={'file','http'} and all(x['status'] in {'PASS','BLOCKED'} for x in v.values()) for v in native_recovery['results'].values())
assert json.loads((R/'evidence/daily-rollback-results.json').read_text())['referenceSha256']==refs['2.5.1']
restart=json.loads((R/'evidence/native-restart-results.json').read_text());assert restart['sha256']==qualified and set(restart['results'])=={'chromium','firefox','webkit'}
assert all(set(v)=={'file','http'} and all(x['status'] in {'PASS','BLOCKED'} for x in v.values()) for v in restart['results'].values())
assert json.loads((R/'evidence/real-hardening-results.json').read_text())['baselineSha256']==refs['2.5']
host=json.loads((R/'evidence/host-qualification-results.json').read_text());assert host['htmlSha256']==qualified and host['runnerSha256']==sha(R/'qualify_host.py') and host['publication']=='HOLD' and host['status'] in {'PASS','PARTIAL'}
for probe,name in [('native','native'),('platform_matrix','platform'),('native_recovery','native-recovery'),('native_restart','native-restart')]:
 assert host['probeSha256'][probe]==sha(R/'tests'/f'{probe}.py')
 row=host['results'][probe];assert row['status'] in {'PASS','BLOCKED'} and row['reportSha256']==sha(R/'evidence'/f'{name}-results.json') and row['logSha256']==sha(R/'evidence'/f'{name}.log')
assert json.loads((R/'evidence/host-evidence-results.json').read_text())['verifierSha256']==sha(R/'verify_host.py')
# Independently reverify the actual host reports at packaging time.
from verify_host import verify,PROBES
with tempfile.TemporaryDirectory() as td:
 t=Path(td)
 import shutil
 shutil.copyfile(R/'evidence/host-qualification-results.json',t/'HOST-QUALIFICATION.json')
 for probe,name in [('native','native'),('platform_matrix','platform'),('native_recovery','native-recovery'),('native_restart','native-restart')]:
  shutil.copyfile(R/'evidence'/f'{name}-results.json',t/PROBES[probe]);shutil.copyfile(R/'evidence'/f'{name}.log',t/f'{probe}.log')
 (t/'SHA256SUMS.txt').write_text(''.join(f'{sha(p)}  {p.name}\n' for p in sorted(t.iterdir())),encoding='utf-8')
 verified_host=verify(t);assert verified_host['status'] in {'PASS','PARTIAL'}
# Preserve critical local integration tools and versioned contracts exactly.
for name,digest in {'foundation_bridge.py':'040d0cb26d72575601b432fb76f62b022165d926636b4186806e7be9966dda40','verify_intake.py':'38c6708cf2bf3bd76802dccec001568d1be6a677dc63ab00a2d2e13ade17b38b','intake_contract.json':'38b27ac9dff150db03bad28a40008d31766bc118914235db3603d2a0e8e8f940','creative_reference.py':'1689f5b5ee9e49808d3252e9e35213ccba91bc79c9717b3ac7568c1d95b69152'}.items():assert sha(R/name)==digest,name
files=['README.md','ROADMAP.md','FTP-ALFAHOSTING.md','ABNAHMEBERICHT.md','PRAXISABNAHME.md','run_qualification.py','build.py','prepare_release.py','verify_ftp.py','verify_intake.py','generate_contract.js','intake_contract.json','requirements-test.txt','FOUNDATION-INTEGRATION.md','LIFECYCLE-RECOVERY.md','EDITORIAL-PRODUCTIVITY.md','CREATIVE-WORKSPACE.md','DAILY-DRIVER.md','REAL-ENVIRONMENT.md','NATIVE-ACCEPTANCE.md','qualify_host.py','verify_host.py','foundation_bridge.py','creative_reference.py',H.name]+[f'reference/SHAYE-Content-Desk-V{v}.html' for v in refs]
files += ['src/'+x for x in ['shell.html','base.css','workspace.css','projects.css','media.css','definitions.js','model.js','render.js','validation.js','delivery.js','workspace.js','projects.js','media.js','composition.js','composition.css','agent-delivery.js','agent-delivery.css','lifecycle.js','lifecycle.css','editorial.js','editorial.css','creative.js','creative.css','events.js']]
files += ['tests/'+x for x in ['qualify.py','revision.py','projects.py','media.py','composition.py','native.py','agent_delivery.py','product.py','hardening.py','platform_matrix.py','foundation_bridge_test.py','lifecycle.py','editorial.py','creative.py','creative_delivery.py','daily_driver.py','daily_rollback.py','native_recovery.py','native_restart.py','browser_support.py','real_hardening.py','host_evidence_test.py']]
files += ['evidence/'+x for x in ['qualify.log','revision.log','projects.log','media.log','native.log','test-results.json','revision-results.json','projects-results.json','media-results.json','native-results.json','desktop-dark.png','desktop-light.png','review-dark.png','mobile-dark.png','projects-dark.png','projects-light.png','projects-mobile.png','media-dark.png','media-light.png','media-inspector.png','media-mobile.png','composition.log','composition-results.json','composition-dark.png','composition-light.png','composition-mobile-preview.png','composition-inspector.png','composition-mobile.png','agent_delivery.log','agent-results.json','delivery-dark.png','delivery-mobile.png','product.log','product-results.json','v2-review-flow.png','v2-projects-dark.png','v2-projects-light.png','hardening.log','hardening-results.json','platform.log','platform-results.json','foundation-bridge.log','foundation-bridge-results.json','lifecycle.log','lifecycle-results.json','lifecycle-desktop.png','editorial.log','editorial-results.json','editorial-desktop.png','creative.log','creative-results.json','creative-composition.png','creative-photography.png','creative-typography.png','creative-video.png','creative_delivery.log','creative-delivery-results.json','daily-driver.log','daily-driver-results.json','daily-driver.png','daily-rollback.log','daily-rollback-results.json','native-recovery.log','native-recovery-results.json','native-restart.log','native-restart-results.json','real-hardening.log','real-hardening-results.json','host-qualification-results.json','host-evidence-results.json','host-evidence.log']]
assert len(files)==len(set(files))
for name in files:assert (R/name).is_file() and not (R/name).is_symlink(),name
assert (R/'FTP-Upload/index.html').read_bytes()==H.read_bytes(), 'FTP copy differs from qualified HTML'
entries={n:(R/n).read_bytes() for n in files};entries['FTP-Upload/index.html']=H.read_bytes();assert [n for n in entries if n.startswith('FTP-Upload/')]==['FTP-Upload/index.html']
# Simulated controlled file update and byte-identical rollback; no network writes.
with tempfile.TemporaryDirectory(dir=OUT) as tmp:
 T=Path(tmp);web=T/'webroot';web.mkdir();
 for version in ('1.6','2.0','2.0.1','2.1','2.2','2.3','2.4','2.5','2.5.1'):
  old=entries[f'reference/SHAYE-Content-Desk-V{version}.html'];(web/'index.html').write_bytes(old);(web/'index.next').write_bytes(entries['FTP-Upload/index.html']);os.replace(web/'index.next',web/'index.html');assert sha(web/'index.html')==qualified;(web/'index.next').write_bytes(old);os.replace(web/'index.next',web/'index.html');assert (web/'index.html').read_bytes()==old
 entries['PACKAGE-CHECK.md']=(f'# Paketprüfung V2.5.2\n\n- Release HOLD; keine produktive Installation.\n- HTML SHA-256: `{qualified}`\n- 168/168 synthetische Prüfgruppen (160 Bestand + 8 neue Nachweisprüfungen) bestanden. Alle Nachweise an finalen HTML-Hash gebunden. Host-Prüflauf {verified_host["status"]}, {verified_host["counts"]["PASS"]} PASS und {verified_host["counts"]["BLOCKED"]} BLOCKED (separate Prüfungen, nicht in den 168 enthalten). Native Speicher-, Neustart-, weitere Engine- und reale Produktabnahme offen.\n- Referenzstände V1.1–V2.5.1 unverändert; kritische CLI- und Intake-Dateien byteidentisch.\n- Deterministischer Rebuild bytegleich; ausschließlich FTP-Upload/index.html, byteidentisch zur Offline-Datei.\n- Lokaler Dateiaustausch und Rollback auf V1.6, V2.0, V2.0.1, V2.1, V2.2, V2.3, V2.4, V2.5 und V2.5.1 bytegleich geprüft. Recovery-Rundlauf V2.5.2 ↔ V2.5.1 separat nachgewiesen.\n- Explizite Dateiliste; Manifest für alle Nutzdateien (nicht sich selbst). ZIP-CRC-, Pfad-, Byte- und Hashprüfung vor lokalem atomarem Dateiaustausch. Keine privaten Nutzerdateien oder eingebetteten ZIP-Dateien.\n').encode('utf-8')
 (R/'PACKAGE-CHECK.md').write_bytes(entries['PACKAGE-CHECK.md'])
 entries['SHA256SUMS.txt']=''.join(f'{hashlib.sha256(blob).hexdigest()}  {name}\n' for name,blob in sorted(entries.items())).encode()
 (R/'SHA256SUMS.txt').write_bytes(entries['SHA256SUMS.txt'])
 archive=T/'SHAYE-Content-Desk-V2.5.2.zip'
 with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for name,blob in sorted(entries.items()):
   info=zipfile.ZipInfo(name,(2026,12,31,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16;z.writestr(info,blob,compresslevel=9)
 with zipfile.ZipFile(archive) as z:
  assert z.namelist()==sorted(entries) and z.testzip() is None
  for n,b in entries.items():
   assert not Path(n).is_absolute() and '..' not in Path(n).parts and not stat.S_ISLNK(z.getinfo(n).external_attr>>16) and z.read(n)==b
  assert [n for n in z.namelist() if n.startswith('FTP-Upload/')]==['FTP-Upload/index.html'];assert z.read('FTP-Upload/index.html')==z.read(H.name)
  for line in z.read('SHA256SUMS.txt').decode().splitlines():
   hash_,name=line.split('  ',1);assert hashlib.sha256(z.read(name)).hexdigest()==hash_
 dest=OUT/archive.name;os.replace(archive,dest)
 print(f'PASS: {len(entries)} allowlisted files, FTP only index.html, byte-identical rollback; SHA-256 {sha(dest)}; HOLD')
