# -*- coding: utf-8 -*-
"""分布式调试：用长超时给远端 Agent 发送一次 Reset，预热重型模型。

不调用 Close，避免释放已加载的 AutoMoT 权重。官方 check_client 的 Reset
超时只有 120s，而 AutoMoT 首次加载约 235s，所以必须先预热。
"""
import argparse
import hashlib

import grpc

from sdk.wire import SERVICE, OPTIONS, encode, decode
from sdk.sensor_contract import configuration_id
from sdk.fixed_sensors import standard_sensors, HISTORY_FRAMES
from sdk.navigation import apply_route_variants, SCHEMA
from sdk.check_client import MAP


def build_task(episode='warmup-episode'):
    specs = standard_sensors()
    gps = [dict(lat=0., lon=0., z=0., command='LANEFOLLOW'),
           dict(lat=0., lon=.0009, z=0., command='LANEFOLLOW')]
    task = dict(api_version='2', sensor_profile='fixed-rig-v1',
                sensor_configuration_id=configuration_id(specs),
                episode_id=episode, sensors=specs, simulation_dt=.05,
                navigation=dict(gps=gps, destination=gps[-1], kind='nominal_route'),
                map=dict(content=MAP, format='OpenDRIVE', encoding='utf-8',
                         sha256=hashlib.sha256(MAP.encode()).hexdigest(),
                         frame='CARLA map',
                         semantics='static_nominal_map_without_temporary_scene_changes'),
                history=dict(max_frames=HISTORY_FRAMES,
                             order='oldest_to_newest', warmup='partial'),
                coordinates='CARLA left-handed; metres; degrees; IMU compass radians')
    dense_gps = [gps[0], dict(lat=0., lon=.00045, z=0., command='LANEFOLLOW'), gps[-1]]
    world = [dict(x=float(x), y=0., z=0., yaw=0., command='LANEFOLLOW')
             for x in (0, 50, 100)]
    apply_route_variants(task['navigation'], dict(
        schema=SCHEMA, world_frame='CARLA map; metres; yaw degrees',
        gps_frame='CARLA geolocation',
        routes=dict(
            start_end=dict(kind='start_end', point_count=2,
                           world=[world[0], world[-1]],
                           gps=[dense_gps[0], dense_gps[-1]]),
            dense=dict(kind='dense', point_count=3,
                       world=world, gps=dense_gps))))
    return task


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--endpoint', default='192.168.50.2:50051')
    p.add_argument('--timeout', type=float, default=600)
    a = p.parse_args()
    ch = grpc.insecure_channel(a.endpoint, options=OPTIONS)
    grpc.channel_ready_future(ch).result(timeout=60)
    reset = ch.unary_unary('/' + SERVICE + '/Reset',
                           request_serializer=encode,
                           response_deserializer=decode)
    reply = reset(build_task(), timeout=a.timeout)
    print('warmup reply:', reply, flush=True)
    ch.close()


if __name__ == '__main__':
    main()
