"""Compare original and candidate NumPy using identical nonzero synthetic images."""
import json
import random
import numpy as np
import torch
from pathlib import Path
from probe_agent import Agent, CAMERAS
from sdk.check_client import sensor_samples
from sdk.fixed_sensors import standard_sensors
random.seed(731)
np.random.seed(731)
torch.manual_seed(731)
torch.cuda.manual_seed_all(731)
agent=Agent()
predictions=[]
def capture(module, inputs, output):
    predictions.append(output[0]['pts_bbox']['ego_fut_preds'].detach().cpu().numpy().tolist())
agent.model.register_forward_hook(capture)
for episode in ('comparison-1','comparison-2'):
    agent.reset({'episode_id':episode})
    for frame in (1,2,4):
        sensors=sensor_samples(standard_sensors(),frame)
        for index,(name,_) in enumerate(CAMERAS):
            image=sensors[name]['data']
            h,w=image.shape[:2]
            image[:,:,0]=(np.arange(w,dtype=np.uint16)[None,:]+index*17+frame*3)%256
            image[:,:,1]=(np.arange(h,dtype=np.uint16)[:,None]+index*29)%256
            image[:,:,2]=(40+index*25+frame*7)%256
        agent.run_step({'frame_id':frame,'simulation_time':frame*.05,'sensors':sensors})
    agent.close()
Path('/opt/ivfc/comparison.json').write_text(json.dumps({'numpy':np.__version__,'predictions':predictions}))
print('COMPARISON_FINISHED',np.__version__,len(predictions),flush=True)
