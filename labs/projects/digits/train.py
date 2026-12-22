"""train.py: learn to read digits, then write what was learned into weights.json for the page.

    python3 -m pip install scikit-learn
    python3 train.py                       downloads MNIST once (about 15 MB), trains for a few minutes
"""
import argparse
import base64
import json
import time

import numpy as np
from sklearn.datasets import fetch_openml
from sklearn.neural_network import MLPClassifier


def load():
    x, y = fetch_openml("mnist_784", version=1, return_X_y=True, as_frame=False)
    x = x.astype(np.float32).reshape(-1, 28, 28) / 255
    y = y.astype(int)
    return x[:60000], y[:60000], x[60000:], y[60000:]                 # the last 10,000 are for the final examination


def disturb(x, rng):
    """The same digits, but moved, leaning, larger or smaller, bolder: as different people draw them."""
    n = len(x)
    shear, zoom = rng.uniform(-0.25, 0.25, n), rng.uniform(0.85, 1.15, n)
    dx, dy = rng.uniform(-2.5, 2.5, n), rng.uniform(-2.5, 2.5, n)
    rows, cols = np.mgrid[0:28, 0:28] - 13.5
    fromrow = rows[None] / zoom[:, None, None] + 13.5 - dy[:, None, None]
    fromcol = (cols[None] + shear[:, None, None] * rows[None]) / zoom[:, None, None] + 13.5 - dx[:, None, None]
    r, c = np.rint(fromrow).astype(int), np.rint(fromcol).astype(int)
    inside = (r >= 0) & (r < 28) & (c >= 0) & (c < 28)
    out = np.where(inside, x[np.arange(n)[:, None, None], r.clip(0, 27), c.clip(0, 27)], 0)
    bold = rng.random(n) < 0.3
    out[bold, :, 1:] = np.maximum(out[bold, :, 1:], out[bold, :, :-1])
    return out.astype(np.float32)


def pack(matrix):
    """Round every number to one of 255 steps. A tenth of the size, and hardly any loss."""
    scale = float(np.abs(matrix).max() / 127)
    return {"shape": matrix.shape, "scale": scale, "data": base64.b64encode(np.rint(matrix / scale).astype(np.int8).tobytes()).decode()}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--hidden", type=int, default=64)
    p.add_argument("--epochs", type=int, default=15)
    a = p.parse_args()
    x, y, xtest, ytest = load()
    rng = np.random.default_rng(1)
    hard = disturb(xtest, np.random.default_rng(2))
    net = MLPClassifier((a.hidden,), batch_size=200, learning_rate_init=0.002, random_state=1)
    start = time.time()
    for epoch in range(1, a.epochs + 1):
        if epoch == a.epochs - 3:
            net.learning_rate_init = net._optimizer.learning_rate_init = 0.0004       # small steps at the end
        order = rng.permutation(len(x))
        net.partial_fit(disturb(x, rng)[order].reshape(-1, 784), y[order], classes=range(10))
        if epoch % 5 == 0 or epoch == 1:
            print(f"round {epoch:2}: {net.score(xtest.reshape(-1, 784), ytest):.2%} right, {net.score(hard.reshape(-1, 784), ytest):.2%} of the disturbed ones, {time.time() - start:.0f} s")
    layers = [{"weights": pack(w.T), "bias": [round(float(b), 4) for b in bias]} for w, bias in zip(net.coefs_, net.intercepts_)]
    examples = [{"pixels": base64.b64encode((image * 255).astype(np.uint8).tobytes()).decode(), "digit": int(d), "says": int(net.predict(image.reshape(1, -1))[0])}
                for image, d in zip(xtest[:60], ytest[:60])]
    with open("weights.json", "w") as f:
        json.dump({"layers": layers}, f)
    with open("examples.json", "w") as f:
        json.dump(examples, f)
    wrong = np.flatnonzero(net.predict(xtest.reshape(-1, 784)) != ytest)
    print(f"{len(wrong)} of 10,000 wrong, for example number {', '.join(map(str, wrong[:5]))}")


if __name__ == "__main__":
    main()
