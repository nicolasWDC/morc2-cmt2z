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


config["xtc"]=[
  {
    "name": "WT.xtc",
    "bytes": 1856705992,
    "sha256": "93811c5e03858122d5b2e696a11dbbce269f8ad6aadbdfaced2fff091bb3bf2d",
    "parts": [
      {
        "name": "WT.xtc.part01",
        "bytes": 377487360,
        "sha256": "d332f502aba78bf8e86016b7aa944fdc088d64276fe46b07fbc20432bc22df76"
      },
      {
        "name": "WT.xtc.part02",
        "bytes": 377487360,
        "sha256": "798d95f4634acac488b3c275f6b5d88c2c29ac53bb84bdc692fabd3b0f363b33"
      },
      {
        "name": "WT.xtc.part03",
        "bytes": 377487360,
        "sha256": "3d11fd50230e5800121cf2f55bc93b018886bd4fb4de6fc62e55f3623487ae08"
      },
      {
        "name": "WT.xtc.part04",
        "bytes": 377487360,
        "sha256": "a0c59ff0070cef046606bd7283125cdaa9786a7047b0efb2341b0e969f70e7d4"
      },
      {
        "name": "WT.xtc.part05",
        "bytes": 346756552,
        "sha256": "e731382559cad98068d6c7e39ae10a073124fd26719bed274697b513236d3768"
      }
    ]
  },
  {
    "name": "RW.xtc",
    "bytes": 1854994800,
    "sha256": "e118b6de1936cad277094cc3b7b09dc0666852877a2fc2a4cb99447d0dc744e6",
    "parts": [
      {
        "name": "RW.xtc.part01",
        "bytes": 377487360,
        "sha256": "b80e19def18e3c2620e767e64f82890fa9fd6c291f7bf6b5afeccc20ae9d1e6c"
      },
      {
        "name": "RW.xtc.part02",
        "bytes": 377487360,
        "sha256": "9314d425b26ba813ea57e2b363d9210f3d3d933591fa3c24c9d4895349c020be"
      },
      {
        "name": "RW.xtc.part03",
        "bytes": 377487360,
        "sha256": "4efe9809b26a082982afc85a89a8dd7ba68551d852951027aa7deb543344abf0"
      },
      {
        "name": "RW.xtc.part04",
        "bytes": 377487360,
        "sha256": "c3466a3785f4f2c2d730b6604e1189f2730079b8c324bc5d20cfa4fb530821f6"
      },
      {
        "name": "RW.xtc.part05",
        "bytes": 345045360,
        "sha256": "2b789519e3aa6af9fbcc908bcc468c6595d5973c6a91f8f227a6a5cb8f5f958b"
      }
    ]
  }
]
def upload(item):
    name = item['name']
    assert re.fullmatch('[A-Za-z0-9][A-Za-z0-9._-]+', name)
    assert 0 < item['bytes'] < 380000000
    found = assets()
    if name not in found:
        write_data(item)
        for attempt in range(5):
            # Send from a file in bounded memory, with a known Content-Length.
            proc = subprocess.run(['curl', '-q', '--proto', '=https', '--silent',
                    '--max-time', '900', '--connect-timeout', '30',
                    '--output', 'response', '--write-out', '%{http_code}',
                    '--header', '@-', '--header', 'Content-Type: application/octet-stream',
                    '--header', 'Expect:', '--upload-file', name, '--request', 'POST',
                    'https://uploads.github.com/repos/'+repo+'/releases/'+str(rid)+'/assets?name='+name],
                    input=('Authorization: Bearer '+os.environ['GH_TOKEN']+'\n').encode(),
                    capture_output=True)
            print(name, 'curl', proc.returncode, 'HTTP', proc.stdout.decode(), flush=True)
            found = assets()
            if name in found:
                break
            time.sleep(5*(attempt+1))
        if name not in found:
            raise RuntimeError('No uploaded asset for '+name)
        Path(name).unlink()
    f = found[name]
    assert f['size']==item['bytes'] and f['state']=='uploaded',name
    assert f.get('digest')=='sha256:'+item['sha256'],name
    print(name,'verified',f['size'],flush=True)


def anonymous():
    public = 'https://github.com/'+repo+'/releases/download/'+ref+'/'
    minimal = {'PATH':os.environ['PATH']}
    direct = assets()
    for obj in config['files']:
        name=obj['name']
        assert direct[name]['browser_download_url']==public+name
        if name.endswith('.gro') or '.xtc.part' in name:
            continue
        for attempt in range(6):
            r=subprocess.run(['curl','-q','--proto','=https','--proto-redir','=https',
                              '-fsL','--max-time','90','--output', name,public+name],env=minimal)
            if r.returncode==0 and digest(name)==obj['sha256']:
                break
            time.sleep(5*(attempt+1))
        assert r.returncode==0
        validate(Path(name),obj)
        print('public metadata verified',name,flush=True)
    # Use the exact released utility, without login, local parts, or token variables.
    folder=Path('clean')
    folder.mkdir()
    assert not list(folder.iterdir())
    subprocess.run([sys.executable,'-IB','restore_morc2.py','--out','clean'],env=minimal,check=True)
    for obj in config['files']:
        if obj['name'].endswith('.gro'):
            validate(folder/obj['name'],obj)
    for item in config['xtc']:
        f=folder/item['name']
        validate(f,item)
        with f.open('rb') as stream:
            for part in item['parts']:
                left=part['bytes']
                h=hashlib.sha256()
                while left:
                    b=stream.read(min(1024*1024,left))
                    assert b
                    h.update(b)
                    left-=len(b)
                assert h.hexdigest()==part['sha256']
            assert not stream.read(1)
        print('PUBLIC XTC VERIFIED',f.name,item['bytes'],item['sha256'],flush=True)
    subprocess.run([sys.executable,'-IB','restore_morc2.py','--offline','--out','clean'],env=minimal,check=True)
    print('PUBLIC DOWNLOAD AND REASSEMBLY OK',flush=True)


assert rid==504438833 and ref=='molecular-raw-v1'
assert len(config['files'])==16
assert [x['bytes'] for x in config['xtc']]==[1856705992,1854994800]
for item in config['files']:
    upload(item)
assert set(assets())=={f['name'] for f in config['files']}
path='/releases/'+str(rid)
if api(path)['draft']:
    api(path,{'draft':False,'make_latest':'false'})
assert not api(path)['draft']
anonymous()
