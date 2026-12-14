"""gRPC byte payload: uint32 BE JSON-header length, JSON, raw ndarray buffers."""
import json
import math
import struct
import numpy as np

LIMIT = 256 * 1024 * 1024
SERVICE = 'competition.v2.Agent'
OPTIONS = [('grpc.max_receive_message_length', LIMIT), ('grpc.max_send_message_length', LIMIT)]


def encode(value):
    buffers = []
    offset = 0
    def pack(obj):
        nonlocal offset
        if isinstance(obj, np.ndarray):
            if obj.dtype.kind not in 'biuf':
                raise ValueError('Only numeric arrays are supported')
            obj = np.ascontiguousarray(obj)
            item = {'__ndarray__': True, 'dtype': obj.dtype.str, 'shape': list(obj.shape),
                    'offset': offset, 'size': obj.nbytes}
            buffers.append(obj.tobytes()); offset += obj.nbytes
            return item
        if isinstance(obj, np.generic):
            return obj.item()
        if isinstance(obj, dict):
            return {str(k): pack(v) for k, v in obj.items()}
        if isinstance(obj, (tuple, list)):
            return [pack(v) for v in obj]
        return obj
    header = json.dumps(pack(value), allow_nan=False, separators=(',', ':')).encode()
    if len(header) + offset + 4 > LIMIT:
        raise ValueError('Message exceeds 256 MiB')
    return struct.pack('!I', len(header)) + header + b''.join(buffers)


def decode(message):
    if len(message) < 4 or len(message) > LIMIT:
        raise ValueError('Invalid packet length')
    length, = struct.unpack('!I', message[:4])
    if length > len(message)-4:
        raise ValueError('Truncated header')
    body = memoryview(message)[4+length:]
    def unpack(obj):
        if isinstance(obj, dict) and obj.get('__ndarray__') is True:
            dtype = np.dtype(obj['dtype']); shape = obj['shape']
            if dtype.kind not in 'biuf' or len(shape) > 4:
                raise ValueError('Invalid array type or rank')
            if any(type(n) is not int or n < 0 for n in shape):
                raise ValueError('Invalid shape')
            size = math.prod(shape)*dtype.itemsize
            offset = obj['offset']
            if type(offset) is not int or offset < 0 or size != obj['size'] or offset+size > len(body):
                raise ValueError('Invalid array bounds')
            return np.frombuffer(body[offset:offset+size], dtype=dtype).reshape(shape).copy()
        if isinstance(obj, dict):
            return {k: unpack(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [unpack(v) for v in obj]
        return obj
    return unpack(json.loads(message[4:4+length]))
