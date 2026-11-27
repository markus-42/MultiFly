# Dataset Notes

## Overall Attributes

* **17,272 synchronized samples** from four suburban scenes, each flown at 30 m and 50 m above ground (8 flights,
  see [Directory Structure](directory_structure.md#dataset-splits)).
* Every sample has one RGB image, one thermal image, one LiDAR scan (forward 90° sector), one scan per radar, the INS
  pose, and a camera pose from the photogrammetric reconstruction.
* Frame-wise semantic labels for **15 classes in all four modalities**.
* In total the release contains 932.6 M LiDAR points and 5.14 M radar detections (all points of the published scans;
  points without a semantic label carry class 0, invalid radar detections class 16).

<p align="center">
  <img src="../assets/sample.png" alt="A MultiFly sample" width="760"><br>
  <em>One MultiFly sample: RGB, thermal, LiDAR and radar data (top) and their semantic labels (bottom), with the class colours.</em>
</p>

## Semantic Classes

| Id | Class | Colour (RGB) | | Id | Class | Colour (RGB) |
|---:|---|---|---|---:|---|---|
| 0 | unlabeled (ignored) | 0, 0, 0 | | 9 | vehicle | 0, 128, 128 |
| 1 | road | 128, 0, 128 | | 10 | water | 0, 0, 255 |
| 2 | walkway | 204, 163, 72 | | 11 | building | 255, 0, 0 |
| 3 | dirt | 128, 0, 0 | | 12 | roof | 64, 160, 120 |
| 4 | gravel | 192, 192, 192 | | 13 | parking_lot | 128, 64, 128 |
| 5 | grass | 0, 255, 0 | | 14 | constructions | 240, 120, 120 |
| 6 | vegetation | 112, 148, 32 | | 15 | truck | 128, 128, 64 |
| 7 | tree | 64, 64, 0 | | 16 | radar_invalid (radar only, ignored) | 255, 0, 255 |
| 8 | ground_obstacles | 255, 255, 0 | | | | |

The same table is in `classes.xml`. Classes 1-15 are the semantic classes; 0 and 16 should be ignored in training and
evaluation.

## How the Labels Were Created

Only 115 RGB images were annotated manually. The labels were propagated through scene-level 3D reconstructions to all RGB and thermal images and to every LiDAR point and radar detection. No thermal image, LiDAR
point or radar detection was annotated manually. See the paper for more details.

## Frame IDs and Timing

**Frame IDs.** In every flight the samples are numbered `0000...N-1` (4 digits). The same id refers to the same sample
in every folder (ID `0042` for example: `rgb/images/0042.png`, `thermal/labels/0042.png`, `lidar/0042.npy`, `radar/0042_left.npy`, the row
`frame_id = 42` in `ins/ins.csv`, `recon_poses.csv`, `lidar/timestamps.csv`, ...).

IDs are unique within a flight.

**Timestamps** (all in [ns], UNIX epoch, UTC, common PTP time base):

| Quantity | Where | Meaning |
|---|---|---|
| Frame / LiDAR | `lidar/timestamps.csv` (`scan_stamp_ns`) | start of the LiDAR rotation of that frame |
| LiDAR point | `t` column of `lidar/NNNN.npy` | time of the point's measurement after the scan start (37.5-62.6 ms for the published sector) |
| RGB image | - | taken ~50 ms after the LiDAR scan start (measured: median +49.4...+50.1 ms per flight), when the LiDAR sweep is centred in the camera field of view |
| Thermal image | - | taken ~53 ms after the LiDAR scan start |
| Radar | `radar/timestamps.csv` (`left_stamp_ns`, `right_stamp_ns`) | scan time of each radar, ~50 ms after the LiDAR scan start |
| INS | `ins/ins.csv` (`timestamp_ns`) | 100 Hz; the row carrying a `frame_id` is the INS row at the frame's LiDAR scan start (within +/- 0.5 ms in almost all frames) |

## Coordinate Frames

| Frame | Description |
|---|---|
| **scene** | Local Cartesian frame of a flight: axes = UTM zone 32N grid axes (x = East, y = North, z = up), origin = the UTM coordinates of `ins/nav_sat_ref.json` (latitude, longitude, ellipsoidal altitude). Units: metres. |
| `oxts_link` | INS body frame (pose in `ins/ins.csv`) |
| `lidar` | Ouster OS1-128 sensor frame (frame of `lidar/NNNN.npy`); the root of the calibration tree |
| `radar_left`, `radar_right` | ARS 548 sensor frames (x along the boresight) |
| `rgb`, `thermal` | camera frames, OpenCV convention (x right, y down, z forward / optical axis) |

The transforms between the sensor frames are described in
[File Description: Calibration](file_description.md#calibration-calibration).

## Poses

* **INS pose** (`ins/ins.csv`): orientation (`qw...qz`) and position (`pos_x...pos_z`) of `oxts_link` in the scene frame,
  i.e. `p_scene = R(q) @ p_oxts_link + pos`.
* **Camera poses** (`recon_poses.csv`): 
  - Poses of the RGB and thermal camera in the scene coordinate frame (from 3D reconstruction, which uses INS positions as GNSS priors; see paper)
  - `rgb_x, rgb_y, rgb_z` is the camera centre
  - `rgb_q*` the camera-to-scene rotation (OpenCV camera axes): `p_scene = R(q) @ p_rgb + c`
  - The thermal pose is the RGB pose combined with `tf_rgb_thermal`. These poses were used to transfer the labels and to render the image labels. For projecting LiDAR/radar into the images they are more accurate than INS pose + extrinsics.

## Sensor Frame to Scene Frame

`scripts/lidar_to_global.py` and `scripts/radar_to_global.py` convert the sensor-frame scans into the scene frame (usage:
[main README](../README.md#4-scripts)). Their output is (up to float32 rounding) exactly the scene-frame clouds that were used for label propagation during data generation.

Transformation rules:

* **LiDAR:** `p_scene = T_scene_ins(τ) @ T_ins_lidar @ p_lidar` with `τ = scan_stamp_ns + t_column`; one pose per column of
  the destaggered scan.
* **Radar:** `p_scene = T_scene_ins(τ) @ T_ins_lidar @ T_lidar_radar @ p_radar` with τ = that radar's scan time; one pose
  per radar scan.
* `T_scene_ins(τ)` is interpolated between the neighbouring INS rows listed in `ins/pose_nodes.csv` (position linear,
  orientation slerp).

