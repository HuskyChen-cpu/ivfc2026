"""Sensor decoding and validation for the fixed competition rig; wire API v2."""
import math

PROFILE = 'fixed-rig-v1'
ALLOWED = frozenset(('sensor.camera.rgb', 'sensor.lidar.ray_cast',
                     'sensor.other.radar', 'sensor.other.gnss',
                     'sensor.other.imu', 'sensor.speedometer'))
POSE = ('x', 'y', 'z', 'yaw', 'pitch', 'roll')
LIDAR_FIELDS = ('range', 'channels', 'points_per_second', 'upper_fov',
                'lower_fov', 'rotation_frequency', 'horizontal_fov')
RADAR_FIELDS = ('range', 'horizontal_fov', 'vertical_fov', 'points_per_second')
CAMERA_CALIBRATION = ('intrinsic', 'render_width', 'render_height', 'render_fov',
                      'source_pixel_offset_xy')
EXTRA_ATTRIBUTES = {
    'sensor.camera.rgb': ('lens_k', 'lens_kcube', 'lens_circle_multiplier',
                          'enable_postprocess_effects', 'motion_blur_intensity',
                          'gamma', 'exposure_mode', 'exposure_compensation'),
    'sensor.lidar.ray_cast': ('noise_seed', 'noise_stddev', 'dropoff_general_rate',
                             'dropoff_zero_intensity', 'atmosphere_attenuation_rate',
                             'dropoff_intensity_limit'),
    'sensor.other.radar': ('noise_seed',),
    'sensor.other.gnss': ('noise_seed', 'noise_lat_stddev', 'noise_lat_bias',
                         'noise_lon_stddev', 'noise_lon_bias', 'noise_alt_stddev', 'noise_alt_bias'),
    'sensor.other.imu': ('noise_seed', 'noise_accel_stddev_x', 'noise_accel_stddev_y',
                        'noise_accel_stddev_z', 'noise_gyro_stddev_x', 'noise_gyro_stddev_y',
                        'noise_gyro_stddev_z', 'noise_gyro_bias_x', 'noise_gyro_bias_y', 'noise_gyro_bias_z'),
}


def number(value, name, lo, hi, integer=False):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError('Invalid finite numeric field: ' + name)
    if integer and type(value) is not int:
        raise ValueError('Integer required: ' + name)
    if not lo <= value <= hi:
        raise ValueError('Out of range: ' + name)
    return value


