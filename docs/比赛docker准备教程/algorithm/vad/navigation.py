"""Navigation primitives for SDK -> VAD. No CARLA/leaderboard imports.

GPS/world route pairs identify CARLA's scaled-Mercator mapping without guessing
map origin. The world route is vehicle Actor position, while GPS observations
are at the installed GNSS sensor; compensate its horizontal offset separately.
"""
import math
import numpy as np

EARTH_RADIUS = 6378137.0
# Original VAD uses RoadOption values 1..6, then subtracts 1 for its six modes.
# Match names explicitly; never interpret unknown commands as LANEFOLLOW.
COMMAND_VALUES = {'LEFT':1, 'RIGHT':2, 'STRAIGHT':3, 'LANEFOLLOW':4,
                  'CHANGELANELEFT':5, 'CHANGELANERIGHT':6}


def command_index(command):
    """SDK route command string -> VAD zero-based trajectory mode."""
    if command not in COMMAND_VALUES:
        raise ValueError('Unsupported navigation command: '+repr(command))
    return COMMAND_VALUES[command]-1


def mercator_unscaled(lat_lon):
    values=np.asarray(lat_lon,dtype=np.float64)
    if values.shape[-1] != 2 or not np.isfinite(values).all():
        raise ValueError('Require finite [latitude, longitude] coordinates')
    latitude,longitude=values[...,0],values[...,1]
    if np.any(np.abs(latitude)>=89.) or np.any(np.abs(longitude)>180.):
        raise ValueError('GPS outside supported Mercator range')
    x=EARTH_RADIUS*np.deg2rad(longitude)
    y=-EARTH_RADIUS*np.log(np.tan(np.pi/4+np.deg2rad(latitude)/2))
    return np.stack([x,y],axis=-1)


class RouteGeoProjector:
    """Fit world_xy = scale * axis_signs * (Mercator(gps) - anchor) + offset.

    Both route arrays must describe the same points in the same order, as
    required by SDK navigation.validate_route_variants. Reject degenerate or
    inconsistent pairs rather than guessing a GPS origin. Runtime GNSS faults
    must be handled by the caller using validity/time/history and localization.
    """
    def __init__(self, route, max_residual_m=.25):
        world=route['world'];gps=route['gps']
        if len(world)!=len(gps) or len(world)<2:
            raise ValueError('Require matching GPS/world route points')
        xy=np.array([[p['x'],p['y']] for p in world],dtype=np.float64)
        ll=np.array([[p['lat'],p['lon']] for p in gps],dtype=np.float64)
        if not np.isfinite(xy).all():raise ValueError('Non-finite world route')
        projected=mercator_unscaled(ll)
        self.gps_anchor=projected[0].copy()
        local=projected-self.gps_anchor
        local_c=local-local.mean(axis=0)
        xy_c=xy-xy.mean(axis=0)
        denominator=float(np.sum(local_c*local_c))
        if denominator<1e-4:raise ValueError('GPS route has insufficient extent')
        # CARLA builds/maps may expose either latitude/Y orientation. Fit both
        # reflections from public route pairs instead of assuming legacy VAD Y.
        # Prefer north-positive world Y when a perfectly horizontal route cannot
        # distinguish them (the public-v20261026 map API uses that convention).
        candidates=[]
        for y_sign in (-1., 1.):
            signs=np.array([1.,y_sign])
            oriented=local*signs
            oriented_c=local_c*signs
            scale=float(np.sum(oriented_c*xy_c)/denominator)
            if not 0.<scale<=1.01:continue
            anchor=xy.mean(axis=0)-scale*oriented.mean(axis=0)
            residual=float(np.max(np.linalg.norm(scale*oriented+anchor-xy,axis=1)))
            candidates.append((residual,scale,anchor,signs))
        if not candidates:raise ValueError('Invalid CARLA Mercator scale')
        self.max_residual_m,self.scale,self.world_anchor,self.axis_signs=min(
            candidates,key=lambda row:row[0])
        if self.max_residual_m>max_residual_m:
            raise ValueError('GPS/world route mismatch: %.6f m'%self.max_residual_m)

    def world_xy(self, gps):
        gps=np.asarray(gps,dtype=np.float64)
        if gps.shape not in ((2,),(3,)):
            raise ValueError('GPS sample must contain latitude/longitude[/altitude]')
        return self.scale*((mercator_unscaled(gps[:2])-self.gps_anchor)*self.axis_signs)+self.world_anchor


def compass_to_actor_yaw(compass):
    """IMU compass radians (north=0) -> CARLA yaw radians (+x=0)."""
    value=float(compass)
    if not math.isfinite(value):raise ValueError('Non-finite compass')
    return (value-math.pi/2+math.pi)%(2*math.pi)-math.pi


