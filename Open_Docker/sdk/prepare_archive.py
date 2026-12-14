"""Organizer utility to copy an existing archive into this environment-only delivery."""
import argparse,hashlib,json,subprocess,time
from pathlib import Path

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);a=p.parse_args()
 root=Path(__file__).resolve().parents[1];mp=root/'images/manifest.json';m=json.loads(mp.read_text())
 assert set(m['images'])=={'environment'}
 entry=m['images']['environment'];dest=root/entry['file']
 if dest.resolve().parent!=(root/'images').resolve():raise ValueError('Invalid destination')
 def verify(path):
  if path.stat().st_size!=entry['bytes']:raise ValueError('Archive size mismatch')
  digest=hashlib.sha256();last=time.monotonic();count=0
  with path.open('rb') as f:
   for chunk in iter(lambda:f.read(16*1024*1024),b''):
    digest.update(chunk);count+=len(chunk)
    if time.monotonic()-last>20:print('Verified bytes:',count,flush=True);last=time.monotonic()
  if digest.hexdigest()!=entry['sha256']:raise ValueError('Archive SHA-256 mismatch')
 if dest.exists():
  print('Checking existing archive...',flush=True);verify(dest)
 else:
  source=a.source.resolve()
  if source.stat().st_size!=entry['bytes']:raise ValueError('Source size mismatch')
  partial=dest.with_suffix('.tar.partial')
  if partial.exists():raise ValueError('Partial archive exists; inspect it before retrying: '+str(partial))
  print('Copying environment archive...',flush=True)
  subprocess.run(['cp','--reflink=auto','--sparse=always',str(source),str(partial)],check=True)
  print('Checking SHA-256...',flush=True);verify(partial);partial.chmod(0o644);partial.replace(dest)
 dest.chmod(0o644);m['archive_verified']=True
 pending=mp.with_suffix('.json.tmp');pending.write_text(json.dumps(m,indent=2)+'\n');pending.chmod(0o644);pending.replace(mp)
 print('Complete:',root,flush=True)
if __name__=='__main__':main()