def validate_sensors(specs):
    if not isinstance(specs, list) or not specs:
        raise ValueError('Require a nonempty sensor list')
    counts, ids, result = {}, set(), []
    for raw in specs:
        if not isinstance(raw, dict):
            raise ValueError('Sensor specification must be an object')
        spec = dict(raw)
        kind, name = spec.get('type'), spec.get('id')
        if not isinstance(kind, str) or kind not in ALLOWED:
            raise ValueError('Unsupported sensor type')
        if not isinstance(name, str) or not name or len(name) > 64 or name in ids:
            raise ValueError('Invalid or duplicate sensor id')
        ids.add(name)
        counts[kind] = counts.get(kind, 0) + 1
        allowed = {'type', 'id', *POSE}
        if 'attributes' in spec:
            allowed.add('attributes')
            attrs = spec['attributes']
            if not isinstance(attrs, dict) or set(attrs) - set(EXTRA_ATTRIBUTES.get(kind, ())):
                raise ValueError('Unsupported blueprint attributes for ' + kind)
            for key, value in attrs.items():
                if key == 'enable_postprocess_effects':
                    if type(value) is not bool:
                        raise ValueError('Boolean required: ' + key)
                elif key == 'exposure_mode':
                    if type(value) is not str or value not in ('manual', 'histogram'):
                        raise ValueError('exposure_mode must be manual or histogram')
                elif key == 'gamma':
                    number(value, key, 0, math.inf)
                    if value <= 0:
                        raise ValueError('gamma must be positive')
                elif key == 'exposure_compensation':
                    number(value, key, -math.inf, math.inf)
                elif key == 'atmosphere_attenuation_rate':
                    number(value, key, 0, math.inf)
                elif key == 'noise_seed':
                    number(value, key, 0, 2147483647, integer=True)
                elif key in ('dropoff_general_rate', 'dropoff_zero_intensity', 'motion_blur_intensity',
                             'dropoff_intensity_limit'):
                    number(value, key, 0, 1)
                else:
                    number(value, key, 0 if ('stddev' in key or key == 'lens_circle_multiplier') else -math.inf,
                           math.inf)
        if kind == 'sensor.speedometer':
            allowed.add('reading_frequency')
            number(spec.get('reading_frequency', 20), 'reading_frequency', 20, 20)
            spec['reading_frequency'] = 20
        else:
            allowed.add('sensor_tick')
            # Synchronous 20 Hz delivery requires a measurement every world tick.
            # Faster requested periods are capped by simulation_dt, never fabricated.
            spec['sensor_tick'] = number(spec.get('sensor_tick', .05), 'sensor_tick', 0, .05)
            for key in POSE:
                value = number(spec.get(key, 0.), key, -math.inf, math.inf)
                spec[key] = float(value) if key in POSE[:3] else (float(value)+180) % 360-180
        if kind == 'sensor.camera.rgb':
            allowed.update(('width', 'height', 'fov'))
            number(spec.get('width'), 'width', 1, math.inf, integer=True)
            number(spec.get('height'), 'height', 1, math.inf, integer=True)
            number(spec.get('fov'), 'fov', 0, 180)
            if not 0 < spec['fov'] < 180:
                raise ValueError('Pinhole camera requires 0 < fov < 180 degrees')
            if any(key in spec for key in CAMERA_CALIBRATION):
                allowed.update(CAMERA_CALIBRATION)
                if not all(key in spec for key in CAMERA_CALIBRATION):
                    raise ValueError('Incomplete camera calibration')
                k = spec['intrinsic']
                if not isinstance(k, list) or len(k) != 3 or any(
                        not isinstance(row, list) or len(row) != 3 for row in k):
                    raise ValueError('Camera intrinsic must be a 3x3 list')
                for row in k:
                    for value in row:
                        number(value, 'intrinsic', -math.inf, math.inf)
                if k[0][0] <= 0 or k[1][1] <= 0 or k[2] != [0, 0, 1] or k[0][1] != 0 or k[1][0] != 0:
                    raise ValueError('Require a positive pinhole intrinsic without skew')
                for key in ('render_width', 'render_height'):
                    number(spec[key], key, 1, math.inf, integer=True)
                number(spec['render_fov'], 'render_fov', 0, 180)
                if not 0 < spec['render_fov'] < 180:
                    raise ValueError('Invalid render_fov')
                offset = spec['source_pixel_offset_xy']
                if not isinstance(offset, list) or len(offset) != 2:
                    raise ValueError('Require two camera sampling offsets')
                for value in offset:
                    number(value, 'source_pixel_offset_xy', -math.inf, math.inf)
                focal = spec['render_width'] / (2 * math.tan(math.radians(spec['render_fov']) / 2))
                if not (math.isclose(k[0][0], focal, rel_tol=1e-9)
                        and math.isclose(k[1][1], focal, rel_tol=1e-9)
                        and math.isclose(spec['render_width']/2-k[0][2], offset[0], abs_tol=1e-7)
                        and math.isclose(spec['render_height']/2-k[1][2], offset[1], abs_tol=1e-7)):
                    raise ValueError('Camera render/crop geometry does not match output intrinsic')
                if any(v < 0 or v + spec[size] > spec[raw] for v, size, raw in
                       zip(offset, ('width', 'height'), ('render_width', 'render_height'))):
                    raise ValueError('Camera sampling falls outside the render image')
        elif kind == 'sensor.lidar.ray_cast':
            allowed.update(LIDAR_FIELDS)
            # Generic normalization; the environment always supplies standard_sensors().
            spec = dict(dict(range=60, channels=32, points_per_second=200000,
                             upper_fov=10, lower_fov=-30, rotation_frequency=20, horizontal_fov=360), **spec)
            number(spec['range'], 'range', 0, math.inf)
            if spec['range'] <= 0: raise ValueError('range must be positive')
            number(spec['horizontal_fov'], 'horizontal_fov', 0, 360)
            if spec['horizontal_fov'] <= 0: raise ValueError('horizontal_fov must be positive')
            number(spec['channels'], 'channels', 1, math.inf, integer=True)
            number(spec['points_per_second'], 'points_per_second', 1, math.inf, integer=True)
            number(spec['lower_fov'], 'lower_fov', -90, 90)
            number(spec['upper_fov'], 'upper_fov', -90, 90)
            if spec['lower_fov'] >= spec['upper_fov']:
                raise ValueError('LiDAR lower_fov must be less than upper_fov')
            number(spec['rotation_frequency'], 'rotation_frequency', 0, math.inf)
            if spec['rotation_frequency'] <= 0:
                raise ValueError('LiDAR rotation_frequency must be positive')
        elif kind == 'sensor.other.radar':
            allowed.update(RADAR_FIELDS)
            spec = dict(dict(range=100, horizontal_fov=30, vertical_fov=30,
                             points_per_second=1500), **spec)
            number(spec['range'], 'range', 0, math.inf)
            if spec['range'] <= 0: raise ValueError('range must be positive')
            for key in ('horizontal_fov', 'vertical_fov'):
                number(spec[key], key, 0, 180)
                if not 0 < spec[key] < 180:
                    raise ValueError('Radar requires 0 < FOV < 180 degrees')
            number(spec['points_per_second'], 'points_per_second', 1, math.inf, integer=True)
        if set(spec) - allowed:
            raise ValueError('Unsupported sensor fields: ' + ', '.join(sorted(set(spec)-allowed)))
        result.append(spec)
    return result


