"""Minimal Python frontend to system LLVM MC. Accept a single position-fixed .text image."""
from ctypes import CDLL,c_void_p as V,c_char_p as S,c_int as I,c_size_t as Z,POINTER,byref
from pathlib import Path as P
from struct import unpack_from
import sys
llvm=CDLL('libLLVM.so.19.1')
def api(name,result,*types):
 fn=getattr(llvm,'LLVM'+name);fn.restype=result;fn.argtypes=types;return fn
for phase in ['TargetInfo','Target','TargetMC','AsmParser','AsmPrinter']:
 api('InitializeRISCV'+phase,None)()
def assemble(source,out):
 triple=b'riscv32-unknown-elf'
 error=S();target=V()
 if api('GetTargetFromTriple',I,S,POINTER(V),POINTER(S))(triple,byref(target),byref(error)):raise RuntimeError(error.value)
 machine=api('CreateTargetMachine',V,V,S,S,S,I,I,I)(target,triple,b'generic-rv32',b'+zicsr,-c,-relax',0,1,0)
 mod=api('ModuleCreateWithName',V,S)(b'aurora')
 api('SetTarget',None,V,S)(mod,triple)
 data=b'.text\n.option norelax\n.option norvc\n'+source.read_bytes()+b'\n'
 api('SetModuleInlineAsm2',None,V,S,Z)(mod,data,len(data))
 obj=out.with_suffix('.o')
 if api('TargetMachineEmitToFile',I,V,V,S,I,POINTER(S))(machine,mod,str(obj).encode(),1,byref(error)):raise RuntimeError(error.value)
 buf=obj.read_bytes()
 if buf[:6]!=b'\x7fELF\x01\x01' or unpack_from('<H',buf,18)[0]!=243:raise ValueError('expected ELF32 RISC-V')
 sh=unpack_from('<I',buf,32)[0];stride,n,idx=unpack_from('<HHH',buf,46)
 sections=[unpack_from('<10I',buf,sh+i*stride) for i in range(n)]
 names=sections[idx][4]
 body=None
 for name,kind,flags,addr,off,size,*_ in sections:
  key=buf[names+name:].split(b'\0')[0]
  if kind in (4,9) and size:raise ValueError('unresolved relocations')
  if flags&2 and size:
   if key!=b'.text' or body is not None:raise ValueError('extra loadable section')
   body=buf[off:off+size]
 if not body or len(body)>65536:raise ValueError('kernel size')
 out.write_bytes(body)
if __name__=='__main__':assemble(P(sys.argv[1]),P(sys.argv[2]))
