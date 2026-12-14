"""Deterministic navigation/position tests; no model or driving simulation."""
import math
import numpy as np
from navigation import (command_index, RouteGeoProjector, mercator_unscaled,
                        actor_xy_from_gps, compass_to_actor_yaw)

names=['LEFT','RIGHT','STRAIGHT','LANEFOLLOW','CHANGELANELEFT','CHANGELANERIGHT']
assert [command_index(n) for n in names]==list(range(6))
for bad in ('UNKNOWN','VOID','left',''):
    try:command_index(bad)
    except ValueError:pass
    else:raise AssertionError('Unknown command accepted')
print('六类导航指令映射和未知指令拒绝检查通过')

# Independent forward/inverse of the original CARLA/VAD Mercator equations.
lat0,lon0=42.,2.
scale=math.cos(math.radians(lat0))
radius=6378137.
def latlon(x,y):
    lon=lon0+math.degrees(x/(radius*scale))
    base=math.log(math.tan(math.pi/4+math.radians(lat0)/2))
    lat=math.degrees(2*math.atan(math.exp(base-y/(radius*scale)))-math.pi/2)
    return lat,lon
world=[{'x':x,'y':y} for x,y in [(100.,200.),(130.,210.),(155.,240.),(180.,250.)]]
gps=[dict(zip(('lat','lon'),latlon(p['x'],p['y']))) for p in world]
projector=RouteGeoProjector({'world':world,'gps':gps})
point=(141.,223.)
error=float(np.max(np.abs(projector.world_xy(latlon(*point))-point)))
assert error<1e-6,error
assert abs(projector.scale-scale)<1e-9
print('配对路线定位拟合最大残差（米）:',projector.max_residual_m)
print('路线外测试点定位误差（米）:',error)

# Public-v20261026 CARLA maps expose latitude increasing with world Y.
# Cover a curved route and positions outside it.
positive_gps=[dict(zip(('lat','lon'),latlon(p['x'],-p['y']))) for p in world]
positive=RouteGeoProjector({'world':world,'gps':positive_gps})
np.testing.assert_allclose(positive.world_xy(latlon(point[0],-point[1])),point,atol=1e-6)
assert positive.axis_signs[1]==-1.
print('纬度与世界 Y 同向及反向投影、路线外坐标检查通过')

# Official synthetic check fixture has no map georeference; route pairs suffice.
fixture=RouteGeoProjector({'world':[{'x':x,'y':0.} for x in (0.,50.,100.)],
                         'gps':[{'lat':0.,'lon':x} for x in (0.,.00045,.0009)]})
np.testing.assert_allclose(fixture.world_xy([0.,.00045,0.]),[50.,0.],atol=1e-8)
print('SDK 合成自检路线定位检查通过')

spec={'x':-1.4,'y':.15}
expected=np.array([50.,60.])
for compass in (0.,math.pi/2,math.pi,3*math.pi/2):
    yaw=compass-math.pi/2
    c,s=math.cos(yaw),math.sin(yaw)
    sensor=expected+np.array([[c,-s],[s,c]])@np.array([spec['x'],spec['y']])
    np.testing.assert_allclose(actor_xy_from_gps(sensor,compass,spec),expected,atol=1e-12)
assert abs(compass_to_actor_yaw(math.pi/2))<1e-12
print('四个朝向的 GNSS 安装偏移补偿检查通过（平面假设）')

bad=[dict(p) for p in world];bad[1]['y']+=10
try:RouteGeoProjector({'world':bad,'gps':gps})
except ValueError:pass
else:raise AssertionError('Inconsistent route accepted')
try:RouteGeoProjector({'world':world,'gps':[gps[0]]*4})
except ValueError:pass
else:raise AssertionError('Degenerate route accepted')
print('不一致及退化路线拒绝检查通过')
print('导航与定位基础转换校验通过（未运行模型或驾驶场景）')