def blueprint_attributes(spec):
    """CARLA blueprint attributes for an already validated physical sensor."""
    kind = spec['type']
    if kind == 'sensor.speedometer':
        raise ValueError('Speedometer is a pseudo-sensor')
    attrs = {'sensor_tick': str(spec.get('sensor_tick', .05))}
    fields = (('width', 'height', 'fov') if kind == 'sensor.camera.rgb' else
              LIDAR_FIELDS if kind == 'sensor.lidar.ray_cast' else
              RADAR_FIELDS if kind == 'sensor.other.radar' else ())
    names = {'width': 'image_size_x', 'height': 'image_size_y'}
    attrs.update({names.get(k, k): str(spec[k]) for k in fields})
    if kind == 'sensor.camera.rgb' and 'intrinsic' in spec:
        attrs.update(image_size_x=str(spec['render_width']), image_size_y=str(spec['render_height']),
                     fov=str(spec['render_fov']))
    attrs.update({k: str(v).lower() if type(v) is bool else str(v)
                  for k, v in spec.get('attributes', {}).items()})
    return attrs


def decode_measurement(kind, data, spec=None):
    """Normalize physical CARLA samples identically in public and organizer runners."""
    import numpy as np
    if kind == 'sensor.camera.rgb':
        image = np.frombuffer(data.raw_data, np.uint8).reshape(data.height, data.width, 4)
        if spec is not None and 'intrinsic' in spec:
            import cv2
            if (data.width, data.height) != (spec['render_width'], spec['render_height']):
                raise ValueError('Camera raw dimensions do not match declared calibration')
            dx, dy = spec['source_pixel_offset_xy']
            inverse_map = np.array([[1., 0., dx], [0., 1., dy]], dtype=np.float64)
            return cv2.warpAffine(image, inverse_map, (spec['width'], spec['height']),
                                  flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                                  borderMode=cv2.BORDER_CONSTANT)
        return image.copy()
    if kind == 'sensor.lidar.ray_cast':
        return np.frombuffer(data.raw_data, np.float32).reshape(-1, 4).copy()
    if kind == 'sensor.other.radar':
        # CARLA raw: velocity, azimuth, altitude, depth. Match B2D's flip(1).
        return np.frombuffer(data.raw_data, np.float32).reshape(-1, 4)[:, ::-1].copy()
    if kind == 'sensor.other.gnss':
        return np.array([data.latitude, data.longitude, data.altitude], dtype=np.float64)
    if kind == 'sensor.other.imu':
        a, g = data.accelerometer, data.gyroscope
        return np.array([a.x, a.y, a.z, g.x, g.y, g.z, data.compass], dtype=np.float64)
    raise ValueError('Unsupported physical sensor: ' + kind)


def configuration_id(specs):
    """Stable identity of the accepted per-episode configuration."""
    import hashlib
    import json
    return hashlib.sha256(json.dumps(specs, sort_keys=True, separators=(',', ':'),
                                    allow_nan=False).encode()).hexdigest()


def validate_packet_budget(specs, history_frames):
    """Reject impossible uncompressed packets before spawning any sensors."""
    from sdk.wire import LIMIT
    if type(history_frames) is not int or not 0 <= history_frames <= 4:
        raise ValueError('history_frames must be integer 0..4')
    size = 0
    for spec in specs:
        kind = spec['type']
        if kind == 'sensor.camera.rgb':
            size += spec['width'] * spec['height'] * 4
        elif kind in ('sensor.lidar.ray_cast', 'sensor.other.radar'):
            size += math.ceil(spec['points_per_second'] * .05) * 16
        else:
            size += 56
    estimate = size * (history_frames + 1) + 1024 * len(specs) * (history_frames + 1)
    if estimate >= LIMIT:
        raise ValueError('Declared sensors/history exceed the transport packet budget: '
                         + str(estimate) + ' bytes estimated, limit ' + str(LIMIT)
                         + '; reduce history_frames or sensor data volume')
    return estimate
