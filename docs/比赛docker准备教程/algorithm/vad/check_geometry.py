"""Regression against original VAD and official independently supplied matrices.
Run from project root: python algorithm/vad/check_geometry.py
"""
import ast
import json
import math
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from geometry import (CAMERA_CHANNELS, MODEL_LIDAR_TO_EGO, EGO_TO_ACTOR,
                      SENSOR_CARLA_TO_OPTICAL, actor_from_sensor, camera_matrices)

ROOT=Path(__file__).resolve().parents[2]
source=Path(__file__).with_name('reference')/'vad_b2d_agent.py'
tree=ast.parse(source.read_text())
# Execute only the original numerical calibration assignments, never import
# carla/leaderboard or run original setup/model initialization.
holder=SimpleNamespace()
setup=next(n for cls in tree.body if isinstance(cls,ast.ClassDef) and cls.name=='VadAgent'
           for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='setup')
for node in setup.body:
    if (isinstance(node,ast.Assign) and len(node.targets)==1
        and isinstance(node.targets[0],ast.Attribute)
        and isinstance(node.targets[0].value,ast.Name)
        and node.targets[0].value.id=='self'
        and node.targets[0].attr in ('lidar2cam','lidar2img','lidar2ego')):
        exec(compile(ast.Module(body=[node],type_ignores=[]),'<reference>','exec'),
             {'self':holder,'np':np})
# Recover the original sensors() list literal without invoking its BEV branch.
sensors_method=next(n for cls in tree.body if isinstance(cls,ast.ClassDef) and cls.name=='VadAgent'
                    for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='sensors')
original=ast.literal_eval(sensors_method.body[0].value)
channels={vad:sdk for sdk,vad in CAMERA_CHANNELS}
legacy=[]
for spec in original:
    if spec['id'] not in channels:continue
    spec=dict(spec);spec['id']=channels[spec['id']]
    focal=spec['width']/(2*math.tan(math.radians(spec['fov'])/2))
    spec['intrinsic']=[[focal,0.,spec['width']/2],[0.,focal,spec['height']/2],[0.,0.,1.]]
    legacy.append(spec)
matrices=camera_matrices(legacy)
cam_error=img_error=0.
for i,(_,name) in enumerate(CAMERA_CHANNELS):
    cam_error=max(cam_error,float(np.max(np.abs(matrices['lidar2cam'][i]-holder.lidar2cam[name]))))
    img_error=max(img_error,float(np.max(np.abs(matrices['lidar2img'][i]-holder.lidar2img[name]))))
np.testing.assert_allclose(matrices['lidar2ego'],holder.lidar2ego,rtol=0,atol=1e-12)
assert cam_error<1e-7,cam_error
assert img_error<2e-5,img_error  # original hardcoded coefficients are rounded
print('原 VAD 六路 lidar2cam 最大误差:',cam_error)
print('原 VAD 六路 lidar2img 最大误差:',img_error)

# Use actual official SDK specs, with JSON matrices as an independent rotation oracle.
import sys
sys.path.insert(0,str(ROOT))
from sdk.fixed_sensors import standard_sensors
specs=standard_sensors()
by_id={s['id']:s for s in specs}
rig=json.loads((ROOT/'sdk/ivfc_mkz_scene0061_rig.json').read_text())
actual=camera_matrices(specs)
assert actual['lidar2cam'].shape==(6,4,4)
assert actual['lidar2img'].shape==(6,4,4)
model_from_actor=np.linalg.inv(EGO_TO_ACTOR @ MODEL_LIDAR_TO_EGO)
pose_error=0.
for i,(sdk_id,channel) in enumerate(CAMERA_CHANNELS):
    supplied=np.array(rig['sensors'][channel]['T_actor_from_sensor_carla'])
    calculated=actor_from_sensor(by_id[sdk_id])
    pose_error=max(pose_error,float(np.max(np.abs(supplied-calculated))))
    np.testing.assert_allclose(calculated,supplied,rtol=0,atol=1e-12)
    k=np.array(by_id[sdk_id]['intrinsic'])
    # Camera-local optical test points: centre, right, down, and behind camera.
    for optical in ([0.,0.,10.,1.],[1.,0.,10.,1.],[0.,1.,10.,1.],[0.,0.,-10.,1.]):
        optical=np.array(optical)
        point=model_from_actor @ supplied @ np.linalg.inv(SENSOR_CARLA_TO_OPTICAL) @ optical
        projected=actual['lidar2img'][i] @ point
        expected=k @ optical[:3]
        np.testing.assert_allclose(projected[:3],expected,rtol=0,atol=1e-9)
        assert (projected[2]>0)==(optical[2]>0)
    print('官方相机校验通过:',sdk_id)
assert np.isfinite(actual['lidar2img']).all()
# Input order must not change model camera order.
reverse=camera_matrices(list(reversed(specs)))
np.testing.assert_array_equal(actual['lidar2img'],reverse['lidar2img'])
print('官方位姿矩阵最大误差:',pose_error)
print('相机顺序:',actual['camera_ids'])
print('几何转换校验通过（未运行模型或驾驶场景）')
