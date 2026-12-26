"""A02 fixed linker. Two flat PIC text images, each resolved for the same user window."""
from pathlib import Path as P
apps=[P('dist/'+n+'.bin').read_bytes() for n in ('spinner','fault')]
if any(len(x)>512 for x in apps):raise ValueError('slot overflow')
P('dist/init.pack').write_bytes(b''.join(x.ljust(512,b'\0') for x in apps))
