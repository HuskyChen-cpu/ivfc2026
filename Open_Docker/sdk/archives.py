"""Load the declared release archives after SHA-256 verification; standard library only."""
import hashlib,json,subprocess,sys
from pathlib import Path

def load(directory):
 directory=Path(directory).resolve();manifest=json.loads((directory/'manifest.json').read_text())
 images=manifest['images']
 if set(images) not in ({'environment'}, {'environment','algorithm'}):raise ValueError('Expected environment, optionally algorithm')
 # Validate all declared archives before changing Docker state.
 paths={}
 for name,row in images.items():
  path=(directory.parent/row['file']).resolve()
  if directory not in path.parents:raise ValueError('Archive path escapes images directory')
  digest=hashlib.sha256()
  with path.open('rb') as f:
   for chunk in iter(lambda:f.read(8*1024*1024),b''):digest.update(chunk)
  if digest.hexdigest()!=row['sha256']:raise ValueError('Archive SHA-256 mismatch: '+str(path))
  paths[name]=path
 for name,row in images.items():
  subprocess.run(['docker','load','-i',str(paths[name])],check=True)
  actual=subprocess.check_output(['docker','image','inspect',row['image_id'],'--format','{{.Id}}'],text=True).strip()
  if actual!=row['image_id']:raise ValueError('Loaded image ID differs')
  subprocess.run(['docker','tag',actual,row['suggested_tag']],check=True)
  print(name+': '+row['suggested_tag'],flush=True)
if __name__=='__main__':load(sys.argv[1] if len(sys.argv)>1 else 'images')
