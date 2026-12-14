"""Validate SDK declared requirements plus small NumPy/Numba/Torch operations."""
from importlib.metadata import version, distribution
from pathlib import Path
import json
import numpy as np
import torch
import cv2
import grpc
import numba
from numba import njit
from packaging.requirements import Requirement
from sdk.wire import encode, decode
requirements=[]
for line in Path('/opt/ivfc/sdk/requirements-agent.txt').read_text().splitlines():
    if not line.strip() or line.lstrip().startswith('#'):continue
    req=Requirement(line)
    installed=version(req.name)
    assert installed in req.specifier,(req.name,installed,str(req.specifier))
    requirements.append({'name':req.name,'version':installed,'requirement':str(req.specifier)})
a=np.arange(12,dtype=np.float32).reshape(3,4)
assert np.array_equal(torch.from_numpy(a).numpy(),a)
assert np.array_equal(decode(encode({'a':a}))['a'],a)
f=njit(lambda x:x+1)
assert np.array_equal(f(np.arange(3)),np.array([1,2,3]))
report=dict(requirements=requirements,numpy=np.__version__,torch=torch.__version__,numba=numba.__version__,
            grpc=grpc.__version__,opencv=cv2.__version__,mmcv_numpy=[r for r in distribution('mmcv').requires if r.startswith('numpy')],
            jit=True,numpy_torch_roundtrip=True,sdk_array_roundtrip=True)
print(json.dumps(report,indent=2))
