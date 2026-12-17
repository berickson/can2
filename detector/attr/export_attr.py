"""Export the attribute net to ONNX for the OAK-D (RVC2).

The Myriad X compiler in OpenVINO 2022.3 has no HardSigmoid/HardSwish, which MobileNetV3
uses. They are swapped for the identical relu6(x + 3) / 6 forms, which compile.
Output: one vector [p_red, p_green, p_blue, p_silver, p_coke, p_diet_coke, p_none, p_partial].

    python detector/attr/export_attr.py ~/can_data/attr/v1/best.pt ~/can_data/attr/v1/attr.onnx
"""
import sys
from pathlib import Path

import torch
import torch.nn as nn
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from attr.train_attr import SZ, AttrNet  # noqa: E402


class HSig(nn.Module):
    def forward(self, x):
        return F.relu6(x + 3.0) / 6.0


class HSwish(nn.Module):
    def forward(self, x):
        return x * F.relu6(x + 3.0) / 6.0


def swap(m):
    for name, c in m.named_children():
        if isinstance(c, nn.Hardsigmoid):
            setattr(m, name, HSig())
        elif isinstance(c, nn.Hardswish):
            setattr(m, name, HSwish())
        else:
            swap(c)


class Export(nn.Module):
    def __init__(self, n):
        super().__init__()
        self.n = n

    def forward(self, x):
        c, b, p = self.n(x)
        return torch.cat([c.softmax(1), b.softmax(1), torch.sigmoid(p)[:, None]], 1)


net = AttrNet(pretrained=False)
net.load_state_dict(torch.load(sys.argv[1], map_location="cpu"))
net.eval()
x = torch.rand(4, 3, SZ, SZ)
ref = Export(net)(x)
swap(net)
out = Export(net)(x)
assert torch.allclose(ref, out, atol=1e-5), (ref - out).abs().max()
torch.onnx.export(Export(net), torch.zeros(1, 3, SZ, SZ), sys.argv[2], opset_version=12,
                  input_names=["crop"], output_names=["attrs"], dynamo=False)
print("exported", sys.argv[2])
