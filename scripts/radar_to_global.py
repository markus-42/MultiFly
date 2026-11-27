#!/usr/bin/env python3
"""Transform MultiFly radar detections from the sensor frame (scenes/<scene>/radar/NNNN_{left,right}.npy) to the
scene frame. Reproduces exactly the scene-frame detections on which the labels were created (dataset v1 rule):

    p_scene = T_scene_ins(stamp) @ T_ins_lidar @ T_lidar_radar @ p_radar

  * stamp          = radar scan time of that sensor, radar/timestamps.csv (left_stamp_ns / right_stamp_ns),
                     about 50 ms after the LiDAR scan start; one pose per radar scan
  * T_scene_ins    = INS pose from ins/ins.csv interpolated at stamp between the neighbouring rows listed in
                     ins/pose_nodes.csv (position linear, orientation slerp), as for the LiDAR
  * T_ins_lidar    = calibration/tf_ins_lidar.json
  * T_lidar_radar  = calibration/tf_lidar_radar_left.json (ARS548, left) / tf_lidar_radar_right.json (right)

Usage:
    python3 radar_to_global.py <dataset_root>/scenes/scene_2_50m                  # all frames -> <scene>/radar_global/
    python3 radar_to_global.py <dataset_root>/scenes/scene_2_50m --frames 0 84 --out /tmp/out
    python3 radar_to_global.py <dataset_root>/scenes/scene_2_50m --verify REF_DIR # compare with REF_DIR/NNNN_{left,right}.npy

Output files have the same columns as radar/ with x, y, z in the scene frame. Requires numpy and pandas.
"""
import os
import sys
import json
import argparse

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lidar_to_global import Scene, poses_at  # noqa: E402

SIDES = ('left', 'right')


def radar_extrinsics(root):
    T = {}
    with open(os.path.join(root, 'calibration', 'tf_ins_lidar.json')) as f:
        T_ins_lidar = np.array(json.load(f)['matrix'], dtype=np.float64)
    for side in SIDES:
        with open(os.path.join(root, 'calibration', 'tf_lidar_radar_%s.json' % side)) as f:
            T[side] = T_ins_lidar @ np.array(json.load(f)['matrix'], dtype=np.float64)  # radar -> ins
    return T


def to_global(points, stamp_ns, sc, T_ins_radar):
    """points: (N, 12) sensor-frame detections. Returns a copy with x, y, z in the scene frame."""
    R_body, pos = poses_at(sc, np.array([float(int(stamp_ns) - sc.start)]))
    T = np.eye(4)
    T[:3, :3], T[:3, 3] = R_body[0], pos[0]
    T = T @ T_ins_radar
    out = points.copy()
    out[:, :3] = (points[:, :3].astype(np.float64) @ T[:3, :3].T + T[:3, 3]).astype(np.float32)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('scene_dir')
    ap.add_argument('--frames', type=int, nargs='*', help='frame ids (default: all)')
    ap.add_argument('--out', help='output folder (default: <scene_dir>/radar_global)')
    ap.add_argument('--verify', metavar='REF_DIR', help='compare with scene-frame detections REF_DIR/NNNN_{left,right}.npy instead of writing')
    args = ap.parse_args()

    sc = Scene(args.scene_dir)
    T = radar_extrinsics(sc.root)
    stamps = pd.read_csv(os.path.join(args.scene_dir, 'radar', 'timestamps.csv'), dtype='int64').set_index('frame_id')
    frames = args.frames if args.frames else list(stamps.index)
    out_dir = args.out or os.path.join(args.scene_dir, 'radar_global')
    if not args.verify:
        os.makedirs(out_dir, exist_ok=True)
    worst, n_pts, n_equal = 0.0, 0, 0
    for k, fid in enumerate(frames, 1):
        for side in SIDES:
            name = '%04d_%s.npy' % (fid, side)
            pts = np.load(os.path.join(args.scene_dir, 'radar', name))
            g = to_global(pts, stamps.loc[fid, '%s_stamp_ns' % side], sc, T[side])
            if args.verify:
                ref = np.load(os.path.join(args.verify, name))
                if not np.array_equal(g[:, 3:], ref[:, 3:]):
                    sys.exit('%s: detection order / attributes differ from the reference' % name)
                d = np.abs(g[:, :3].astype(np.float64) - ref[:, :3].astype(np.float64)).max(axis=1) if len(g) else np.zeros(0)
                worst = max(worst, float(d.max()) if len(d) else 0.0)
                n_pts += len(d)
                n_equal += int((d == 0).sum())
            else:
                np.save(os.path.join(out_dir, name), g)
        if k % 100 == 0 or k == len(frames):
            sys.stdout.write('\r%d / %d frames' % (k, len(frames)))
            sys.stdout.flush()
    print()
    if args.verify:
        print('max |difference| to reference: %.6f mm; bit-identical xyz: %.4f %% of %d detections'
              % (worst * 1e3, 100.0 * n_equal / max(n_pts, 1), n_pts))
    else:
        print('written to', out_dir)


if __name__ == '__main__':
    main()
