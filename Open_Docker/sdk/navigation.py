"""Two named public navigation sequences with identical endpoints."""
from copy import deepcopy
import math

SCHEMA = 'competition.route_variants.v1'


def validate_route_variants(bundle):
    if bundle.get('schema') != SCHEMA:
        raise ValueError('Unsupported route variants schema')
    routes = bundle['routes']
    if set(routes) != {'start_end', 'dense'}:
        raise ValueError('Require start_end and dense routes')
    for name, route in routes.items():
        n = route['point_count']
        if route['kind'] != name or type(n) is not int:
            raise ValueError('Invalid route kind/count')
        if n != len(route['world']) or n != len(route['gps']):
            raise ValueError('World/GPS route length mismatch')
        if (name == 'start_end' and n != 2) or (name == 'dense' and n <= 2):
            raise ValueError('Require two endpoints and intermediate dense points')
        for world, gps in zip(route['world'], route['gps']):
            for point, fields in ((world, ('x', 'y', 'z', 'yaw')), (gps, ('lat', 'lon', 'z'))):
                if any(type(point[k]) not in (int, float) or not math.isfinite(point[k]) for k in fields):
                    raise ValueError('Invalid route coordinate')
            if not isinstance(world['command'], str) or world['command'] != gps['command']:
                raise ValueError('World/GPS command mismatch')
    for frame in ('world', 'gps'):
        dense = routes['dense'][frame]
        if routes['start_end'][frame] != [dense[0], dense[-1]]:
            raise ValueError('Route endpoints differ')
    return bundle


def apply_route_variants(navigation, bundle):
    validate_route_variants(bundle)
    navigation['route_schema'] = SCHEMA
    navigation['routes'] = deepcopy(bundle['routes'])
    navigation['world_frame'] = bundle['world_frame']
    navigation['gps_frame'] = bundle['gps_frame']
    navigation['default_route'] = 'dense'
    # Legacy fields keep the same dense-route meaning.
    navigation['gps'] = deepcopy(bundle['routes']['dense']['gps'])
    navigation['destination'] = deepcopy(navigation['gps'][-1])
    if 'route' in navigation:
        navigation['route'] = deepcopy(bundle['routes']['dense']['world'])
    return navigation
