"""Single-hart RV32I teaching board. Implemented instructions are decoded from little-endian memory."""
from pathlib import Path
import sys,json,hashlib
MASK=(1<<32)-1
IO=0x10000000
ROM=0x20000000
def sx(x,n):
 return (x^(1<<(n-1)))-(1<<(n-1))
class Trap(Exception):pass
class Board:
 def __init__(self,image,pack=b''):
  if len(image)>0x8000 or len(pack)>4096:raise ValueError('image too large')
  self.ram=bytearray(65536);self.ram[:len(image)]=image
  self.rom=pack.ljust(4096,b'\0');self.x=[0]*32;self.pc=0;self.mode=3
  self.csr={i:0 for i in [0x300,0x304,0x305,0x340,0x341,0x342,0x343,0x7c0]}
  self.clock=0;self.alarm=None;self.uart=bytearray();self.halted=False;self.events=[]
 def trap(self,cause,addr):
  c=self.csr
  if not c[0x305]:raise RuntimeError(f'unhandled trap {cause} at {self.pc:x}')
  self.events.append(dict(cycle=self.clock,cause=cause,pc=self.pc,mode=self.mode,addr=addr))
  c[0x341]=self.pc;c[0x342]=cause;c[0x343]=addr
  c[0x300]=(self.mode<<11)|((c[0x300]&8)<<4)
  self.pc=c[0x305];self.mode=3
 def memory(self,addr,width,value=None,fetch=False):
  writing=value is not None
  if addr%width:raise Trap(0 if fetch else 6 if writing else 4,addr)
  if self.mode==0:
   if not (0x8000<=addr and addr+width<=0x9000):raise Trap(1 if fetch else 7 if writing else 5,addr)
   addr=0x8000+(self.csr[0x7c0]&7)*4096+addr-0x8000
  if 0<=addr<=65536-width:
   if writing:self.ram[addr:addr+width]=(value&((1<<(8*width))-1)).to_bytes(width,'little')
   else:return int.from_bytes(self.ram[addr:addr+width],'little')
  elif not writing and not fetch and ROM<=addr<=ROM+4096-width:
   return int.from_bytes(self.rom[addr-ROM:addr-ROM+width],'little')
  elif writing and addr==IO and width==1:self.uart.append(value&255)
  elif writing and addr==IO+4 and width==4:self.halted=value==1
  elif writing and addr==IO+8 and width==4:self.alarm=self.clock+value if value else None
  elif not writing and addr==IO+12 and width==4:return self.clock
  else:raise Trap(1 if fetch else 7 if writing else 5,addr)
 def tick(self):
  self.clock+=1;c=self.csr
  if self.alarm is not None and self.clock>=self.alarm and c[0x304]&128 and (not self.mode or c[0x300]&8):
   self.alarm=None;self.trap(0x80000007,0);return
  try:self.execute()
  except Trap as e:self.trap(*e.args)
 def execute(self):
  x=self.x;p=self.pc;i=self.memory(p,4,fetch=True);nxt=p+4
  op=i&127;rd=(i>>7)&31;f=i>>12&7;s1=i>>15&31;s2=i>>20&31;a=x[s1];b=x[s2];u=i>>20;imm=sx(u,12);hi=i>>25
  val=None
  def bad():raise Trap(2,i)
  if op==55:val=i&0xfffff000
  elif op==23:val=p+(i&0xfffff000)
  elif op==111:
   val=nxt;nxt=p+sx(((i>>31)<<20)|(i&0xff000)|((i>>20&1)<<11)|((i>>21&1023)<<1),21)
  elif op==103 and not f:val=nxt;nxt=(a+imm)&~1
  elif op==99:
   if f in (2,3):bad()
   if [a==b,a!=b,False,False,sx(a,32)<sx(b,32),sx(a,32)>=sx(b,32),a<b,a>=b][f]:
    nxt=p+sx((i>>31<<12)|((rd&1)<<11)|((hi&63)<<5)|(rd&30),13)
  elif op==3 and f in (0,1,2,4,5):
   w=1<<(f&3);val=self.memory((a+imm)&MASK,w)
   if f<4:val=sx(val,8*w)
  elif op==35 and f<=2:self.memory((a+sx(hi*32+rd,12))&MASK,1<<f,b)
  elif op in (19,51):
   if op==19:b=imm&MASK
   if (op==51 or f in (1,5)) and hi!=0 and not (hi==32 and (f==5 or (f==0 and op==51))):bad()
   if f==0:val=a-b if op==51 and hi==32 else a+b
   elif f==1:val=a<<(b&31)
   elif f==2:val=int(sx(a,32)<sx(b,32))
   elif f==3:val=int(a<b)
   elif f==4:val=a^b
   elif f==5:val=(sx(a,32) if hi==32 else a)>>(b&31)
   elif f==6:val=a|b
   elif f==7:val=a&b
  elif op==115:
   c=self.csr
   if i==115:raise Trap(8 if not self.mode else 11,0)
   if self.mode!=3:bad()
   if i==0x30200073:
    nxt=c[0x341];self.mode=c[0x300]>>11&3;c[0x300]=128|((c[0x300]>>4)&8)
   elif f in (1,2,3,5,6,7) and u in c:
    val=c[u];z=s1 if f&4 else a
    c[u]=[0,z,val|z,val&~z][f&3]&MASK
   else:bad()
  else:bad()
  if nxt%4:raise Trap(0,nxt)
  if rd and val is not None:x[rd]=val&MASK
  self.pc=nxt&MASK
 def run(self,limit=100000):
  for _ in range(limit):
   self.tick()
   if self.halted:return bytes(self.uart)
  raise TimeoutError('instruction budget')
if __name__=='__main__':
 image=Path(sys.argv[1]).read_bytes();pack=Path(sys.argv[2]).read_bytes() if len(sys.argv)>2 else b''
 b=Board(image,pack);raw=b.run()
 sys.stdout.buffer.write(raw)
 Path('experiments/boot.json').write_text(json.dumps(dict(sha256=hashlib.sha256(image).hexdigest(),pack=hashlib.sha256(pack).hexdigest(),cycles=b.clock,traps=b.events),indent=2))
