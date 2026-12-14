"""Environment-side recording export. Does not change algorithm observations."""
import json,os
from pathlib import Path

def make_gifs(out):
 from PIL import Image
 out=Path(out);result={}
 for view in ('front','topdown'):
  frames=sorted((out/(view+'_frames')).glob('*.png'));stride=max(1,(len(frames)+599)//600);images=[]
  for path in frames[::stride]:
   with Image.open(path) as im:
    im.thumbnail((800,450) if view=='front' else (640,640))
    images.append(im.convert('P',palette=getattr(Image,'Palette',Image).ADAPTIVE))
  if images:images[0].save(out/(view+'.gif'),save_all=True,append_images=images[1:],duration=200*stride,loop=0)
  result[view]=dict(source_frames=len(frames),gif_frames=len(images),gif=view+'.gif' if images else None)
 (out/'visualizations.json').write_text(json.dumps(result,indent=2))
 return result
