#!/usr/bin/env python3
"""Train BitGPT, the small transformer that runs inside the `tinygpt` lab, on this book's own prose.

It is the same architecture as the large models (token + position embeddings, pre-norm blocks of masked multi-head
attention and an MLP, tied output weights), only small enough to download with the page and read with your own eyes.

usage: python3 tools/models/train_bitgpt.py [--steps 6000] [--out src/packs/bitgpt.bin.gz]

Needs numpy and torch (CPU is enough: about ten minutes on four cores). The page does not: the lab's JavaScript runs the
exported weights. Not part of the normal build or CI; run it by hand after a large change to the text and commit the pack.

The pack is a gzip of: a 4-byte little-endian length, that many bytes of JSON (shape, vocabulary, merges, loss history,
tensor table) and then the tensors as int8 with one float scale per row.
"""
import argparse, gzip, json, math, os, re, struct, sys, time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))


def prose():
    """Paragraphs and list items of every chapter, in order, without markup."""
    from build import assemble
    out = []

    def walk(blocks):
        for b in blocks:
            if b['t'] == 'p':
                out.append(b['text'])
            elif b['t'] in ('ul', 'ol'):
                out.extend(i['text'] for i in b['items'])
            if 'blocks' in b:
                walk(b['blocks'])
    chapters = []
    for c in assemble()['chapters']:
        out.clear()
        walk(c['blocks'])
        text = '\n'.join(out)
        text = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', text).replace('**', '').replace('`', '').replace('{{', '').replace('}}', '').replace('[[', '').replace(']]', '')
        for a, b in (('’', "'"), ('‘', "'"), ('“', '"'), ('”', '"'), ('–', '-'), ('—', '-'), ('\u00a0', ' '), ('…', '...'), ('→', '->')):
            text = text.replace(a, b)
        text = ''.join(ch for ch in text if ch == '\n' or 32 <= ord(ch) < 127)
        chapters.append(re.sub(r' +', ' ', text))
    return chapters


def words(text):
    return re.findall(r' ?[A-Za-z]+| ?[0-9]| ?[^A-Za-z0-9\s]|\s', text)


def train_bpe(text, size):
    """Byte-pair encoding: start from characters and repeatedly join the most frequent neighbouring pair."""
    from collections import Counter
    counts = Counter(words(text))
    vocab = sorted({ch for w in counts for ch in w})
    split = {w: list(w) for w in counts}
    merges = []
    while len(vocab) < size:
        pairs = Counter()
        for w, n in counts.items():
            s = split[w]
            for a, b in zip(s, s[1:]):
                pairs[a, b] += n
        (a, b), n = max(pairs.items(), key=lambda kv: (kv[1], kv[0]))
        merges.append([a, b])
        vocab.append(a + b)
        for w, s in split.items():
            i, new = 0, []
            while i < len(s):
                if i + 1 < len(s) and s[i] == a and s[i + 1] == b:
                    new.append(a + b); i += 2
                else:
                    new.append(s[i]); i += 1
            split[w] = new
    index = {t: i for i, t in enumerate(vocab)}
    return vocab, merges, {w: [index[t] for t in s] for w, s in split.items()}


class Block(nn.Module):
    def __init__(self, d, heads):
        super().__init__()
        self.heads = heads
        self.n1, self.n2 = nn.LayerNorm(d), nn.LayerNorm(d)
        self.qkv, self.proj = nn.Linear(d, 3 * d), nn.Linear(d, d)
        self.up, self.down = nn.Linear(d, 4 * d), nn.Linear(4 * d, d)
        self.drop = nn.Dropout(0.1)

    def forward(self, x):
        B, T, d = x.shape
        q, k, v = self.qkv(self.n1(x)).view(B, T, 3, self.heads, d // self.heads).permute(2, 0, 3, 1, 4)
        a = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        x = x + self.drop(self.proj(a.transpose(1, 2).reshape(B, T, d)))
        return x + self.drop(self.down(F.relu(self.up(self.n2(x)))))


class GPT(nn.Module):
    def __init__(self, vocab, d, layers, heads, context):
        super().__init__()
        self.tok, self.pos = nn.Embedding(vocab, d), nn.Embedding(context, d)
        self.blocks = nn.ModuleList(Block(d, heads) for _ in range(layers))
        self.norm = nn.LayerNorm(d)
        for name, p in self.named_parameters():
            if p.dim() > 1:
                nn.init.normal_(p, 0, 0.02 / (math.sqrt(2 * layers) if name.endswith(('proj.weight', 'down.weight')) else 1))

    def forward(self, idx, targets=None):
        x = self.tok(idx) + self.pos(torch.arange(idx.shape[1]))
        for b in self.blocks:
            x = b(x)
        logits = self.norm(x) @ self.tok.weight.T
        if targets is None:
            return logits
        return F.cross_entropy(logits.view(-1, logits.shape[-1]), targets.view(-1))


def pack(model, vocab, merges, shape, history, facts, path):
    tensors, body = [], b''
    for name, p in model.state_dict().items():
        a = p.numpy().astype(np.float32)
        a = a[None, :] if a.ndim == 1 else a
        scale = np.abs(a).max(axis=1, keepdims=True) / 127
        scale[scale == 0] = 1
        q = np.clip(np.round(a / scale), -127, 127).astype(np.int8)
        tensors.append({'name': name, 'shape': list(p.shape), 'at': len(body)})
        body += scale.astype('<f4').tobytes() + q.tobytes()
        body += b'\0' * (-len(body) % 4)
        p.copy_(torch.from_numpy((q * scale).reshape(p.shape)))
    head = json.dumps({**shape, 'vocab': vocab, 'merges': merges, 'history': history, **facts, 'tensors': tensors}, separators=(',', ':')).encode()
    head += b' ' * (-len(head) % 4)
    with open(path, 'wb') as f:
        f.write(gzip.compress(struct.pack('<I', len(head)) + head + body, 9, mtime=0))


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--steps', type=int, default=6000)
    a.add_argument('--out', default=os.path.join(ROOT, 'src/packs/bitgpt.bin.gz'))
    a.add_argument('--checkpoint', default='')
    args = a.parse_args()
    shape = {'d': 96, 'layers': 3, 'heads': 4, 'context': 128}
    torch.manual_seed(7)
    chapters = prose()
    held = [t for i, t in enumerate(chapters) if i % 12 == 5]
    seen = [t for i, t in enumerate(chapters) if i % 12 != 5]
    vocab, merges, table = train_bpe('\n'.join(chapters), 512)
    encode = lambda texts: torch.tensor([t for text in texts for w in words(text + '\n\n') for t in table[w]])
    train, val = encode(seen), encode(held)
    model = GPT(len(vocab), **shape)
    n = sum(p.numel() for p in model.parameters())
    print(f'{n:,} parameters, {len(train):,} training tokens, {len(val):,} held out', flush=True)
    opt = torch.optim.AdamW([{'params': [p for p in model.parameters() if p.dim() > 1], 'weight_decay': 0.05},
                             {'params': [p for p in model.parameters() if p.dim() < 2], 'weight_decay': 0.0}], lr=3e-3, betas=(0.9, 0.98))
    B, T, history, t0 = 32, shape['context'], [], time.time()

    @torch.no_grad()
    def measure(data):
        model.eval()
        g = torch.Generator().manual_seed(1)
        at = torch.randint(len(data) - T - 1, (128,), generator=g)
        loss = np.mean([model(torch.stack([data[i:i + T] for i in part]), torch.stack([data[i + 1:i + T + 1] for i in part])).item() for part in at.split(32)])
        model.train()
        return float(loss)

    @torch.no_grad()
    def write(n=48, seed=4):
        model.eval()
        g, ids = torch.Generator().manual_seed(seed), torch.tensor([table['The']])
        for _ in range(n):
            p = F.softmax(model(ids[:, -T:])[0, -1] / 0.7, -1)
            ids = torch.cat([ids, torch.multinomial(p, 1, generator=g)[None]], 1)
        model.train()
        return ''.join(vocab[i] for i in ids[0])
    samples, milestones = [], {0, 100, 400, 1500, args.steps}
    for step in range(args.steps + 1):
        if step in milestones:
            samples.append([step, write()])
        if step % max(1, args.steps // 24) == 0:
            history.append([step, round(measure(train), 3), round(measure(val), 3)])
            print(history[-1], f'{time.time() - t0:.0f} s', flush=True)
        for g in opt.param_groups:
            g['lr'] = 3e-3 * min(1, (step + 1) / 200) * (0.03 + 0.97 * 0.5 * (1 + math.cos(math.pi * step / args.steps)))
        at = torch.randint(len(train) - T - 1, (B,))
        loss = model(torch.stack([train[i:i + T] for i in at]), torch.stack([train[i + 1:i + T + 1] for i in at]))
        opt.zero_grad(set_to_none=True)
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
    model.eval()
    with torch.no_grad():
        before = measure(val)
        pack(model, vocab, merges, shape, history, {'parameters': n, 'trainTokens': len(train), 'valTokens': len(val), 'steps': args.steps, 'samples': samples, 'minutes': round((time.time() - t0) / 60, 1)}, args.out)
        print('held-out loss', round(before, 4), 'after int8', round(measure(val), 4), os.path.getsize(args.out) // 1024, 'KB')
        for step, text in samples:
            print(step, repr(text))


if __name__ == '__main__':
    main()
