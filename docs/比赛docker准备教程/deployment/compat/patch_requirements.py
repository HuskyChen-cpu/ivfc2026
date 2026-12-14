"""Experimental source dependency adjustment, followed by setup.py egg_info."""
from pathlib import Path
root=Path('/root/Bench2DriveZoo')
p=root/'requirements.txt'
s=p.read_text()
old='numpy==1.20.0 # In order to adapt numba'
new='numpy==1.23.5 # IVFC SDK compatibility experiment'
if old in s:
    Path('/opt/ivfc/requirements.original.txt').write_text(s)
    p.write_text(s.replace(old,new))
else:
    assert new in s,'Unexpected requirements content'
