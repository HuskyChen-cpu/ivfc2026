"""Synthetic API check only; contains no private scenarios or evaluator code."""
import argparse
from collections import deque
from copy import deepcopy
import hashlib
import json
import time

import grpc
import numpy as np
from sdk.wire import OPTIONS, SERVICE, encode, decode
from sdk.sensor_contract import validate_packet_budget, configuration_id, PROFILE
from sdk.navigation import apply_route_variants, SCHEMA
from sdk.fixed_sensors import standard_sensors, HISTORY_FRAMES
from sdk.public_contract import validate_sensors, validate_control

MAP = '''<?xml version="1.0"?><OpenDRIVE>
<header revMajor="1" revMinor="4" name="public_fixture" version="1.00" date="" north="0" south="0" east="0" west="0"/>
<road name="public_straight" length="100" id="1" junction="-1">
<planView><geometry s="0" x="0" y="0" hdg="0" length="100"><line/></geometry></planView>
<lanes><laneSection s="0"><center><lane id="0" type="none" level="false"/></center>
<right><lane id="-1" type="driving" level="false"><width sOffset="0" a="3.5" b="0" c="0" d="0"/></lane></right>
</laneSection></lanes></road></OpenDRIVE>'''


def sensor_samples(specs, frame):
    output = {}
    for spec in specs:
        kind = spec['type']
        if kind == 'sensor.camera.rgb':
            data = np.zeros((spec['height'], spec['width'], 4), dtype=np.uint8)
            data[:, :, 3] = 255
        elif kind in ('sensor.lidar.ray_cast', 'sensor.other.radar'):
            data = np.zeros((32, 4), dtype=np.float32)
        elif kind == 'sensor.other.gnss':
            data = np.array([0., 0., 0.], dtype=np.float64)
        elif kind == 'sensor.other.imu':
            data = np.array([0., 0., 9.81, 0., 0., 0., np.pi/2], dtype=np.float64)
        else:
            data = np.array([0.], dtype=np.float64)
        output[spec['id']] = dict(data=data, frame_id=frame, timestamp=frame*.05, valid=True)
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--endpoint', default='agent:50051')
    parser.add_argument('--step-timeout', type=float, default=2)
    parser.add_argument('--startup-timeout', type=float, default=180)
    args = parser.parse_args()
    channel = grpc.insecure_channel(args.endpoint, options=OPTIONS)
    grpc.channel_ready_future(channel).result(timeout=args.startup_timeout)
    rpc = {name: channel.unary_unary('/'+SERVICE+'/'+name,
        request_serializer=encode, response_deserializer=decode)
        for name in ('Reset', 'Step', 'Close')}
    specs = standard_sensors()
    count = HISTORY_FRAMES
    validate_packet_budget(specs, count)
    latencies = []
    for episode in ('public-check-1', 'public-check-2'):
        gps = [dict(lat=0., lon=0., z=0., command='LANEFOLLOW'),
               dict(lat=0., lon=.0009, z=0., command='LANEFOLLOW')]
        task = dict(api_version='2', sensor_profile=PROFILE, sensor_configuration_id=configuration_id(specs), episode_id=episode, sensors=specs,
            simulation_dt=.05, navigation=dict(gps=gps, destination=gps[-1], kind='nominal_route'),
            map=dict(content=MAP, format='OpenDRIVE', encoding='utf-8',
                     sha256=hashlib.sha256(MAP.encode()).hexdigest(), frame='CARLA map',
                     semantics='static_nominal_map_without_temporary_scene_changes'),
            history=dict(max_frames=count, order='oldest_to_newest', warmup='partial'),
            coordinates='CARLA left-handed; metres; degrees; IMU compass radians')
        dense_gps = [gps[0], dict(lat=0.,lon=.00045,z=0.,command='LANEFOLLOW'),gps[-1]]
        world = [dict(x=float(x),y=0.,z=0.,yaw=0.,command='LANEFOLLOW') for x in (0,50,100)]
        apply_route_variants(task['navigation'], dict(schema=SCHEMA,
            world_frame='CARLA map; metres; yaw degrees', gps_frame='CARLA geolocation',
            routes=dict(start_end=dict(kind='start_end',point_count=2,world=[world[0],world[-1]],gps=[dense_gps[0],dense_gps[-1]]),
                        dense=dict(kind='dense',point_count=3,world=world,gps=dense_gps))))
        reply = rpc['Reset'](task, timeout=120)
        assert reply.get('episode_id') == episode and reply.get('ready') is True
        assert reply.get('sensor_profile') == PROFILE
        assert reply.get('sensor_configuration_id') == configuration_id(specs)
        history = deque(maxlen=count)
        for frame in (1, 2, 4, 5, 6, 8):
            current = dict(frame_id=frame, simulation_time=frame*.05,
                           sensors=sensor_samples(specs, frame))
            packet = dict(current, episode_id=episode, history=list(history),
                          history_requested=count, history_available=len(history))
            started = time.monotonic()
            reply = rpc['Step'](packet, timeout=args.step_timeout)
            latencies.append(time.monotonic()-started)
            validate_control(reply, episode, frame)
            history.append(deepcopy(current))
        assert rpc['Close']({'episode_id': episode}, timeout=2).get('closed') is True
    channel.close()
    print(json.dumps(dict(status='passed', kind='synthetic_interface_only', episodes=2,
        steps=len(latencies), max_step_latency_s=max(latencies), sensors=specs,
        history_frames=count)))


if __name__ == '__main__':
    main()
