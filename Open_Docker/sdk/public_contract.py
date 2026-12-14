"""Shared public sensor contract; existing action validation remains unchanged."""
import math
from sdk.sensor_contract import ALLOWED, PROFILE, validate_sensors


def validate_control(reply, episode, frame):
    if reply.get('episode_id') != episode or reply.get('frame_id') != frame:
        raise ValueError('Control episode/frame mismatch')
    control = reply['control']
    if set(control) != {'throttle','brake','steer','reverse','hand_brake'}:
        raise ValueError('Control fields mismatch')
    for key, lo, hi in [('throttle',0,1),('brake',0,1),('steer',-1,1)]:
        value = control[key]
        if type(value) not in (int, float) or not math.isfinite(value) or not lo <= value <= hi:
            raise ValueError('Invalid '+key)
    if any(type(control[k]) is not bool for k in ('reverse','hand_brake')):
        raise ValueError('Gear/brake flags must be boolean')
    return control
