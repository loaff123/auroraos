"""A04 specification checker. No imports from the board, assembler or host driver."""
def check(run):
 if not __debug__:raise RuntimeError('run with assertions')
 low,med,shared,pi=run['config']
 alive=set(range(4))
 sleeping={}
 held=waiting=None
 t=block=clock=0
 calls=[[],[],[],[],[]]
 frames=[]
 readywait=[0]*3
 work=[0]*5
 serial=''
 mask=lambda ids:sum(1<<i for i in ids)
 lock=lambda x:0 if x is None else x+1
 assert run['allocated']==run['dropped']==0 and len(run['rows'])<=256
 for k,(row,e) in enumerate(zip(run['rows'],run['traps'],strict=True)):
  tick,i,ready,owner,wait,op,x,y,priority,pc,sleep,live,banks,cause,bank,lost=row
  assert e['cycle']>clock and e['mode']==0 and e['cause']==cause and e['pc']==pc,k
  assert 32768<=pc<33280 and pc%4==0 and not lost and bank==i,k
  clock=e['cycle']
  assert cause=={0:0x80000007,8:7}.get(op,8),k
  assert tick==t and sleep==mask(sleeping) and live==mask(alive) and banks==live+16,k
  assert owner==lock(held) and wait==lock(waiting),'ownership'
  eligible=alive-set(sleeping)-{waiting}
  assert i!=waiting,'blocked dispatch'
  assert ready==mask(eligible),'ready mask'
  def rank(j):
   return 0 if j==4 else 1+(max(j,waiting) if pi and j==held and waiting!=None else j)
  assert i==max(eligible or [4],key=rank) and priority==rank(i),'rank'
  if op:
   calls[i].append(op)
  if op==0:
   assert i in (0,1,4)
   work[i]+=1
   for j in (eligible-{i}):readywait[j]+=1
   block+=int(waiting!=None)
   t+=1
   sleeping={j:end for j,end in sleeping.items() if end>t}
  elif op==1:
   assert i!=held and waiting is None,'double acquire'
   if held is None:held=i
   else:waiting=i
  elif op==2:
   assert held==i,'unlock'
   held,waiting=waiting,None
  elif op==3:
   assert held==i==2 and y==len(frames)*4+3 and t>=y-3,'deadline'
   glyph=x.to_bytes(4,'little').decode('ascii')
   assert glyph=='.'*(len(frames)%4)+'|'+'.'*(3-len(frames)%4)
   frames.append(dict(tick=t,deadline=y,glyph=glyph,event=k))
   serial+=glyph+'\n'
  elif op in (4,8):
   assert i!=held and i in alive
   if op==8:assert i==3 and e['addr']==0x3000
   alive.remove(i)
  elif op==5:
   assert i!=held and x==[6,8,len(frames)*4][i]
   if x>t:sleeping[i]=x
  elif op==6:assert i==2
  elif op==7:
   assert i==2 and x==65
   serial+=chr(x)
  else:raise AssertionError(k)
 assert clock<run['cycles']<=250000 and serial==run['uart']
 assert not alive and held is waiting is None
 assert calls==[[5]+([1,2] if shared else [])+[4],[5,4],[7]+[5,1,6,3,2]*8+[4],[8],[]]
 assert work[:2]==[low,med] and len(frames)==8
 return dict(frames=frames,blocked=block,readyWait=readywait,late=sum(f['tick']>f['deadline'] for f in frames))
