#!/usr/bin/env python3
"""Transform MultiFly LiDAR point clouds from the sensor frame (scenes/<scene>/lidar/NNNN.npy) to the scene frame.

This reproduces exactly the scene-frame clouds on which the labels were created (dataset v1), using the same rule
that created them:

    p_scene = T_scene_ins(tau) @ T_ins_lidar @ p_lidar,     tau = scan_stamp_ns + t_column

  * T_ins_lidar  = calibration/tf_ins_lidar.json
  * scan_stamp_ns: lidar/timestamps.csv (Ouster scan start of the frame)
  * T_scene_ins  = INS pose from ins/ins.csv, interpolated at tau between the two neighbouring rows listed in
                   ins/pose_nodes.csv (the 10 Hz INS odometry used in v1): position linear, orientation slerp.
  * t_column     = per-point field: time (ns after scan start) of the first beam (row 0) of the point's column in the
                   destaggered Ouster scan. Points of one column share one pose.

Known v1 limitation: in the destaggered scan the beams of one column were not all fired at t_column (up to 2.35 ms
apart), and in the first 24 columns of the sector row 0 was not measured, so t_column = 0 there (pose at scan start,
~38 ms early). Those points (~2-3 % per frame) are displaced by typically ~0.15 m (up to a few metres in fast turns)
in the scene-frame clouds. The labels were made on those clouds, so this script keeps the rule to match them. Each point's own
measurement time is the field `t`.

Usage:
    python3 lidar_to_global.py <dataset_root>/scenes/scene_2_50m                  # all frames -> <scene>/lidar_global/
    python3 lidar_to_global.py <dataset_root>/scenes/scene_2_50m --frames 0 84 --out /tmp/out
    python3 lidar_to_global.py <dataset_root>/scenes/scene_2_50m --verify REF_DIR # compare with REF_DIR/NNNN.npy, write nothing

Output files have the same columns as lidar/ with x, y, z in the scene frame (UTM 32N axes, origin ins/nav_sat_ref.json).
Requires numpy and pandas.
"""
import os
import sys
import json
import argparse

import numpy as np
import pandas as pd


class Scene:
    def __init__(self, scene_dir):
        root = os.path.dirname(os.path.dirname(os.path.abspath(scene_dir)))
        with open(os.path.join(root, 'calibration', 'tf_ins_lidar.json')) as f:
            self.T_ins_lidar = np.array(json.load(f)['matrix'], dtype=np.float64)
        self.scan_stamp = pd.read_csv(os.path.join(scene_dir, 'lidar', 'timestamps.csv'),
                                      dtype='int64').set_index('frame_id')['scan_stamp_ns']
        self.root = root
        nodes = pd.read_csv(os.path.join(scene_dir, 'ins', 'pose_nodes.csv'), dtype='int64')['timestamp_ns'].to_numpy()
        ins = pd.read_csv(os.path.join(scene_dir, 'ins', 'ins.csv'), dtype={'timestamp_ns': 'int64'},
                          usecols=['timestamp_ns', 'qw', 'qx', 'qy', 'qz', 'pos_x', 'pos_y', 'pos_z'])
        ins = ins.set_index('timestamp_ns').loc[nodes]
        self.start = int(nodes[0])
        self.node_t = (nodes - self.start).astype(np.float64)
        self.node_pos = ins[['pos_x', 'pos_y', 'pos_z']].to_numpy(np.float64)
        self.node_quat = ins[['qx', 'qy', 'qz', 'qw']].to_numpy(np.float64)


def slerp(q1, q2, mu):
    dot = np.einsum('ij,ij->i', q1, q2)
    flip = dot < 0.0
    q2 = q2.copy()
    q2[flip] = -q2[flip]
    dot[flip] = -dot[flip]
    dot = np.clip(dot, -1.0, 1.0)
    linear = dot > 0.9995
    th0 = np.arccos(np.where(linear, 0.0, dot))
    th = th0 * mu
    s = np.where(np.sin(th0) == 0, 1.0, np.sin(th0))
    s0 = np.cos(th) - dot * np.sin(th) / s
    s1 = np.sin(th) / s
    out = s0[:, None] * q1 + s1[:, None] * q2
    lerp = q1 + mu[:, None] * (q2 - q1)
    lerp /= np.linalg.norm(lerp, axis=1, keepdims=True)
    out[linear] = lerp[linear]
    return out


