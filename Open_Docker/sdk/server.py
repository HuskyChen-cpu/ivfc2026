"""Serve a participant's Python algorithm over the public gRPC boundary."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import importlib.util
import signal
import os
import grpc
from sdk.wire import SERVICE, OPTIONS, encode, decode
from sdk.sensor_contract import PROFILE, configuration_id
from sdk.fixed_sensors import validate_fixed_task


def make_server(agent, address):
    executor = ThreadPoolExecutor(max_workers=1)
    server = grpc.server(executor, options=OPTIONS)
    server._competition_executor = executor
    episode = None
    last_frame = -1
    def reset(request, context):
        nonlocal episode, last_frame
        try:
            specs = validate_fixed_task(request)
        except ValueError as exc:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, str(exc))
        agent.reset(request)
        episode, last_frame = request['episode_id'], -1
        return {'episode_id': episode, 'ready': True, 'sensor_profile': PROFILE,
                'sensor_configuration_id': configuration_id(specs)}
    def step(request, context):
        nonlocal last_frame
        if request['episode_id'] != episode or request['frame_id'] <= last_frame:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, 'Wrong episode or non-increasing frame')
        last_frame = request['frame_id']
        control = agent.run_step(request)
        return {'episode_id': episode, 'frame_id': last_frame, 'control': control}
    def close(request, context):
        nonlocal episode
        agent.close(); episode = None
        return {'closed': True}
    handlers = {name: grpc.unary_unary_rpc_method_handler(
        fn, request_deserializer=decode, response_serializer=encode)
        for name, fn in [('Reset', reset), ('Step', step), ('Close', close)]}
    server.add_generic_rpc_handlers((grpc.method_handlers_generic_handler(SERVICE, handlers),))
    port = server.add_insecure_port(address)
    if not port:
        raise RuntimeError('Cannot bind '+address)
    return server, port


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--agent', required=True)
    parser.add_argument('--listen', default='0.0.0.0:50051')
    args = parser.parse_args()
    if os.getenv("SENSOR_CONFIG"):
        parser.error("SENSOR_CONFIG retired: the environment supplies fixed-rig-v1")
    spec = importlib.util.spec_from_file_location('participant', args.agent)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    server, _ = make_server(module.Agent(), args.listen)
    server.start()
    def stop(*_): server.stop(2)
    signal.signal(signal.SIGTERM, stop); signal.signal(signal.SIGINT, stop)
    print('Participant ready at '+args.listen, flush=True)
    try:
        server.wait_for_termination()
    finally:
        server.stop(2).wait(timeout=5)
        server._competition_executor.shutdown(wait=True)


if __name__ == '__main__': main()
