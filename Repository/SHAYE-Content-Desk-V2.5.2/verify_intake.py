#!/usr/bin/env python3
"""Independent SHAYE intake verifier. Never extracts or interprets user text as commands.
Checks structure, byte integrity, and the RC1 intake allowlist. An independently supplied
manifest hash additionally binds the checked artifact to a known export, not to an identity.
"""
from pathlib import Path
from hashlib import sha256
import argparse, json, re, stat, sys, unicodedata, zipfile
from urllib.parse import unquote, urlsplit
from datetime import date

LIMIT = 64 * 1024 * 1024
TEXT = {'00_README.md','01_AGENT_TASK.md','02_CONTENT.json','03_MEDIA_MANIFEST.json','04_COMPOSITION.json','05_REVIEW.json','MANIFEST.json','SHA256SUMS.txt'}
KINDS = {'image':set('png jpg jpeg webp gif avif bmp'.split()), 'video':set('mp4 webm mov m4v'.split()), 'font':set('woff woff2 ttf otf'.split())}
MEDIA = re.compile(r'media/(M[0-9]{2,6})\.(' + '|'.join(sorted(set.union(*KINDS.values()))) + r')\Z')
HEX = re.compile(r'[a-f0-9]{64}\Z')
SCHEMA = 'shaye-agent-intake/2'
LEGACY_SCHEMA = 'shaye-agent-intake/1'
CONTRACT = json.loads(Path(__file__).with_name('intake_contract.json').read_text(encoding='utf-8'))
COMMON = set(CONTRACT['common'])
PROFILES = {k:set(v) for k,v in CONTRACT['profiles'].items()}
MINIMUM = {k:[set(g) for g in groups] for k,groups in CONTRACT['minimum'].items()}
FIELD_RULES = CONTRACT['fields']
SINGLE = set('cover split poster palette type full'.split())
MULTI = set('comparison grid process sketch moodboard spreads video'.split())
MODULES = SINGLE | MULTI | {'overview','system','closing'}
ROLES = set('body hero thumbnail process result before after poster font'.split())
FIT = {'auto','cover','contain'}
MEDIA_KEYS = set('id path kind role bytes sha256 alt caption credit fit focal version'.split())
MODULE_KEYS = set('type title refs fit notes'.split())
REVIEW_KEYS = set('release permission scope conditions counts foundation conflict excluded'.split())
RECIPIENTS = {'codex':'codex','chatgpt':'chatgpt','antigravity':'antigravity'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def no_duplicates(pairs):
    d={}
    for k,v in pairs:
        require(k not in d, 'Duplicate JSON key')
        d[k]=v
    return d


def invalid_constant(v):
    raise ValueError('Non-JSON numeric constant: '+v)


def j(blob):
    return json.loads(blob.decode('utf-8'),object_pairs_hook=no_duplicates,parse_constant=invalid_constant)


def h(blob): return sha256(blob).hexdigest()


def signature(b,ext):
    if ext=='png': return b.startswith(b'\x89PNG\r\n\x1a\n')
    if ext in {'jpg','jpeg'}: return b.startswith(b'\xff\xd8\xff')
    if ext=='webp': return b[:4]==b'RIFF' and b[8:12]==b'WEBP'
    if ext=='gif': return b[:6] in {b'GIF87a',b'GIF89a'}
    if ext=='bmp': return b.startswith(b'BM')
    if ext=='avif': return b[4:8]==b'ftyp' and b[8:12] in {b'avif',b'avis'}
    if ext in {'mp4','mov','m4v'}: return b[4:8]==b'ftyp'
    if ext=='webm': return b.startswith(b'\x1a\x45\xdf\xa3')
    if ext in {'woff','woff2','otf','ttf'}: return b.startswith({'woff':b'wOFF','woff2':b'wOF2','otf':b'OTTO','ttf':b'\x00\x01\x00\x00'}[ext])
    return False


def text(v,limit=40000): return isinstance(v,str) and len(v)<=limit


def validate_field(key,value,schema):
    rule=FIELD_RULES[key]
    require(isinstance(value,str) and value.strip() and len(value.encode('utf-16-le'))//2<=rule['max'],'Invalid field length: '+key)
    if 'values' in rule: require(value in rule['values'],'Invalid enum: '+key)
    if rule['type']=='number':
        # /2 emits canonical decimal safe integers. Older packages may require re-export.
        require(re.fullmatch(r'-?(?:0|[1-9][0-9]{0,15})',value) and abs(int(value))<=9007199254740991,'Invalid integer: '+key)
    if rule['type']=='date':
        require(re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}',value),'Invalid date: '+key)
        date.fromisoformat(value)
    if rule['type']=='url':
        require(re.fullmatch(r'https://[^\s\\]+',value,re.I),'Invalid HTTPS URL: '+key)
        u=urlsplit(value);require(u.scheme=='https' and u.hostname and u.username is None and u.password is None,'Invalid HTTPS URL: '+key)
        _=u.port

def verify(source, expected_manifest=None):
    if expected_manifest is not None:
        require(isinstance(expected_manifest,str) and HEX.fullmatch(expected_manifest),'Invalid expected manifest SHA-256')
    # Apply byte limit to paths and seekable file objects, not just uncompressed entries.
    if isinstance(source,(str,Path)):
        require(Path(source).stat().st_size<=LIMIT,'ZIP size limit')
    else:
        pos=source.tell(); source.seek(0,2); size=source.tell(); source.seek(pos)
        require(size<=LIMIT,'ZIP size limit')
    with zipfile.ZipFile(source) as z:
        infos=z.infolist();names=[i.filename for i in infos]
        require(8<=len(names)<=1008 and len(names)==len(set(names)), 'Unexpected entry count or duplicate paths')
        require(TEXT<=set(names) and all(n in TEXT or MEDIA.fullmatch(n) for n in names),'Archive allowlist mismatch')
        require(sum(i.file_size for i in infos)<=LIMIT, 'Size limit')
        require(all(not i.is_dir() and stat.S_IFMT(i.external_attr>>16) in (0,stat.S_IFREG) and not i.flag_bits&1 and i.compress_type==zipfile.ZIP_STORED for i in infos),'Disallowed archive entry type')
        data={i.filename:z.read(i) for i in infos} # CRC checked, no extraction
        manifest_hash=h(data['MANIFEST.json'])
        if expected_manifest is not None: require(manifest_hash==expected_manifest,'Manifest differs from independently supplied SHA-256')
        manifest=j(data['MANIFEST.json']);require(isinstance(manifest,dict) and set(manifest)=={'schema','release','files'} and manifest['schema'] in {SCHEMA,LEGACY_SCHEMA} and manifest['release']=='HOLD' and isinstance(manifest['files'],list),'Invalid manifest')
        listed={}
        for f in manifest['files']:
            require(isinstance(f,dict) and set(f)=={'path','bytes','sha256'} and isinstance(f['path'],str) and f['path'] not in listed and type(f['bytes']) is int and f['bytes']>=0 and isinstance(f['sha256'],str) and HEX.fullmatch(f['sha256']),'Invalid/duplicate manifest item')
            listed[f['path']]=f
        require(set(listed)==set(names)-{'MANIFEST.json','SHA256SUMS.txt'},'Manifest coverage mismatch')
        for n,f in listed.items(): require(f['bytes']==len(data[n]) and f['sha256']==h(data[n]),'Manifest mismatch: '+n)
        sums={}
        for line in data['SHA256SUMS.txt'].decode('utf-8').splitlines():
            hash_,n=line.split('  ',1);require(HEX.fullmatch(hash_) and n not in sums,'Invalid/duplicate SHA-256 entry');sums[n]=hash_
        require(set(sums)==set(names)-{'SHA256SUMS.txt'} and all(h(data[n])==v for n,v in sums.items()),'Checksum coverage or hash mismatch')
        content=j(data['02_CONTENT.json']);review=j(data['05_REVIEW.json']);media=j(data['03_MEDIA_MANIFEST.json']);modules=j(data['04_COMPOSITION.json'])
        schema=manifest['schema']
        expected_keys={'schema','reference','recipient','release','fields'}|({'contract'} if schema==SCHEMA else set())
        require(isinstance(content,dict) and set(content)==expected_keys and content['schema']==schema and content['release']=='HOLD' and text(content['reference'],300) and content['reference'].strip(),'Invalid content envelope')
        if schema==SCHEMA:
            contract=content['contract']
            require(isinstance(contract,dict) and set(contract)=={'contentReference','catalogReference','catalogSha256','catalogSource','foundationHead'},'Invalid contract envelope')
            require(contract['contentReference']=='SHAYE V1.0.0-RC1 / 27812d1' and contract['catalogReference']==content['reference'] and isinstance(contract['catalogSha256'],str) and HEX.fullmatch(contract['catalogSha256']) and contract['catalogSource'] in {'embedded','imported'} and contract['foundationHead'] is None,'Invalid or unverified catalog/contract reference')
            if contract['catalogSource']=='embedded': require(content['reference']=='RC1 / 27812d1','Invalid embedded catalog reference')
        recipient=content['recipient'];require(isinstance(recipient,dict) and set(recipient)=={'profile','service'} and recipient['profile'] in {*RECIPIENTS,'other'} and text(recipient['service'],4000) and recipient['service'].strip(),'Invalid recipient envelope')
        if recipient['profile']!='other':
            require(unicodedata.normalize('NFC',recipient['service']).strip().lower()==RECIPIENTS[recipient['profile']],'Recipient service does not match profile; use explicit other profile for descriptive scopes')
        fields=content['fields'];require(isinstance(fields,dict) and fields.get('type') in PROFILES and fields.get('operation') in {'new','update','append'},'Unsupported content type/operation')
        require(set(fields)<=COMMON|PROFILES[fields['type']] and all(text(v) and v.strip() for v in fields.values()),'Unknown, inactive-profile or invalid content field')
        for key,value in fields.items(): validate_field(key,value,schema)
        required={'type','operation','title','summary','id' if fields['operation']=='new' else 'target'}
        require(required<=set(fields),'Missing content identity field')
        if 'target' in fields:
            raw=fields['target'];path=raw.split('#',1)[0];require(not re.search(r'[\\\s\x00-\x1f]',raw) and not re.search(r'%(?![a-fA-F0-9]{2})',path),'Malformed route');decoded=unquote(path,errors='strict')
            require(raw.startswith('/') and not raw.startswith('//') and decoded.startswith('/') and not decoded.startswith('//') and not re.search(r'[\\\s?#\x00-\x1f]',decoded) and not re.search(r'%[a-fA-F0-9]{2}',decoded) and not re.search(r'%2f',path,re.I) and not any(x in ('.','..') for x in decoded.split('/')) and not (fields['operation']=='new' and '#' in raw),'Unsafe target route')
        if 'verifiedHead' in fields: require(re.fullmatch(r'(?:[a-f0-9]{40}|[a-f0-9]{64})',fields['verifiedHead']),'Invalid commit hash')
        if 'id' in fields: require(re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',fields['id']),'Invalid content ID')
        if fields['operation']=='new':
            require(all(g&set(fields) for g in MINIMUM[fields['type']]),'Missing profile minimum')
            require(re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',fields['id']),'Invalid content ID')
            if fields['type']=='series': require(re.fullmatch(r'[a-z][a-z0-9-]{0,40}',fields['id']),'Invalid series intake ID')
        else: require('targetDetail' in fields,'Missing change instruction')
        require(isinstance(review,dict) and set(review)==REVIEW_KEYS and review['release']=='HOLD' and all(text(v) for k,v in review.items() if k!='counts'),'Invalid review envelope')
        require(isinstance(review['counts'],dict) and set(review['counts'])=={'editorial','technical','ai','rights'} and all(type(v) is int and v>=0 for v in review['counts'].values()),'Invalid review counts')
        require(isinstance(media,list) and len(media)<=1000 and isinstance(modules,list) and len(modules)<=300,'Invalid media/module count')
        ids={};paths=set()
        for m in media:
            require(isinstance(m,dict) and set(m) in (MEDIA_KEYS,MEDIA_KEYS|{'posterRef'}),'Invalid media fields')
            p=m['path'];match=MEDIA.fullmatch(p) if isinstance(p,str) else None
            require(match and match[1]==m['id'] and p not in paths and m['id'] not in ids and p in data,'Invalid media mapping')
            require(m['kind'] in KINDS and match[2] in KINDS[m['kind']] and m['role'] in ROLES and m['fit'] in FIT,'Invalid media kind, role or fit')
            require(all(text(m[k]) for k in ('alt','caption','credit','focal','version')) and type(m['bytes']) is int and m['bytes']>=0 and h(data[p])==m['sha256'] and len(data[p])==m['bytes'] and signature(data[p],match[2]),'Media metadata, bytes or signature mismatch')
            ids[m['id']]=m;paths.add(p)
        require(paths==set(names)-TEXT,'Media coverage mismatch')
        for m in media:
            if 'posterRef' in m: require((schema==LEGACY_SCHEMA or m['kind']=='video') and isinstance(m['posterRef'],str) and m['posterRef'] in ids and ids[m['posterRef']]['kind']=='image','Poster reference missing or invalid')
        for m in modules:
            require(isinstance(m,dict) and set(m)==MODULE_KEYS and m['type'] in MODULES and m['fit'] in FIT and text(m['title']) and text(m['notes']),'Invalid module fields')
            refs=m['refs'];require(isinstance(refs,list) and all(isinstance(x,str) and x in ids for x in refs),'Module reference missing')
            if m['type'] in SINGLE|MULTI:
                require(len(refs)==len(set(refs)) and all(ids[x]['kind']==('video' if m['type']=='video' else 'image') for x in refs),'Invalid module media type or duplicate')
                require(len(refs)==1 if m['type'] in SINGLE else len(refs)>=(2 if m['type']=='comparison' else 1),'Invalid module reference count')
        for k in ('cover','shareImage','fontPrimary'):
            if k in fields:require(fields[k] in ids and ids[fields[k]]['kind']==('font' if k=='fontPrimary' else 'image'),'Content media reference missing or incorrect kind')
        if fields['operation']=='new' and fields['type'] in {'family','series'}:
            if fields['type']=='series': require(all(m['alt'].strip() and m['caption'].strip() for m in media if m['kind']=='image'),'Missing series image descriptions')
            require(any(m['kind']==('font' if fields['type']=='family' else 'image') for m in media),'Missing required media kind')
        # Text is only decoded here; the verifier cannot validate the truth, privacy,
        # licensing, or safety of arbitrary creative text or embedded metadata.
        for name in ('00_README.md','01_AGENT_TASK.md'): data[name].decode('utf-8')
        return {'manifestSha256':manifest_hash,'files':len(names),'media':len(media),'release':'HOLD','externalManifestMatch':expected_manifest is not None,'schema':schema,'catalogProvenance':'declared-not-independently-verified' if schema==SCHEMA else 'legacy-unbound'}


if __name__=='__main__':
    try:
        parser=argparse.ArgumentParser(description=__doc__)
        parser.add_argument('archive',type=Path)
        parser.add_argument('--expected-manifest-sha256',help='Obtain independently from the confirmed export, not from the untrusted ZIP')
        args=parser.parse_args()
        print(json.dumps(verify(args.archive,args.expected_manifest_sha256),indent=2))
        print('PASS: structural integrity only. No authorship, rights or release authorization.')
    except Exception as e:
        print('FAIL:',e,file=sys.stderr);sys.exit(1)
