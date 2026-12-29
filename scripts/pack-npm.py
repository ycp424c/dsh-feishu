"""Derive the public npm package from the validated GitHub Release archive."""
import io
import json
from pathlib import Path
import tarfile

meta = json.loads(Path('package.json').read_text())
version = meta['version']
source = Path('dist') / f'dsh-feishu-{version}.tgz'
output = Path('dist/npm')
output.mkdir(exist_ok=True)
target = output / f'ycp424c-dsh-feishu-{version}.tgz'

with tarfile.open(source, 'r:gz') as archive, tarfile.open(target, 'w:gz') as public:
    for member in archive:
        content = archive.extractfile(member) if member.isfile() else None
        if member.name == 'package/package.json':
            manifest = json.load(content)
            if manifest != meta or manifest['name'] != 'dsh-feishu' or not manifest.pop('private'):
                raise ValueError('Unexpected source package')
            manifest['name'] = '@ycp424c/dsh-feishu'
            data = (json.dumps(manifest, indent=2) + '\n').encode()
            member.size = len(data)
            content = io.BytesIO(data)
        public.addfile(member, content)
