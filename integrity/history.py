"""Verify a separately downloaded OSF history and the two download routes."""
from pathlib import Path
import hashlib
import json
import sys
sys.path.insert(0, str(Path.cwd()/'analysis'))
from inputs import HASH

folder=Path(sys.argv[1])
def listing(stem):
    doc=json.loads((folder/(stem+'.json')).read_bytes())
    assert not doc.get('links',{}).get('next')
    return doc['data']


def when(obj):
    return obj['attributes']['date_created'].rstrip('Z')


project=listing('project')
assert project['id']=='grhsu' and project['attributes']['public'] and not project['attributes']['registration']
item,=listing('storage')
version,=listing('versions')
attrs=item['attributes']
assert attrs['kind']=='file' and attrs['guid']=='56rfj' and attrs['current_version']==1
assert item['id']=='66045581eb56f001738a3c36' and version['id']=='1'
assert attrs['extra']['hashes']['sha256']==HASH
assert attrs['name']==version['attributes']['name']=='spectral blurring speech data.csv'
assert when(item)==when(version)==attrs['date_modified'].rstrip('Z')=='2024-03-27T17:21:05.349548'
events=sorted((e['attributes'] for e in listing('logs')),key=lambda x:x['date'])
assert [e['action'] for e in events]==['project_created','osf_storage_file_added','made_public','external_ids_added']
assert item['id'] in events[1]['params']['urls']['view']
assert when(project)==events[0]['date']<when(item)<=events[1]['date']<events[2]['date']<events[3]['date']
assert events[2]['date']=='2024-03-27T17:22:29.686071'<'2024-05-20'
data=(folder/'scores.csv').read_bytes()
assert data==(folder/'v1.csv').read_bytes() and hashlib.sha256(data).hexdigest()==HASH
assert len(data)==attrs['size']==version['attributes']['size']==6210
print('OSF history verified. Four events, one file, one version, both download routes identical.')
