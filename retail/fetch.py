"""Download the publisher's v1 archive and verify both files before use."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from urllib.request import urlretrieve
import json,os
os.chdir(Path(__file__).resolve().parent)
raw=Path('raw')
raw.mkdir(exist_ok=True)
archive=raw/'v1.zip'
if not archive.exists():
    urlretrieve('https://data.mendeley.com/public-api/zip/27x8mjm8k4/download/1',archive)
with ZipFile(archive) as z:
    for f in json.loads(Path('files.json').read_text()):
        name=f['filename']
        data=z.read(next(k for k in z.namelist() if Path(k).name==name))
        if sha256(data).hexdigest()!=f['content_details']['sha256_hash']:
            raise ValueError(name+' checksum mismatch')
        (raw/name).write_bytes(data)
        print(name,'verified')
