#!/usr/bin/env python3
"""Compare joint/key raster agreement and original ground controls.

Optional dependencies: numpy, scipy, Pillow. Does not modify map geometry.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import sobel
from scipy.signal import fftconvolve
from georef_utils import apply_tf

ROOT = Path(__file__).resolve().parents[1]
PLANS = ROOT / 'public/site-plans'


def edges(name, size=None):
    im = Image.open(PLANS / (name + '.jpg')).convert('L')
    if size:
        im = im.resize(size, Image.Resampling.LANCZOS)
    a = np.asarray(im, dtype=float) / 255
    return np.hypot(sobel(a, 0), sobel(a, 1))


def matches(joint, target):
    for y in range(180, 1300, 85):
        for x in range(100, 950, 85):
            r, margin = 24, 18
            patch = joint[y-r:y+r, x-r:x+r]
            area = target[y-r-margin:y+r+margin, x-r-margin:x+r+margin]
            if patch.shape != (2*r, 2*r) or area.shape != (2*(r+margin),)*2:
                continue
            p = patch - patch.mean()
            if p.std() < .09:
                continue
            numerator = fftconvolve(area, p[::-1, ::-1], mode='valid')
            sums = fftconvolve(area, np.ones_like(p), mode='valid')
            sums2 = fftconvolve(area**2, np.ones_like(p), mode='valid')
            denom = np.sqrt(np.maximum(sums2 - sums**2/p.size, 1e-9)*np.sum(p*p))
            corr = numerator / denom
            yy, xx = np.unravel_index(np.argmax(corr), corr.shape)
            if corr[yy, xx] > .8:
                yield x*1883/1331, y*2048/1448, x+xx-margin, y+yy-margin


def rms(errors):
    return round(float(np.sqrt(np.mean(np.square(errors)))), 2)


def main():
    locked = json.loads((ROOT / 'data-src/digitised/tf_greenway_locked.json').read_text())
    keys = json.loads((ROOT / 'scripts/developer_plans_locked.json').read_text())['transforms']
    joint = edges('tilia_hopkins_greenway_view_joint', (1331, 1448))
    rows = []
    for name in ('tilia_greenway_view', 'hopkins_greenway_view'):
        for u, v, x, y in matches(joint, edges(name)):
            X, Z = apply_tf(keys[name], x, y)
            rows.append((u, v, X, Z))
    a = np.asarray(rows)
    u, v = a[:, :2].T
    train = ((u//180 + v//180).astype(int) % 3) != 0
    M = np.zeros((len(u)*2, 4))
    M[::2] = np.array([u, -v, np.ones(len(u)), np.zeros(len(u))]).T
    M[1::2] = np.array([v, u, np.zeros(len(u)), np.ones(len(u))]).T
    Y = a[:, 2:4].reshape(-1)
    keep = train.copy()
    for _ in range(5):
        k = np.repeat(keep, 2)
        p = np.linalg.lstsq(M[k], Y[k], rcond=None)[0]
        err = np.linalg.norm((M@p-Y).reshape(-1, 2), axis=1)
        keep = train & (err < max(.6, np.median(err[train])*2.5))
    candidate = dict(zip(('a','b','tx','ty'), map(float, p)))
    old = np.array([apply_tf(locked['jpg'], x, y) for x, y in zip(u, v)])
    old_err = np.linalg.norm(old-a[:, 2:4], axis=1)
    checks = {}
    for label, tf in [('original', locked['jpg']), ('candidate', candidate)]:
        errors = [np.linalg.norm(np.array(apply_tf(tf, *pixel))-world)
                  for pixel, world, _ in locked['check_gcps']]
        checks[label] = rms(errors)
    print(json.dumps({
        'matches': len(rows), 'trainingInliers': int(sum(keep)),
        'spatialHoldout': int(sum(~train)),
        'keyAgreementHoldoutRmseM': {'original': rms(old_err[~train]), 'candidate': rms(err[~train])},
        'groundControlHoldoutRmseM': checks,
        'candidateTransform': candidate,
        'decision': 'Retain original transform when ground-control error worsens.'
    }, indent=2))


if __name__ == '__main__':
    main()
