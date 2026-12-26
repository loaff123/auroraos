from pathlib import Path as P
from copy import deepcopy
import struct,sys,json,hashlib
from src.board import Board
from src.validate import validate
if not __debug__:raise RuntimeError('assertions required')
image=P('dist/experiment.bin').read_bytes();app=P('dist/work.bin').read_bytes()
assert len(app)<=512
def execute(low,medium,contended,inherit):
 deadline=low+6
 init=app.ljust(768,b'\0')+bytes([inherit,low,medium,contended,deadline])
 b=Board(image,init);uart=b.run().decode()
 count=b.memory(0x3014,4);assert 0<count<=128
 events=[]
 for i in range(count):
  t,k,mask,owner,wait,op,arg,eff=struct.unpack_from('<8I',b.ram,0x5000+i*32)
  events.append(dict(tick=t,task=k,mask=mask,owner=owner-1 if owner else None,waiter=wait-1 if wait else None,op=op,payload=arg,effective=eff))
 assert deadline==b.memory(0x301c,4)
 run=dict(low=low,medium=medium,contended=contended,deadline=deadline,inherit=inherit,events=events,dropped=b.memory(0x3018,4),cycles=b.clock,uart=uart)
 run['metrics']=validate(run)
 return run
loads=[(4,10,True)]+[(l,m,True) for l in (1,2,3,5,7) for m in (1,3,6,9,13,17)]+[(l,6,False) for l in (1,4,8)]
runs=[]
for l,m,c in loads:
 pair=[execute(l,m,c,pi) for pi in (False,True)]
 assert pair[0]==execute(l,m,c,False) and pair[1]==execute(l,m,c,True)
 if not c:assert pair[0]['events']==pair[1]['events']
 runs.append(pair)
assert runs[0][0]['metrics']['missed'] and not runs[0][1]['metrics']['missed']
controls=[]
for what,field,value in [('scheduled blocked high','task',2),('false owner','owner',1),('wrong priority','effective',2)]:
 altered=deepcopy(runs[0][0]);altered['events'][2][field]=value
 try:validate(altered)
 except ValueError as e:controls.append(dict(test=what,reason=str(e),event=altered['events'][2]))
 else:raise AssertionError(what)
def sha(b):return hashlib.sha256(b).hexdigest()
summary=dict(version='A03',board=sha(P('src/board.py').read_bytes()),kernel=sha(image),app=sha(app),pairs=len(runs),controls=controls,misses=[sum(pair[p]['metrics']['missed'] for pair in runs) for p in [0,1]],example=[r['metrics'] for r in runs[0]])
P('experiments/summary.json').write_text(json.dumps(summary,indent=2)+'\n')
P('experiments/paired.json').write_text(json.dumps(runs,separators=(',',':')))
print(summary['pairs'],summary['misses'],summary['example'])
