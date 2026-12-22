#!/usr/bin/env python3
"""Train the digit reader that runs inside the `digits` lab: a convolutional network with about six thousand weights.

usage: python3 tools/models/train_digits.py MNIST_DIR [--out src/packs/digits.bin.gz]

MNIST_DIR holds the four original files (train-images-idx3-ubyte.gz and so on, from Yann LeCun, Corinna Cortes and
Christopher Burges). Training pictures are shifted, turned and thickened at random, because readers do not draw like the
people in the dataset. Needs numpy and torch; about three minutes on four cores. Run by hand; not part of the build or CI.

The pack is a gzip of a 4-byte length, JSON (layer shapes, scores, a few sample pictures) and int8 tensors, one scale per row.
"""
import argparse, gzip, json, os, struct, sys, time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from train_bitgpt import ROOT


def idx(path):
    raw = gzip.open(path).read()
    dims = struct.unpack('>' + 'I' * raw[3], raw[4:4 + 4 * raw[3]])
    return torch.from_numpy(np.frombuffer(raw, np.uint8, offset=4 + 4 * raw[3]).reshape(dims).copy())


class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.c1, self.c2, self.out = nn.Conv2d(1, 8, 5, stride=2), nn.Conv2d(8, 16, 5, stride=2), nn.Linear(256, 10)

    def forward(self, x):                       # 28x28 -> 8 maps of 12x12 -> 16 maps of 4x4 -> 10 scores
        x = F.relu(self.c1(x))
        x = F.relu(self.c2(x))
        return self.out(F.dropout(x.flatten(1), 0.15, self.training))


def distort(x, g):
    n = len(x)
    r = lambda lo, hi: lo + (hi - lo) * torch.rand(n, generator=g)
    turn, zoom, shear = r(-0.26, 0.26), r(0.8, 1.2), r(-0.2, 0.2)
    c, s = torch.cos(turn) / zoom, torch.sin(turn) / zoom
    m = torch.stack([torch.stack([c, -s + shear, r(-0.16, 0.16)], 1), torch.stack([s, c, r(-0.16, 0.16)], 1)], 1)
    x = F.grid_sample(x, F.affine_grid(m, x.shape, align_corners=False), align_corners=False)
    thick = F.max_pool2d(x, 3, 1, 1)
    k = (torch.rand(n, 1, 1, 1, generator=g) < 0.35).float() * torch.rand(n, 1, 1, 1, generator=g)
    return x * (1 - k) + thick * k


def main():
    a = argparse.ArgumentParser()
    a.add_argument('mnist')
    a.add_argument('--out', default=os.path.join(ROOT, 'src/packs/digits.bin.gz'))
    a.add_argument('--epochs', type=int, default=12)
    args = a.parse_args()
    torch.manual_seed(3)
    g = torch.Generator().manual_seed(3)
    f = lambda n: idx(os.path.join(args.mnist, n + '.gz'))
    X, Y = f('train-images-idx3-ubyte').float()[:, None] / 255, f('train-labels-idx1-ubyte').long()
    Xt, Yt = f('t10k-images-idx3-ubyte').float()[:, None] / 255, f('t10k-labels-idx1-ubyte').long()
    net, t0, history = Net(), time.time(), []
    n = sum(p.numel() for p in net.parameters())
    steps = args.epochs * (len(X) // 128)
    opt = torch.optim.AdamW(net.parameters(), lr=4e-3, weight_decay=1e-3)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, 6e-3, total_steps=steps)

    def score():
        net.eval()
        with torch.no_grad():
            p = net(Xt).argmax(1)
        net.train()
        return (p == Yt).float().mean().item(), p
    for e in range(args.epochs):
        for part in torch.randperm(len(X), generator=g)[:len(X) // 128 * 128].split(128):
            loss = F.cross_entropy(net(distort(X[part], g)), Y[part], label_smoothing=0.03)
            opt.zero_grad(set_to_none=True); loss.backward(); opt.step(); sched.step()
        history.append(round(score()[0], 4))
        print(e, history[-1], f'{time.time() - t0:.0f} s', flush=True)
    tensors, body = [], b''
    for name, p in net.state_dict().items():
        w = p.numpy().reshape(p.shape[0], -1) if p.dim() > 1 else p.numpy()[None]
        scale = np.abs(w).max(axis=1, keepdims=True) / 127
        q = np.clip(np.round(w / scale), -127, 127).astype(np.int8)
        tensors.append({'name': name, 'shape': list(p.shape), 'at': len(body)})
        body += scale.astype('<f4').tobytes() + q.tobytes()
        body += b'\0' * (-len(body) % 4)
        p.copy_(torch.from_numpy((q * scale).reshape(p.shape)))
    acc, pred = score()
    confusion = [[int(((Yt == a) & (pred == b)).sum()) for b in range(10)] for a in range(10)]
    samples = {}
    for d in range(10):                         # one clear test picture of each digit, 4 bits per pixel
        i = int(torch.nonzero(Yt == d)[7])
        samples[d] = ''.join('%x' % int(v * 15 + 0.5) for v in Xt[i, 0].flatten())
    head = json.dumps({'parameters': n, 'accuracy': round(acc, 4), 'history': history, 'confusion': confusion, 'samples': samples, 'tensors': tensors}, separators=(',', ':')).encode()
    head += b' ' * (-len(head) % 4)
    with open(args.out, 'wb') as out:
        out.write(gzip.compress(struct.pack('<I', len(head)) + head + body, 9, mtime=0))
    print(f'{n:,} weights, {acc:.2%} of the test digits right after int8, {os.path.getsize(args.out)} bytes')


if __name__ == '__main__':
    main()
