from pathlib import Path as P
from src.check_live import check
import json,zipfile,shutil
d=json.loads(P('experiments/live.json').read_text())
for pair in d['pairs']:
 for run in pair:
  assert check(run)==run['stats']
# Keep the complete hardware and guest records for four illustrative pairs.
d['pairs']={i:d['pairs'][i] for i in [0,1,30,31]}
root=P('dist/auroraos')
root.mkdir(exist_ok=True)
page=P('web/template.html').read_text().replace('/*EVIDENCE*/',json.dumps(d,separators=(',',':')).replace('</','<\\/'))
(root/'index.html').write_text(page)
(root/'.nojekyll').write_bytes(b'')
shutil.copyfile('NOTICE.txt',root/'NOTICE.txt')
with zipfile.ZipFile('dist/auroraos-pages.zip','w') as z:
 for f in ['.nojekyll','NOTICE.txt','index.html']:
  z.writestr(zipfile.ZipInfo(f,(2026,12,27,0,0,0)),(root/f).read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
print('Static A04 replay',len(page.encode()))
