"""Publish only the named, SHA-256 checked public molecular data in this manifest."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time
import urllib.request
import shutil
import sys

repo = 'nicolasWDC/morc2-cmt2z'
url = 'https://api.github.com/repos/' + repo
config = json.loads(Path('upload.json').read_text())
ref = config['tag']
rid = int(config['release'])
assert os.environ['GITHUB_REPOSITORY'] == repo
assert re.fullmatch('molecular-raw-[A-Za-z0-9._-]+', ref)
assert __debug__
headers = {'Authorization': 'Bearer ' + os.environ['GH_TOKEN'], 'User-Agent': 'morc2-release'}


def api(path, body=None):
    req = urllib.request.Request(url + path, headers=headers,
                                 data=json.dumps(body).encode() if body else None,
                                 method='PATCH' if body else 'GET')
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.load(r)


def digest(f):
    with open(f,'rb') as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_data(item):
    path = Path(item['name'])
    with path.open('wb') as out:
        for part in item['parts']:
            assert re.fullmatch('[a-f0-9]{40}', part['oid'])
            req = urllib.request.Request(url+'/git/blobs/'+part['oid'],
                     headers={**headers, 'Accept':'application/vnd.github.raw+json'})
            for attempt in range(5):
                try:
                    with urllib.request.urlopen(req,timeout=180) as r:
                        data = r.read()
                    assert len(data) == part['bytes'] and hashlib.sha256(data).hexdigest() == part['sha256']
                    break
                except Exception:
                    if attempt==4:
                        raise
                    time.sleep(2**(attempt+1))
            out.write(data)
    validate(path,item)


def validate(f,item):
    assert f.stat().st_size == item['bytes'] and digest(f)==item['sha256'], f.name


def assets():
    data = api('/releases/'+str(rid))
    assert data['tag_name'] == ref and data['target_commitish']==config['base']
    return {f['name']:f for f in data['assets']}


def upload(item):
    name=item['name']
    assert re.fullmatch('[A-Za-z0-9][A-Za-z0-9._-]+',name)
    assert 0<item['bytes']<2**31
    found = assets()
    if name not in found:
        write_data(item)
        for attempt in range(4):
            result = subprocess.run(['curl','-q','--proto','=https','--silent','--max-time','1200',
                '--output','response','--write-out','%{http_code}',
                '-H','Authorization: Bearer '+os.environ['GH_TOKEN'],
                '-H','Content-Type: application/octet-stream','--data-binary','@'+name,
                'https://uploads.github.com/repos/'+repo+'/releases/'+str(rid)+'/assets?name='+name],
                capture_output=True)
            print(name, result.stdout.decode(), flush=True)
            found=assets()
            if name in found:
                break
            time.sleep(10+attempt*10)
        Path(name).unlink()
    f=found[name]
    assert f['size']==item['bytes'] and f['state']=='uploaded'
    assert f.get('digest')=='sha256:'+item['sha256'], name
    print(name,'verified',f['size'],flush=True)


def public_check():
    data = assets()
    for item in config['files']:
        name=item['name']
        src='https://github.com/'+repo+'/releases/download/'+ref+'/'+name
        assert data[name]['browser_download_url']==src
        for attempt in range(5):
            # No credentials on the public read path.
            proc=subprocess.run(['curl','-q','-fsL','--proto','=https','--max-time','1200','-o','public-file',src],
                                env={'PATH':os.environ['PATH']})
            if proc.returncode==0 and digest('public-file')==item['sha256']:
                break
            time.sleep(5*(attempt+1))
        assert proc.returncode==0
        validate(Path('public-file'),item)
        Path('public-file').unlink()
        print('public download verified',name,item['sha256'],flush=True)


for item in config['files']:
    upload(item)
if config['publish']:
    assert set(assets())=={f['name'] for f in config['files']}
    path='/releases/'+str(rid)
    if api(path)['draft']:
        api(path,{'draft':False,'make_latest':'false'})
    public_check()
