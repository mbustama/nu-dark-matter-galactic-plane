"""Reads the data of the figures, in the folder data/ of the package.

load(name) returns the objects that the figure module of the same name draws, exactly as the paper's code made them:
numpy arrays, pandas tables, tuples and dictionaries.  In the files, these are written as JSON with a few markers:
{"__array__": [...], "shape": [...], "dtype": ...}, {"__table__": {"columns", "dtypes", "index", "data"}},
{"__tuple__": [...]}, {"__dict__": [[key, value], ...]} for dictionaries whose keys are not strings, and
{"__namespace__": {...}} for an object with attributes.  NaN and infinities are written as the strings "NaN",
"Infinity" and "-Infinity".
"""
import json
import types
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / 'data'
_SPECIAL = {'NaN': float('nan'), 'Infinity': float('inf'), '-Infinity': float('-inf')}


def _num(v):
    return _SPECIAL.get(v, v) if isinstance(v, str) else v


def decode(o):
    if isinstance(o, list):
        return [decode(v) for v in o]
    if not isinstance(o, dict):
        return o
    if '__array__' in o:
        dtype = np.dtype(o['dtype'])
        vals = [_num(v) for v in o['__array__']] if dtype.kind in 'fc' else o['__array__']
        return np.array(vals, dtype=dtype).reshape(o['shape'])
    if '__table__' in o:
        t = o['__table__']
        cols = {}
        for c, dt in zip(t['columns'], t['dtypes']):
            vals = [decode(v) for v in t['data'][c]]
            if dt.startswith(('float', 'int', 'bool')):
                vals = np.array([_num(v) for v in vals], dtype=dt)
            cols[c] = vals
        return pd.DataFrame(cols, columns=t['columns'], index=t['index'])
    if '__tuple__' in o:
        return tuple(decode(v) for v in o['__tuple__'])
    if '__dict__' in o:
        return {decode(k): decode(v) for k, v in o['__dict__']}
    if '__namespace__' in o:
        return types.SimpleNamespace(**{k: decode(v) for k, v in o['__namespace__'].items()})
    return {k: decode(v) for k, v in o.items()}


def load(name):
    """The objects of one figure, from data/figures/<name>.json, as a dictionary {name: object}."""
    d = json.load(open(DATA / 'figures' / f'{name}.json'))
    return {k: decode(v['value']) for k, v in d['objects'].items()}


def limits():
    """data/limits.json, as written (plain JSON)."""
    return json.load(open(DATA / 'limits.json'))
