"""Environment-owned competition rig. All algorithms receive the same sensors."""
from sdk.sensor_contract import validate_sensors, configuration_id, PROFILE
import json
from pathlib import Path

SIMULATION_DT = 0.05
HISTORY_FRAMES = 2
RIG_PATH = Path(__file__).with_name('ivfc_mkz_scene0061_rig.json')
VEHICLE_BLUEPRINT = 'vehicle.ivfc.mkz_final'


def standard_sensors():
    """Use supplied Actor-local geometry; the environment owns all timing.

    The JSON is the unchanged source calibration. Its timing/publish_rate_hz
    and LiDAR multi-packet delivery metadata are deliberately not applied.
    Preserve ID order because scene fault aliases depend on it.
    """
    rig = json.loads(RIG_PATH.read_text(encoding='utf-8'))
    if rig['vehicle_blueprint'] != VEHICLE_BLUEPRINT or rig['carla_version'] != '0.9.16':
        raise ValueError('IVFC calibration vehicle/version mismatch')
    channels = [('front', 'CAM_FRONT'), ('rear', 'CAM_BACK'),
                ('front_left', 'CAM_FRONT_LEFT'), ('front_right', 'CAM_FRONT_RIGHT'),
                ('rear_left', 'CAM_BACK_LEFT'), ('rear_right', 'CAM_BACK_RIGHT'),
                ('radar_front', 'RADAR_FRONT'), ('radar_front_left', 'RADAR_FRONT_LEFT'),
                ('radar_front_right', 'RADAR_FRONT_RIGHT'),
                ('radar_rear_left', 'RADAR_BACK_LEFT'), ('radar_rear_right', 'RADAR_BACK_RIGHT'),
                ('lidar', 'LIDAR_TOP'), ('gps', 'GPS'), ('imu', 'IMU')]
    specs = []
    for name, channel in channels:
        row = rig['sensors'][channel]
        attrs = dict(row['attributes'])
        attrs.pop('sensor_tick', None)
        spec = dict(id=name, type=row['blueprint'], sensor_tick=SIMULATION_DT,
                    **dict(zip(('x', 'y', 'z'), row['actor_location_m'])),
                    **row['carla_rotation_deg'])
        if row['type'] == 'camera':
            camera = row['camera']
            raw = camera['rectified']
            spec.update(width=camera['output_image_size'][0], height=camera['output_image_size'][1],
                        fov=camera['fov_only']['attributes']['fov'],
                        intrinsic=camera['target_intrinsic_k'],
                        render_width=raw['raw_image_size'][0], render_height=raw['raw_image_size'][1],
                        render_fov=raw['attributes']['fov'],
                        source_pixel_offset_xy=raw['source_pixel_offset_xy'])
        else:
            fields = ('range', 'horizontal_fov', 'vertical_fov', 'points_per_second')
            if row['type'] == 'lidar':
                fields = ('range', 'channels', 'points_per_second', 'upper_fov',
                          'lower_fov', 'rotation_frequency', 'horizontal_fov')
            for key in fields:
                if key in attrs:
                    spec[key] = attrs.pop(key)
            if row['type'] == 'lidar':
                spec['rotation_frequency'] = 1.0 / SIMULATION_DT
        spec['attributes'] = attrs
        specs.append(spec)
    specs.append(dict(id='speed', type='sensor.speedometer', reading_frequency=round(1 / SIMULATION_DT)))
    return validate_sensors(specs)


def validate_fixed_task(task):
    specs = standard_sensors()
    if task.get('api_version') != '2' or task.get('sensor_profile') != PROFILE:
        raise ValueError('Require fixed-rig-v1 environment and current SDK')
    if task.get('sensors') != specs or task.get('sensor_configuration_id') != configuration_id(specs):
        raise ValueError('Fixed sensor configuration mismatch')
    if task.get('simulation_dt') != SIMULATION_DT:
        raise ValueError('Require 0.05 second simulation step')
    if task.get('history', {}).get('max_frames') != HISTORY_FRAMES:
        raise ValueError('Require environment-owned history length')
    return specs
