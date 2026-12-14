"""SDK v2 adapter for real VAD inference on the published nominal route.

Initial integration stage: actual camera calibration, GNSS installation, route
tracking and real prediction/PID. Destination rerouting, parking-space search
and fault-aware pull-over behavior are not implemented by this module yet.
"""
import json
import math
import os
from pathlib import Path
import sys
import time

HERE=Path(__file__).resolve().parent
VAD_ROOT=Path(os.environ.get('VAD_ROOT','/root/Bench2DriveZoo'))
for directory in (HERE,VAD_ROOT):
    if str(directory) not in sys.path:sys.path.insert(0,str(directory))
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
from geometry import CAMERA_CHANNELS, camera_matrices
from navigation import (RouteGeoProjector,DenseRouteFollower,actor_xy_from_gps,
                        compass_to_actor_yaw,pid_target_xy)
from sdk.fixed_sensors import validate_fixed_task


def brake_control():
    return dict(throttle=0.,brake=1.,steer=0.,reverse=False,hand_brake=False)


class Agent:
    def __init__(self):
        self.model=None
        self.episode=None
        self.total_inferences=0
        torch.set_num_threads(4)

    def _clear_temporal(self):
        if self.model is not None:
            self.model.prev_frame_info=dict(prev_bev=None,scene_token=None,prev_pos=0,prev_angle=0)
            self.model.prev_frame_infos=[]

    def _load_model(self):
        if self.model is not None:return
        config=VAD_ROOT/'adzoo/vad/configs/VAD/VAD_base_e2e_b2d.py'
        cfg=Config.fromfile(str(config))
        cfg.model.pretrained=None
        self.model=build_model(cfg.model,train_cfg=cfg.get('train_cfg'),test_cfg=cfg.get('test_cfg'))
        load_checkpoint(self.model,str(VAD_ROOT/'ckpts/vad_b2d_base.pth'),map_location='cpu',strict=True)
        self.model.cuda().eval()
        self.pipeline=Compose([row for row in cfg.inference_only_pipeline if row['type'] not in
                              ('LoadMultiViewImageFromFiles','LoadMultiViewImageFromFilesInCeph')])
        print('VAD_MODEL_READY',flush=True)

    def reset(self,request):
        specs=validate_fixed_task(request)
        route=request['navigation']['routes']['dense']
        self.calibration=camera_matrices(specs)
        self.specs={s['id']:s for s in specs}
        self.projector=RouteGeoProjector(route)
        self.follower=DenseRouteFollower(route)
        self.nominal_destination=np.array([route['world'][-1]['x'],route['world'][-1]['y']])
        self._load_model()
        self._clear_temporal()
        self.pid=PIDController()
        self.episode=request['episode_id']
        self.last_frame=-1
        self.last_inference_time=None
        self.task=request.get('task')
        print('VAD_RESET '+json.dumps({'episode':self.episode,'route_residual_m':self.projector.max_residual_m}),flush=True)

    def _sensor(self,request,name):
        sample=request['sensors'].get(name)
        if not sample or not sample.get('valid'):
            raise ValueError('invalid sensor '+name)
        age=float(request['simulation_time'])-float(sample['timestamp'])
        if not math.isfinite(age) or not -.001<=age<=.15:
            raise ValueError('stale/future sensor '+name)
        if sample['frame_id']>request['frame_id']:
            raise ValueError('future sensor frame '+name)
        data=np.asarray(sample['data'])
        spec=self.specs[name]
        if spec['type']=='sensor.camera.rgb':
            if data.dtype!=np.uint8 or data.shape!=(spec['height'],spec['width'],4):
                raise ValueError('invalid camera array '+name)
        elif not np.isfinite(data).all():raise ValueError('non-finite sensor '+name)
        return data

    def _stop(self,request,reason):
        self._clear_temporal()
        self.last_inference_time=None
        self.pid=PIDController()
        print('VAD_STOP '+json.dumps({'frame':request['frame_id'],'reason':reason}),flush=True)
        return brake_control()

    @torch.no_grad()
    def run_step(self,request):
        if self.episode is None or request['episode_id']!=self.episode:
            raise ValueError('Reset required for this episode')
        if request['frame_id']<=self.last_frame:raise ValueError('Non-increasing frame')
        self.last_frame=request['frame_id']
        now=float(request['simulation_time'])
        if not math.isfinite(now):raise ValueError('Invalid simulation time')
        if 'task' in request:self.task=request['task']
        # Explicitly expose missing advanced behaviors rather than follow an old
        # destination silently. These stops do NOT satisfy S6/S9 task semantics.
        if self.task:
            if self.task.get('active') is False:return self._stop(request,'inactive task')
            if self.task.get('type')=='find_legal_parking_space':
                return self._stop(request,'parking-space search not implemented')
            destination=self.task.get('destination')
            if destination and np.linalg.norm(np.array([destination['x'],destination['y']])-self.nominal_destination)>2.:
                return self._stop(request,'destination rerouting not implemented')
        try:
            raw_images=[self._sensor(request,name) for name,_ in CAMERA_CHANNELS]
            gps=self._sensor(request,'gps')
            imu=self._sensor(request,'imu')
            speed_data=self._sensor(request,'speed')
            if gps.shape!=(3,) or imu.shape!=(7,) or speed_data.shape!=(1,):
                raise ValueError('invalid vehicle-state shape')
            speed=np.float64(speed_data[0])
            if speed<0:raise ValueError('negative speed')
            compass=float(imu[-1])
            actor_xy=actor_xy_from_gps(self.projector.world_xy(gps),compass,self.specs['gps'])
        except (ValueError,KeyError,TypeError) as exc:
            return self._stop(request,str(exc))
        navigation=self.follower.update(actor_xy,lookahead_m=float(np.clip(4.+speed*.5,4.,12.)))
        if navigation['off_route']:return self._stop(request,'off nominal route')
        if navigation['at_end']:return self._stop(request,'nominal route endpoint')
        if self.last_inference_time is not None and now-self.last_inference_time>.15:
            self._clear_temporal()
        started=time.monotonic()
        images=[]
        for raw in raw_images:
            image=cv2.cvtColor(raw[:,:,:3],cv2.COLOR_BGR2RGB)
            ok,jpeg=cv2.imencode('.jpg',image,[int(cv2.IMWRITE_JPEG_QUALITY),20])
            if not ok:raise RuntimeError('JPEG preprocessing failed')
            images.append(cv2.imdecode(jpeg,cv2.IMREAD_COLOR))
        # Preserve VAD's original state/sign conventions; world Y is reflected
        # from CARLA left-handed coordinates into VAD's right-handed XY plane.
        theta=-compass_to_actor_yaw(compass)
        can_bus=np.zeros(18,dtype=np.float64)
        can_bus[:2]=[actor_xy[0],-actor_xy[1]]
        can_bus[3:7]=[math.cos(theta/2),0.,0.,math.sin(theta/2)]
        can_bus[7]=speed
        can_bus[10:13]=imu[:3];can_bus[11]*=-1
        can_bus[13:16]=-imu[3:6]
        can_bus[16:]=[theta,math.degrees(theta)]
        mode=navigation['command_index']
        onehot=np.zeros(6,dtype=np.float32);onehot[mode]=1.
        ego_to_world=np.eye(4)
        c,s=math.cos(theta),math.sin(theta)
        ego_to_world[:3,:3]=[[c,-s,0.],[s,c,0.],[0.,0.,1.]]
        ego_to_world[:2,3]=can_bus[:2]
        lidar_global=ego_to_world@self.calibration['lidar2ego']
        results=dict(img=images,lidar2img=self.calibration['lidar2img'].copy(),
                     lidar2cam=self.calibration['lidar2cam'].copy(),folder='ivfc',
                     scene_token=self.episode,frame_idx=request['frame_id'],timestamp=now,
                     can_bus=can_bus,ego_fut_cmd=onehot,l2g_r_mat=lidar_global[:3,:3],l2g_t=lidar_global[:3,3])
        results['box_type_3d'],_=get_box_type('LiDAR')
        shape=np.stack(images,axis=-1).shape
        results.update(img_shape=shape,ori_shape=shape,pad_shape=shape)
        batch=collate([self.pipeline(results)],samples_per_gpu=1)
        for key,value in batch.items():
            if key!='img_metas' and torch.is_tensor(value[0]):value[0]=value[0].cuda()
        output=self.model(batch,return_loss=False,rescale=True)
        predictions=output[0]['pts_bbox']['ego_fut_preds'].cpu().numpy()
        if predictions.shape!=(6,6,2) or not np.isfinite(predictions).all():
            raise RuntimeError('Invalid VAD trajectory predictions')
        trajectory=np.cumsum(predictions,axis=1)[mode]
        target=pid_target_xy(actor_xy,navigation['target_world_xy'],compass)
        steer,throttle,brake,_=self.pid.control_pid(trajectory,speed,target)
        if brake<.05:brake=0.
        if throttle>brake:brake=0.
        control=dict(throttle=float(np.clip(throttle,0,.75)),brake=float(np.clip(brake,0,1)),
                     steer=float(np.clip(steer,-1,1)),reverse=False,hand_brake=False)
        if not all(math.isfinite(control[k]) for k in ('throttle','brake','steer')):
            raise RuntimeError('Non-finite PID control')
        self.total_inferences+=1
        self.last_inference_time=now
        print('VAD_STEP '+json.dumps(dict(episode=self.episode,frame=request['frame_id'],mode=mode,
              progress_m=navigation['progress_m'],seconds=time.monotonic()-started,
              prediction_shape=list(predictions.shape),control=control)),flush=True)
        return control

    def close(self):
        self._clear_temporal()
        self.episode=None
        self.task=None
        self.follower=None
        self.pid=None
        self.last_inference_time=None
        print('VAD_CLOSE',flush=True)
