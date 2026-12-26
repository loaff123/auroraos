"""Negative and boundary cases on the assembled A04 images."""
import sys
sys.path.insert(0,'.')
from live import Board,kernel,pack,loads,users
blob=pack((*loads[0],0))
# Alter a real gauge call from time to acquire. The second acquire must be rejected.
needle=bytes.fromhex('9308600073000000')
assert users[2].count(needle)==1
nested=blob.replace(needle,bytes.fromhex('9308100073000000'))
assert nested!=blob and Board(kernel,nested).run(250000)==b'!'
# A probe stuck in a CPU loop must still cause hardware timer events. Stop on overflow.
spin=bytearray(blob)
spin[1536:1540]=(0x6f).to_bytes(4,'little')
b=Board(kernel,spin)
assert b.run(250000)==b'!' and b.memory(0x1808,4)==1 and len(b.events)==257
assert all(e['cause']==0x80000007 for e in b.events)
print('Guest rejected recursive acquire and caught log overflow at event 257')