def actor_xy_from_gps(gps_world_xy, compass, gps_spec):
    """Remove installed GNSS XY offset under a planar vehicle assumption.

    Only compass heading is available here; this helper does not estimate
    vehicle pitch/roll or GNSS fault correction. It returns CARLA world XY.
    """
    yaw=compass_to_actor_yaw(compass)
    c,s=math.cos(yaw),math.sin(yaw)
    rotation=np.array([[c,-s],[s,c]])
    point=np.asarray(gps_world_xy,dtype=np.float64)
    offset=np.array([gps_spec['x'],gps_spec['y']],dtype=np.float64)
    if point.shape!=(2,) or not np.isfinite(point).all() or not np.isfinite(offset).all():
        raise ValueError('Invalid GPS position/installation')
    return point-rotation@offset


def pid_target_xy(actor_xy, target_world_xy, compass):
    """World point -> original PID's x-right/y-forward vehicle-local target."""
    delta=np.asarray(target_world_xy,dtype=np.float64)-np.asarray(actor_xy,dtype=np.float64)
    if delta.shape!=(2,) or not np.isfinite(delta).all():
        raise ValueError('Invalid target or vehicle position')
    yaw=compass_to_actor_yaw(compass)
    c,s=math.cos(yaw),math.sin(yaw)
    return np.array([-s*delta[0]+c*delta[1],c*delta[0]+s*delta[1]])


class DenseRouteFollower:
    """Track the published nominal polyline, without map-based rerouting.

    Arc progress never decreases. Search is limited to a forward window so
    distant loop/crossing branches are not selected by global nearest-point.
    A substantially off-route observation is reported without advancing state;
    the calling Agent must handle localization faults/deviations explicitly.
    """
    def __init__(self, route, search_ahead_m=30., max_deviation_m=5.):
        self.search_ahead_m=float(search_ahead_m)
        self.max_deviation_m=float(max_deviation_m)
        if not (math.isfinite(self.search_ahead_m) and self.search_ahead_m>0
                and math.isfinite(self.max_deviation_m) and self.max_deviation_m>0):
            raise ValueError('Positive finite tracker thresholds required')
        points=[];commands=[]
        for row in route['world']:
            xy=np.array([row['x'],row['y']],dtype=np.float64)
            mode=command_index(row['command'])
            if not np.isfinite(xy).all():raise ValueError('Invalid route point')
            if points and np.linalg.norm(xy-points[-1])<1e-6:
                commands[-1]=mode
            else:
                points.append(xy);commands.append(mode)
        if len(points)<2:raise ValueError('Route has no usable segments')
        self.points=np.stack(points)
        self.commands=commands
        self.lengths=np.linalg.norm(np.diff(self.points,axis=0),axis=1)
        self.arc=np.concatenate(([0.],np.cumsum(self.lengths)))
        self.progress_m=0.

    def update(self, actor_xy, lookahead_m=4.):
        position=np.asarray(actor_xy,dtype=np.float64)
        lookahead=float(lookahead_m)
        if position.shape!=(2,) or not np.isfinite(position).all():
            raise ValueError('Invalid tracker position')
        if not math.isfinite(lookahead) or lookahead<=0:
            raise ValueError('Positive finite lookahead required')
        end=min(self.arc[-1],self.progress_m+self.search_ahead_m)
        candidates=[]
        first=min(len(self.lengths)-1,max(0,int(np.searchsorted(self.arc,self.progress_m,side='right'))-1))
        for i in range(first,len(self.lengths)):
            if self.arc[i]>end:break
            lower=max(0.,(self.progress_m-self.arc[i])/self.lengths[i])
            upper=min(1.,(end-self.arc[i])/self.lengths[i])
            direction=self.points[i+1]-self.points[i]
            fraction=float(np.clip(np.dot(position-self.points[i],direction)/self.lengths[i]**2,lower,upper))
            point=self.points[i]+fraction*direction
            candidates.append((float(np.linalg.norm(position-point)),float(self.arc[i]+fraction*self.lengths[i])))
        distance,progress=min(candidates,key=lambda item:(item[0],item[1]))
        off_route=distance>self.max_deviation_m
        if not off_route:self.progress_m=max(self.progress_m,progress)
        target_arc=min(self.arc[-1],self.progress_m+lookahead)
        segment=min(len(self.lengths)-1,max(0,int(np.searchsorted(self.arc,target_arc,side='right'))-1))
        fraction=(target_arc-self.arc[segment])/self.lengths[segment]
        target=self.points[segment]+fraction*(self.points[segment+1]-self.points[segment])
        endpoint_distance=float(np.linalg.norm(position-self.points[-1]))
        return dict(target_world_xy=target,command_index=self.commands[segment+1],
                    progress_m=self.progress_m,remaining_m=float(self.arc[-1]-self.progress_m),
                    distance_to_route_m=distance,off_route=off_route,
                    at_end=bool(not off_route and endpoint_distance<=1.
                                and self.arc[-1]-self.progress_m<=1.))
