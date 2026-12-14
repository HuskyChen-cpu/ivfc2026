"""Synthetic dependency/inference probe; NOT a competition driving adapter.
Uses original VAD calibration, fixed LANEFOLLOW, stationary ego and synthetic SDK
observations. It deliberately does not implement map/navigation/task adaptation.
"""
import ast
import copy
import json
import time
from pathlib import Path
from types import SimpleNamespace
import cv2
import numpy as np
import torch
from mmcv import Config
from mmcv.models import build_model
from mmcv.utils import load_checkpoint
from mmcv.datasets.pipelines import Compose
from mmcv.parallel.collate import collate
from mmcv.core.bbox import get_box_type
from team_code.pid_controller import PIDController

ROOT = Path('/root/Bench2DriveZoo')
CAMERAS = [('front','CAM_FRONT'), ('front_left','CAM_FRONT_LEFT'),
           ('front_right','CAM_FRONT_RIGHT'), ('rear','CAM_BACK'),
           ('rear_left','CAM_BACK_LEFT'), ('rear_right','CAM_BACK_RIGHT')]

class Agent:
    def __init__(self):
        torch.set_num_threads(4)
        cfg = Config.fromfile(str(ROOT/'adzoo/vad/configs/VAD/VAD_base_e2e_b2d.py'))
        cfg.model.pretrained = None
        self.model = build_model(cfg.model, train_cfg=cfg.get('train_cfg'), test_cfg=cfg.get('test_cfg'))
        load_checkpoint(self.model, str(ROOT/'ckpts/vad_b2d_base.pth'), map_location='cpu', strict=True)
        self.model.cuda().eval()
        self.pipeline = Compose([v for v in cfg.inference_only_pipeline if v['type'] not in
                                 ('LoadMultiViewImageFromFiles','LoadMultiViewImageFromFilesInCeph')])
        # Extract only literal numpy calibration assignments, without importing
        # the original Agent's missing carla/leaderboard evaluation dependencies.
        tree = ast.parse((ROOT/'team_code/vad_b2d_agent.py').read_text())
        holder = SimpleNamespace()
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and len(node.targets)==1:
                target=node.targets[0]
                if (isinstance(target,ast.Attribute) and isinstance(target.value,ast.Name)
                    and target.value.id=='self' and target.attr in ('lidar2img','lidar2cam','lidar2ego')):
                    exec(compile(ast.Module(body=[node],type_ignores=[]),'<calibration>','exec'), {'self':holder,'np':np})
        self.calibration=holder
        self.records=[]
        print('PROBE_MODEL_READY '+json.dumps({'numpy':np.__version__,'torch':torch.__version__,
              'parameters':sum(p.numel() for p in self.model.parameters())}),flush=True)

    def reset(self, request):
        self.episode=request['episode_id']
        self.model.prev_frame_info={'prev_bev':None,'scene_token':None,'prev_pos':0,'prev_angle':0}
        self.model.prev_frame_infos=[]
        self.pid=PIDController()
        print('PROBE_RESET '+self.episode,flush=True)

    @torch.no_grad()
    def run_step(self, request):
        started=time.monotonic()
        images=[]
        for sdk_id, _ in CAMERAS:
            raw=request['sensors'][sdk_id]['data']
            image=cv2.cvtColor(raw[:,:,:3],cv2.COLOR_BGR2RGB)
            ok,jpeg=cv2.imencode('.jpg',image,[int(cv2.IMWRITE_JPEG_QUALITY),20])
            assert ok
            images.append(cv2.imdecode(jpeg,cv2.IMREAD_COLOR))
        can_bus=np.zeros(18)
        can_bus[3]=1.
        can_bus[7]=float(request['sensors']['speed']['data'][0])
        command=np.zeros(6,dtype=np.float32);command[3]=1.
        results=dict(img=images,lidar2img=np.stack([self.calibration.lidar2img[n] for _,n in CAMERAS]),
            lidar2cam=np.stack([self.calibration.lidar2cam[n] for _,n in CAMERAS]),
            folder='compat-probe',scene_token=self.episode,frame_idx=request['frame_id'],
            timestamp=request['simulation_time'],can_bus=can_bus,ego_fut_cmd=command,
            l2g_r_mat=self.calibration.lidar2ego[:3,:3],l2g_t=self.calibration.lidar2ego[:3,3])
        results['box_type_3d'],_=get_box_type('LiDAR')
        shape=np.stack(images,axis=-1).shape
        results.update(img_shape=shape,ori_shape=shape,pad_shape=shape)
        prepared=self.pipeline(results)
        batch=collate([prepared],samples_per_gpu=1)
        for key,value in batch.items():
            if key!='img_metas' and torch.is_tensor(value[0]):value[0]=value[0].cuda()
        output=self.model(batch,return_loss=False,rescale=True)
        predictions=output[0]['pts_bbox']['ego_fut_preds'].cpu().numpy()
        assert predictions.shape==(6,6,2),predictions.shape
        assert np.isfinite(predictions).all()
        trajectory=np.cumsum(predictions,axis=1)[3]
        steer,throttle,brake,_=self.pid.control_pid(trajectory,can_bus[7],np.array([0.,10.]))
        if brake<.05:brake=0.
        if throttle>brake:brake=0.
        control=dict(steer=float(np.clip(steer,-1,1)),throttle=float(np.clip(throttle,0,.75)),
                     brake=float(np.clip(brake,0,1)),reverse=False,hand_brake=False)
        torch.cuda.synchronize()
        record=dict(episode=self.episode,frame=request['frame_id'],seconds=time.monotonic()-started,
                    prediction_shape=list(predictions.shape),finite=True,control=control,
                    peak_allocated_mib=round(torch.cuda.max_memory_allocated()/1024**2,1))
        self.records.append(record)
        Path('/opt/ivfc/probe-results.json').write_text(json.dumps(self.records,indent=2))
        print('PROBE_STEP '+json.dumps(record),flush=True)
        return control

    def close(self):
        self.model.prev_frame_info={'prev_bev':None,'scene_token':None,'prev_pos':0,'prev_angle':0}
        self.model.prev_frame_infos=[]
        print('PROBE_CLOSE '+str(self.episode),flush=True)
