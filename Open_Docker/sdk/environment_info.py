"""Query environment-owned public catalog and interface, without CARLA or a model."""
import argparse,json
from pathlib import Path

def main():
 p=argparse.ArgumentParser();p.add_argument('--catalog',action='store_true');a=p.parse_args()
 from sdk.fixed_sensors import standard_sensors,SIMULATION_DT,HISTORY_FRAMES,VEHICLE_BLUEPRINT
 from sdk.sensor_contract import configuration_id,PROFILE
 specs=standard_sensors()
 result=dict(runtime_schema='competition.runtime.v1',api_version='2',sensor_profile=PROFILE,
  sensor_configuration_id=configuration_id(specs),sensors=specs,simulation_dt=SIMULATION_DT,
  algorithm_request_interval_s=SIMULATION_DT,history_frames=HISTORY_FRAMES,
  ego_vehicle_blueprint=VEHICLE_BLUEPRINT,protocol='gRPC',agent_port=50051,
  methods=['Reset','Step','Close'],recording_views=['none','front','topdown','both'])
 if a.catalog:
  rows=json.loads(Path('/opt/benchmark/cases.json').read_text())['cases']
  result['cases']=[{k:r[k] for k in ('case_id','scene','level','town')} for r in rows]
 print(json.dumps(result))
if __name__=='__main__':main()
