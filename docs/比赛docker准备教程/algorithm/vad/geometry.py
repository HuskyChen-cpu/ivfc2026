"""Official CARLA Actor calibration -> original VAD model reference frame.

Column vectors, metres, degrees for CARLA Euler angles.
Actor: x forward, y right, z up (left handed).
VAD ego: x forward, y left, z up (right handed).
VAD model 'lidar': x right, y forward, z up, fixed learned reference.
This reference is NOT the position/orientation of the physical SDK LiDAR.
"""
import math
import numpy as np

CAMERA_CHANNELS = (
    ('front', 'CAM_FRONT'), ('front_left', 'CAM_FRONT_LEFT'),
    ('front_right', 'CAM_FRONT_RIGHT'), ('rear', 'CAM_BACK'),
    ('rear_left', 'CAM_BACK_LEFT'), ('rear_right', 'CAM_BACK_RIGHT'),
)

# Preserve the training/inference reference in the original VAD agent.
MODEL_LIDAR_TO_EGO = np.array([
    [0., 1., 0., -.39], [-1., 0., 0., 0.],
    [0., 0., 1., 1.84], [0., 0., 0., 1.],
], dtype=np.float64)
EGO_TO_ACTOR = np.diag([1., -1., 1., 1.])
SENSOR_CARLA_TO_OPTICAL = np.array([
    [0., 1., 0., 0.], [0., 0., -1., 0.],
    [1., 0., 0., 0.], [0., 0., 0., 1.],
], dtype=np.float64)


def actor_from_sensor(spec):
    """CARLA local sensor XYZ -> Actor XYZ using CARLA Euler convention."""
    pitch, yaw, roll = [math.radians(float(spec[k])) for k in ('pitch','yaw','roll')]
    cp, sp = math.cos(pitch), math.sin(pitch)
    cy, sy = math.cos(yaw), math.sin(yaw)
    cr, sr = math.cos(roll), math.sin(roll)
    transform = np.eye(4, dtype=np.float64)
    transform[:3,:3] = [
        [cp*cy, cy*sp*sr-sy*cr, -cy*sp*cr-sy*sr],
        [cp*sy, sy*sp*sr+cy*cr, -sy*sp*cr+cy*sr],
        [sp, -cp*sr, cp*cr],
    ]
    transform[:3,3] = [float(spec[k]) for k in ('x','y','z')]
    if not np.isfinite(transform).all():
        raise ValueError('Non-finite sensor pose: '+spec['id'])
    return transform


def camera_matrices(specs):
    """Return ordered VAD camera projection matrices for delivered SDK images.

    The SDK intrinsic already describes the cropped output image. Do not
    subtract source_pixel_offset_xy again. Image scaling is handled later by
    VAD's existing RandomScaleImageMultiViewImage pipeline, exactly once.
    """
    by_id = {s['id']:s for s in specs}
    if len(by_id) != len(specs):
        raise ValueError('Duplicate sensor IDs')
    actor_from_model = EGO_TO_ACTOR @ MODEL_LIDAR_TO_EGO
    lidar2cam, lidar2img = [], []
    for sdk_id, _ in CAMERA_CHANNELS:
        spec = by_id[sdk_id]
        if spec['type'] != 'sensor.camera.rgb':
            raise ValueError('RGB camera required: '+sdk_id)
        intrinsic = np.asarray(spec['intrinsic'], dtype=np.float64)
        if intrinsic.shape != (3,3) or not np.isfinite(intrinsic).all():
            raise ValueError('Invalid output intrinsic: '+sdk_id)
        optical_from_model = (SENSOR_CARLA_TO_OPTICAL
                              @ np.linalg.inv(actor_from_sensor(spec))
                              @ actor_from_model)
        projection = np.eye(4, dtype=np.float64)
        projection[:3,:3] = intrinsic
        lidar2cam.append(optical_from_model)
        lidar2img.append(projection @ optical_from_model)
    return dict(camera_ids=[n for n,_ in CAMERA_CHANNELS],
                lidar2cam=np.stack(lidar2cam), lidar2img=np.stack(lidar2img),
                lidar2ego=MODEL_LIDAR_TO_EGO.copy())
