import sys,json,hashlib
from pathlib import Path as P
sys.path.insert(0,'src')
from board import Board,Trap
from subprocess import run
if not __debug__:raise SystemExit('Assertions required')
def sha(b):return hashlib.sha256(b).hexdigest()
image=P('dist/start.bin').read_bytes();pack=P('dist/init.pack').read_bytes()
def check(b,serial):
 assert serial==b'AuroraOS rv32 / build A02\nTF=U\n'
 assert [e['cause'] for e in b.events]==[0x80000007,7,8,8,8]
 assert all(e['mode']==0 for e in b.events)
 assert b.events[1]['addr']==0x3000
 assert b.memory(0x8a00,4)==61 and b.memory(0x9a00,4)==119
 assert b.memory(0x3000,4)==1
 assert b.x[0]==0 and b.clock<3000
assert Board(P('dist/first.bin').read_bytes()).run()==b'AuroraOS rv32 / build A01\n'
records=[]
for i in range(10):
 p=run([sys.executable,'src/board.py','dist/start.bin','dist/init.pack'],capture_output=True,timeout=4,check=True)
 doc=json.loads(P('experiments/boot.json').read_text())
 b=Board(image,pack);check(b,b.run())
 assert b.events==doc['traps'] and p.stdout==bytes(b.uart)
 assert doc['sha256']==sha(image) and doc['pack']==sha(pack)
 records.append(dict(boot=i,uart=p.stdout.decode(),**doc))
assert len({str(x['traps']) for x in records})==1
class BadMapping(Board):
 def memory(self,addr,width,value=None,fetch=False):
  if self.mode==0 and addr==0x8a00 and self.csr[0x7c0]==1:
   saved=self.csr[0x7c0];self.csr[0x7c0]=0
   try:return super().memory(addr,width,value,fetch)
   finally:self.csr[0x7c0]=saved
  return super().memory(addr,width,value,fetch)
bad=BadMapping(image,pack)
try:check(bad,bad.run(4000))
except (AssertionError,TimeoutError) as failure:negative=dict(caught=type(failure).__name__,uart=bytes(bad.uart).decode(),clock=bad.clock)
else:raise AssertionError('shared page survived')
test=Board(b'\x73\x00\x20\x30')
test.mode=0;test.pc=0x8000;test.ram[0x8000:0x8004]=test.ram[:4];test.csr[0x305]=0x200;test.tick()
assert test.events[0]['cause']==2
P('experiments/cold.json').write_text(json.dumps(dict(records=records,negative=negative,privileged_instruction_blocked=True),indent=2)+'\n')
print('10 cold boots, 5 traps each, isolation control',negative)
