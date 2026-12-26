"""Rebuild the read-only pack, run the machine and export guest evidence."""
from pathlib import Path as P
import json,struct,hashlib,subprocess,sys
from src.board import Board
images='logger compute gauge intruder idle'.split()
kernel=P('dist/live.bin').read_bytes()
users=[P('dist/'+n+'.bin').read_bytes() for n in images]
assert max(map(len,users))<=512 and len(kernel)<0x1800
digest=lambda b:hashlib.sha256(b).hexdigest()
loads=[(4,9,1)]+[(l,m,1) for l in range(3,8) for m in range(2,13,2)]+[(4,9,0),(3,2,0),(7,12,0)]
def pack(cfg):
 return b''.join(b.ljust(512,b'\0') for b in users).ljust(3584,b'\0')+struct.pack('<4I',*cfg)
def run(cfg):
 blob=pack(cfg)
 b=Board(kernel,blob)
 raw=b.run(250000)
 end=b.memory(0x1810,4)
 assert raw.startswith(b'A') and end>=0x4000,(raw,b.clock,b.events[-1:])
 rows=list(map(list,struct.iter_unpack('<16I',b.ram[0x4000:end])))
 assert not any(b.ram[0x8000:]) and b.memory(0x3000,4)==0
 return dict(config=cfg,kernel=digest(kernel),pack=digest(blob),rows=rows,uart=raw.decode(),cycles=b.clock,
             traps=b.events,dropped=b.memory(0x1808,4),allocated=b.memory(0x180c,4))

def source_map():
 result=[]
 for name in images:
  lines=P('user/'+name+'.S').read_text().splitlines()
  marked=P('dist/'+name+'-loc.S')
  marked.write_text(''.join((f'loc_{i}:\n' if row.strip() and not row.strip().startswith('#') and not row.endswith(':') else '')+row+'\n' for i,row in enumerate(lines,1)))
  subprocess.run([sys.executable,'src/assemble.py',str(marked),str(marked.with_suffix('.bin'))],check=True)
  assert marked.with_suffix('.bin').read_bytes()==P('dist/'+name+'.bin').read_bytes()
  symbols=subprocess.check_output(['readelf','-sW',str(marked.with_suffix('.o'))],text=True)
  spans=[]
  for line in symbols.splitlines():
   cols=line.split()
   if len(cols)==8 and cols[7].startswith('loc_'):
    spans.append([32768+int(cols[1],16),int(cols[7][4:])])
  result.append(dict(name=name,labels=sorted(spans),lines=lines))
 return result

def study():
 import copy
 from src.check_live import check
 first=run((*loads[0],0))
 check(first)
 cold=[]
 for _ in range(10):
  boot=json.loads(subprocess.check_output([sys.executable,'live.py','boot'],timeout=5))
  assert boot==json.loads(json.dumps(first))
  cold.append(boot)
 save('live-cold',cold)
 bad={}
 for label,op,field,value in [('blocked',0,1,2),('owner',0,3,2),('priority',0,8,3),('ready',0,2,7),
                             ('double',6,5,1),('late',3,7,44),('dropped',3,15,1),('page',3,14,0)]:
  corrupt=copy.deepcopy(first)
  k=next(k for k,row in enumerate(corrupt['rows']) if row[5]==op and (op!=0 or row[4]))
  corrupt['rows'][k][field]=value
  if label=="blocked":corrupt["rows"][k][14]=value
  try:check(corrupt)
  except AssertionError as ex:
   bad[label]=dict(index=k,alsoBank=(label=='blocked'),column=field,changedTo=value,reason=str(ex))
  else:raise AssertionError(label)
 save('live-invalid',bad)
 pairs=[]
 for index,load in enumerate(loads):
  pair=[]
  for pi in (0,1):
   cfg=(*load,pi)
   r=run(cfg)
   assert r==run(cfg)
   r['stats']=check(r)
   pair.append(r)
  if not load[2]:assert pair[0]['rows']==pair[1]['rows']
  pairs.append(pair)
 assert pairs[0][0]['stats']['late']>pairs[0][1]['stats']['late']
 summary=dict(boots=len(cold),pairs=len(pairs),control=3,rejections=bad,kernel=first['kernel'],pack=first['pack'],
              missed=[sum(pair[p]['stats']['late'] for pair in pairs) for p in [0,1]],
              improved=sum(a['stats']['late']>b['stats']['late'] for a,b in pairs),
              default=[r['stats'] for r in pairs[0]])
 save('live',dict(sources=source_map(),pairs=pairs,summary=summary))
 save('live-summary',summary)
 P('dist/live.pack').write_bytes(pack(first['config']))
 print('A04',summary['pairs'],summary['missed'],summary['improved'],[s['readyWait'] for s in summary['default']])
def save(name,data):
 P('experiments/'+name+'.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
if __name__=='__main__':
 if sys.argv[1:]==['boot']:print(json.dumps(run((*loads[0],0))))
 else:study()
