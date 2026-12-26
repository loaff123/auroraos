"""Rebuild legal transitions solely from a guest event buffer and the declared workload."""
def validate(run):
 if run['dropped'] or run['uart']!='[/]\n':raise ValueError('bad output or overflow')
 owner=None;waiter=None;ready={0};frame=None;blocked=0;cost=[0,0,0];work=[0,0,0]
 for t,e in enumerate(run['events']):
  if t==1:ready.update([1,2])
  if not ready or t!=e['tick']:raise ValueError('clock')
  k=e['task'];op=e['op']
  if k not in ready:raise ValueError('non-ready dispatch')
  if e['mask']!=sum(1<<r for r in ready):raise ValueError('ready mask')
  if e['owner']!=owner or e['waiter']!=waiter:raise ValueError('ownership')
  priority=lambda i:max(i,waiter) if i==owner and waiter is not None and run['inherit'] else i
  if k!=max(ready,key=priority) or priority(k)!=e['effective']:raise ValueError('priority')
  for j in ready-{k}:cost[j]+=1
  if waiter is not None:blocked+=1
  if op==0:work[k]+=1
  elif op==1:
   if owner==k or waiter is not None:raise ValueError('nested lock')
   if owner is None:owner=k
   else:waiter=k;ready.remove(k)
  elif op==2:
   if owner!=k:raise ValueError('unlock without ownership')
   owner,waiter=waiter,None
   if owner is not None:ready.add(owner)
  elif op==3:
   if k!=2 or k!=owner or frame is not None or e['payload']!=0x5d2f5b:raise ValueError('bad frame')
   frame=t
  elif op==4:
   if owner==k:raise ValueError('exit holding lock')
   ready.remove(k)
  else:raise ValueError('operation')
 if ready or owner is not None or waiter is not None or frame is None or work!=[run['low'],run['medium'],0]:raise ValueError('unfinished')
 return dict(frame=frame,blocked=blocked,missed=frame>run['deadline'],readyWait=cost)
