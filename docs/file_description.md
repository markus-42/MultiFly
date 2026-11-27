# File Description

See [Directory Structure](directory_structure.md) for the exact location of every file. 

`NNNN` is the 4-digit frame
id of a sample.

## Calibration (`calibration/`)

- Each `calibration/tf_*.json` holds a 4x4 homogeneous matrix `T` together with its `source_frame` and `target_frame`,
with **`p_target = T @ p_source`** (meters)
- For example: `tf_ins_lidar.json`: `p_oxts_link = T @ p_lidar`
- Note that
`tf_rgb_thermal.json` maps rgb -> thermal, while the other files map into the frame named first. Chains:

```
p_oxts_link = T_ins_lidar @ p_lidar
p_lidar     = T_lidar_rgb @ p_rgb
p_thermal   = T_rgb_thermal @ p_rgb
p_lidar     = T_lidar_radar_left  @ p_radar_left
p_lidar     = T_lidar_radar_right @ p_radar_right
```

`camera_intrinsics.json` provides for `rgb` and `thermal`:
- The image size
- The 3x3 matrix `intrinsic_matrix`
- `distortion_coeffs` in the order **k1, k2, p1, p2, k3** (OpenCV / Brown model, not fisheye)
- The same intrinsics apply to all flights

The coordinate frames are defined in [Dataset Notes: Coordinate frames](dataset_notes.md#coordinate-frames).

Quaternions in this
dataset are always given as **w, x, y, z**.

## RGB (`rgb/`)

* `images/NNNN.png`: 2048x1536, 8-bit RGB.
* `labels/NNNN.png`: 2048x1536, 8-bit single channel, one class id per pixel (see
  [Semantic classes](dataset_notes.md#semantic-classes)).

## Thermal (`thermal/`)

* `images_raw/NNNN.png`: 1280x1024, 16-bit single channel, raw detector counts.
* `images_normalized/NNNN.png`: 1280x1024, 8-bit, normalized with **one clip range per flight** (0.5 / 99.5
  percentiles of that flight): `out = floor(clip((raw - lo) / (hi - lo), 0, 1) * 255)`.<br>
  The `hi`and `lo` values per scene are provided in the table below:

  | Flight | lo | hi |
  |---|---:|---:|
  | scene_1_30m | 6227 | 6893 | 
  | scene_1_50m | 6216 | 7276 | 
  | scene_2_30m | 6220 | 7652 |
  | scene_2_50m | 6117 | 6793 | 
  | scene_3_30m | 6350 | 7617 |
  | scene_3_50m | 6528 | 7880 |
  | scene_4_30m | 5787 | 7255 |
  | scene_4_50m | 5852 | 7344 |

* `labels/NNNN.png`: 1280x1024, 8-bit class ids.
* `rgb_frames_aligned/NNNN.png`, `rgb_labels_aligned/NNNN.png`: the RGB image and RGB label map warped into the thermal image grid (1280x1024) as described in the paper. Pixels outside the RGB field of view are zero / black.

## LiDAR (`lidar/`)

`NNNN.npy`: 
- float32 array of shape (N, 11)
- Columns as defined in `field_order.txt`
- Points are in the **LiDAR sensor frame**.
- Only the forward 90° sector of the 360° scan is included (columns 768-1279 of the 2048 columns)
- Only points with a valid return are included

  | Column | Unit | Description |
  |---|---|---|
  | `x_lidar, y_lidar, z_lidar` | m | point in the `lidar` frame |
  | `classification` | - | class id (0 = unlabeled) |
  | `intensity` | - | Ouster signal (photon counts) |
  | `t` | ns | measurement time of the point after the scan start (`lidar/timestamps.csv`) |
  | `reflectivity` | - | Ouster calibrated reflectivity |
  | `ring` | - | beam index 0-127 |
  | `ambient` | - | Ouster ambient (near-infrared) level |
  | `range` | **mm** | distance from the sensor |
  | `t_column` | ns | time used for the pose of this point in the scene-frame conversion (see [Sensor frame to scene frame](dataset_notes.md#sensor-frame-to-scene-frame)) |

`timestamps.csv`: `frame_id, scan_stamp_ns`, the start of the LiDAR rotation of every frame.

## Radar (`radar/`)

Note that MultiFly provides two radars, i.e., left and right.

`NNNN_left.npy` and `NNNN_right.npy`:
- float32 arrays of shape (M, 12)
- columns as defined in `field_order.txt`
- detections are in the respective **radar sensor frame**.

  | Column | Unit | Description |
  |---|---|---|
  | `x_radar, y_radar, z_radar` | m | detection position |
  | `classification` | - | class id (0 = unlabeled, **16 = radar_invalid**) |
  | `range_m` | m | range |
  | `azimuth_rad`, `elevation_rad` | rad | azimuth / elevation in the radar frame |
  | `range_rate_mps` | m/s | measured radial (Doppler) velocity |
  | `rcs` | dBsm | radar cross section |
  | `v_dopp_comp` | m/s | radial velocity compensated for the UAV's own motion |
  | `ground` | 0/1 | 1 = inlier of the RANSAC ground plane fitted to the whole flight's radar cloud |
  | `dbscan_inlier` | -1/0/1 | -1 = below the ground band (removed as ghost/multipath), 0 = DBSCAN noise, 1 = DBSCAN cluster inlier |

`classification = 16` (radar_invalid) marks exactly the detections with `dbscan_inlier ≠ 1`. These do not represent a semantic class and are ignored in all evaluations.

`timestamps.csv`: `frame_id, left_stamp_ns, right_stamp_ns`, the scan time of each radar for every frame.

## INS (`ins/`)

- `ins.csv` - the full 100 Hz INS stream of the flight. In other words, this includes signals from before, in between, and after the published samples:
  | Column | Unit | Description |
  |---|---|---|
  | `timestamp_ns` | ns | time of the INS row |
  | `frame_id` | - | set on the row of each published sample (its LiDAR scan start), empty otherwise |
  | `qw, qx, qy, qz` | - | orientation of `oxts_link` in the scene frame |
  | `gyro_x, gyro_y, gyro_z` | rad/s | angular rate, body frame |
  | `acc_x, acc_y, acc_z` | m/s² | specific force (gravity included), body frame |
  | `pos_x, pos_y, pos_z` | m | position of `oxts_link` in the scene frame |
  | `vel_x, vel_y, vel_z` | m/s | velocity in the `oxts_link` frame |
  | `pos_std_x, pos_std_y, pos_std_z` | m | 1σ position uncertainty reported by the INS (empty while the INS initialises) |
  | `gnss_status` | - | 2 = RTK fix, 0 = no RTK (latest 4 Hz GNSS status at or before the row) |

`nav_sat_ref.json`: the WGS84 reference point (`latitude`, `longitude`, `altitude`) of which UTM-32N coordinates are
  the origin of the scene frame.
  
`pose_nodes.csv`: the `timestamp_ns` of the INS rows (the 10 Hz INS odometry) between which the scene-frame point
  clouds were interpolated when the labels were created. It is used by `lidar_to_global.py` / `radar_to_global.py` to
  reproduce those clouds exactly (float32 rounding). Note that interpolating over all 100 Hz rows instead, would move points by centimetres up to ~0.3 m.

## Camera poses (`recon_poses.csv`)

`frame_id, rgb_x, rgb_y, rgb_z, rgb_qw, rgb_qx, rgb_qy, rgb_qz, thermal_x, ..., thermal_qz` - the RGB and thermal camera
pose of every sample in the scene frame, see [Dataset Notes: Poses](dataset_notes.md#poses).

## Splits (`splits/`)

**train** = scenes 1-3 (13,245 samples), **test** = scene 4 (4,027 samples), for all four modalities. All split
files list the same frames in the same order; paths are relative to the dataset root.

- `rgb_*.txt`: RGB images, one path per line.
- `thermal_*.txt`: the corresponding 8-bit thermal images, one path per line.
- `lidar_*.txt`: the LiDAR scans, one path per line.
- `radar_*.txt`: one frame per line with the left and the right radar scan, separated by a space. The radar benchmarks
  merge both scans of a frame into one point cloud; each scan is in its own sensor frame, so bring both into a common
  frame first (`tf_lidar_radar_left/right.json`, or `scripts/radar_to_global.py` for the scene frame).

The label maps of a sample have the same frame id as its images.

## Classes (`classes.xml`)

One `<class id="..." name="..." color="R,G,B"/>` element per class, the same table as in
[Dataset Notes: Semantic classes](dataset_notes.md#semantic-classes).
