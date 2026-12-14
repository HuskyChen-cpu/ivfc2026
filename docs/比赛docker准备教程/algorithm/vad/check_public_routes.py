"""Offline projection regression against exported public route_variants.json files.

Usage: python3 algorithm/vad/check_public_routes.py /path/to/exported/cases
No simulator, model weights or private scenario state is used.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import numpy as np
from navigation import RouteGeoProjector


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cases',type=Path)
    args=parser.parse_args()
    paths=sorted(args.cases.rglob('route_variants.json'))
    if not paths:parser.error('No route_variants.json files found')
    counts=defaultdict(Counter)
    failures=[]
    maximum=0.
    for path in paths:
        bundle=json.loads(path.read_text())
        for name,route in bundle['routes'].items():
            try:
                projector=RouteGeoProjector(route)
                maximum=max(maximum,projector.max_residual_m)
                for point,gps in zip(route['world'],route['gps']):
                    error=np.linalg.norm(projector.world_xy([gps['lat'],gps['lon']])-
                                         np.array([point['x'],point['y']]))
                    assert error<=.25,error
                counts[bundle['scene']][name]+=1
            except (ValueError,AssertionError) as exc:
                failures.append(dict(case=bundle.get('case_id'),route=name,error=str(exc)))
    print(json.dumps(dict(cases=len(paths),counts=counts,max_residual_m=maximum,
                          failures=failures),ensure_ascii=False,indent=2))
    if failures:raise SystemExit(1)


if __name__=='__main__':main()
