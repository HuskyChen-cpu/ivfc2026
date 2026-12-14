"""Nominal route tracking regression; no model or actual driving."""
import math
import numpy as np
from navigation import DenseRouteFollower, pid_target_xy

def route(points):
    return {'world':[dict(x=x,y=y,command=command) for x,y,command in points]}

straight=route([(0,0,'LANEFOLLOW'),(10,0,'LANEFOLLOW'),(20,0,'RIGHT')])
f=DenseRouteFollower(straight)
a=f.update([0,0]);np.testing.assert_allclose(a['target_world_xy'],[4,0])
assert a['command_index']==3 and not a['at_end']
b=f.update([5,0]);assert b['progress_m']==5
c=f.update([3,0]);assert c['progress_m']==5
print('前视目标点及路线进度不回退检查通过')

before=f.progress_m
d=f.update([12,30]);assert d['off_route'] and f.progress_m==before
print('明显偏离路线时不推进进度检查通过')
e=f.update([18,0]);assert e['command_index']==1
assert not e['at_end']
assert f.update([20,0])['at_end']
assert f.update([20,0])['at_end']  # Repeated stationary endpoint updates remain valid.
print('转向指令及终点判定检查通过')

loop=route([(0,0,'LANEFOLLOW'),(50,0,'LANEFOLLOW'),(50,50,'LEFT'),
            (0,50,'LEFT'),(0,0,'LEFT'),(-50,0,'LANEFOLLOW')])
l=DenseRouteFollower(loop)
r=l.update([.1,.1])
assert r['progress_m']<1 and r['command_index']==3
print('回环位置不跳到远端路线分支检查通过')

# Colocated repeated points do not create division by zero.
repeat=route([(0,0,'LANEFOLLOW'),(0,0,'LANEFOLLOW'),(10,0,'LANEFOLLOW')])
assert np.isfinite(DenseRouteFollower(repeat).update([0,0])['target_world_xy']).all()
try:DenseRouteFollower(route([(0,0,'LANEFOLLOW'),(0,0,'LANEFOLLOW')]))
except ValueError:pass
else:raise AssertionError('Zero length route accepted')
print('重复路线点及零长度路线检查通过')

# World +x is forward when compass=pi/2; +y is vehicle right.
np.testing.assert_allclose(pid_target_xy([0,0],[10,2],math.pi/2),[2,10],atol=1e-12)
# Facing north (world -y), world +x is right.
np.testing.assert_allclose(pid_target_xy([0,0],[2,-10],0),[2,10],atol=1e-12)
print('PID 局部目标点左右/前后方向检查通过')
print('密集路线跟踪校验通过（未运行模型或驾驶场景）')
