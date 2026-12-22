#!/usr/bin/env python3
"""Embed the handbook of the `ragbench` lab with a real sentence-embedding model, so the page can compare it with word matching.

usage: python3 tools/models/embed_handbook.py      needs sentence-transformers; downloads all-MiniLM-L6-v2 (Apache-2.0) once

Writes src/packs/raglab.json.gz: the passages, the questions and one 384-number vector for each, as int8.
"""
import base64, gzip, json, os

import numpy as np
from sentence_transformers import SentenceTransformer

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NAME = 'sentence-transformers/all-MiniLM-L6-v2'
data = json.load(open(os.path.join(ROOT, 'data/raglab/handbook.json'), encoding='utf-8'))
model = SentenceTransformer(NAME, device='cpu')
passages = model.encode([title + '. ' + text for title, text in data['passages']], normalize_embeddings=True)
queries = model.encode([q['q'] for q in data['queries']], normalize_embeddings=True)
code = lambda a: base64.b64encode(np.clip(np.round(a / np.abs(a).max() * 127), -127, 127).astype(np.int8).tobytes()).decode()
data.update(model=NAME, dim=int(passages.shape[1]), passageVectors=code(passages), queryVectors=code(queries))
with open(os.path.join(ROOT, 'src/packs/raglab.json.gz'), 'wb') as f:
    f.write(gzip.compress(json.dumps(data, ensure_ascii=False, separators=(',', ':')).encode(), 9, mtime=0))
sims = queries @ passages.T
for q, row in zip(data['queries'], sims):
    order = np.argsort(-row)[:4]
    print(q['q'], '| gold', q['gold'], '|', [(int(i), round(float(row[i]), 2)) for i in order])