def quat_to_rot(q):
    x, y, z, w = q[:, 0], q[:, 1], q[:, 2], q[:, 3]
    R = np.empty((len(q), 3, 3))
    R[:, 0, 0] = 1 - 2 * (y * y + z * z); R[:, 0, 1] = 2 * (x * y - w * z);     R[:, 0, 2] = 2 * (x * z + w * y)
    R[:, 1, 0] = 2 * (x * y + w * z);     R[:, 1, 1] = 1 - 2 * (x * x + z * z); R[:, 1, 2] = 2 * (y * z - w * x)
    R[:, 2, 0] = 2 * (x * z - w * y);     R[:, 2, 1] = 2 * (y * z + w * x);     R[:, 2, 2] = 1 - 2 * (x * x + y * y)
    return R


def poses_at(sc, tau):
    """Interpolated INS poses (R (N,3,3), p (N,3)) at times tau (ns after sc.start, float64), v1 rule."""
    idx = np.clip(np.searchsorted(sc.node_t, tau, side='right'), 1, len(sc.node_t) - 1)
    i0, i1 = idx - 1, idx
    dt = sc.node_t[i1] - sc.node_t[i0]
    mu = np.clip((tau - sc.node_t[i0]) / np.where(dt == 0, 1.0, dt), 0.0, 1.0)
    if not np.all((tau >= sc.node_t[i0]) & (tau <= sc.node_t[i1])):
        raise ValueError('time outside the INS pose nodes')
    pos = sc.node_pos[i0] + mu[:, None] * (sc.node_pos[i1] - sc.node_pos[i0])
    return quat_to_rot(slerp(sc.node_quat[i0], sc.node_quat[i1], mu)), pos


def to_global(points, scan_stamp_ns, sc):
    """points: (N, 11) sensor-frame cloud (lidar/NNNN.npy). Returns a copy with x, y, z in the scene frame."""
    tau = float(int(scan_stamp_ns) - sc.start) + points[:, 10].astype(np.float64)
    R_body, pos = poses_at(sc, tau)
    R = R_body @ sc.T_ins_lidar[:3, :3]
    t = np.einsum('nij,j->ni', R_body, sc.T_ins_lidar[:3, 3]) + pos
    out = points.copy()
    out[:, :3] = (np.einsum('nij,nj->ni', R, points[:, :3].astype(np.float64)) + t).astype(np.float32)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('scene_dir')
    ap.add_argument('--frames', type=int, nargs='*', help='frame ids (default: all)')
    ap.add_argument('--out', help='output folder (default: <scene_dir>/lidar_global)')
    ap.add_argument('--verify', metavar='REF_DIR', help='compare with scene-frame clouds REF_DIR/NNNN.npy instead of writing')
    args = ap.parse_args()

    sc = Scene(args.scene_dir)
    frames = args.frames if args.frames else list(sc.scan_stamp.index)
    out_dir = args.out or os.path.join(args.scene_dir, 'lidar_global')
    if not args.verify:
        os.makedirs(out_dir, exist_ok=True)
    worst, n_pts, n_equal = 0.0, 0, 0
    for k, fid in enumerate(frames, 1):
        pts = np.load(os.path.join(args.scene_dir, 'lidar', '%04d.npy' % fid))
        g = to_global(pts, sc.scan_stamp.loc[fid], sc)
        if args.verify:
            ref = np.load(os.path.join(args.verify, '%04d.npy' % fid))
            if not np.array_equal(g[:, 3:10], ref[:, 3:10]):
                sys.exit('frame %d: point order / attributes differ from the reference' % fid)
            d = np.abs(g[:, :3].astype(np.float64) - ref[:, :3].astype(np.float64)).max(axis=1)
            worst = max(worst, float(d.max()) if len(d) else 0.0)
            n_pts += len(d)
            n_equal += int((d == 0).sum())
        else:
            np.save(os.path.join(out_dir, '%04d.npy' % fid), g)
        if k % 100 == 0 or k == len(frames):
            sys.stdout.write('\r%d / %d frames' % (k, len(frames)))
            sys.stdout.flush()
    print()
    if args.verify:
        print('max |difference| to reference: %.6f mm; bit-identical xyz: %.4f %% of %d points'
              % (worst * 1e3, 100.0 * n_equal / max(n_pts, 1), n_pts))
    else:
        print('written to', out_dir)


if __name__ == '__main__':
    main()
