# Directory Structure

## Dataset Splits

MultiFly contains four scenes, each flown at 30 m and 50 m above ground. In our experiments, scenes 1-3 were used for training, while scene 4 was used for validation/test.

| Folder | Scene | Altitude | Samples | Split |
|---|---|---|---:|---|
| `scene_1_30m` | 1 | 30 m | 2,209 | train |
| `scene_1_50m` | 1 | 50 m | 2,903 | train |
| `scene_2_30m` | 2 | 30 m | 1,987 | train |
| `scene_2_50m` | 2 | 50 m | 2,166 | train |
| `scene_3_30m` | 3 | 30 m | 1,766 | train |
| `scene_3_50m` | 3 | 50 m | 2,214 | train |
| `scene_4_30m` | 4 | 30 m | 2,097 | val/test |
| `scene_4_50m` | 4 | 50 m | 1,930 | val/test |
| | | **Total** | **17,272** | (train: 13,245); (val/test: 4,027) |

The split files are described in [File Description: Splits](file_description.md#splits-splits).

## Dataset Structure

MultiFly has two levels: a few files at the dataset root that apply to all flights, and one self-contained folder per
flight under `scenes/`. Each flight folder is distributed as one archive, `scenes/scene_<1-4>_<30|50>m.zip`, which
unpacks to `scenes/scene_<1-4>_<30|50>m/` when unzipped in the dataset root.

<p align="center">
  <img src="../assets/layout_root.png" alt="Dataset root: README.md, LICENSE, classes.xml, calibration/, splits/, scripts/, assets/, scenes/" width="760"><br>
  <em>Dataset root. The scene data comes as one archive per flight.</em>
</p>

**Dataset root**

* `README.md`, `LICENSE`: the dataset card and the license text (CC BY-NC 4.0).
* `classes.xml`: id, name and colour of every class, see [Semantic classes](dataset_notes.md#semantic-classes).
* `calibration/`: camera intrinsics and extrinsic transforms, see [Calibration](file_description.md#calibration-calibration).
* `splits/`: train and test lists for each modality (RGB, thermal, LiDAR, radar), see
  [Splits](file_description.md#splits-splits).
* `scripts/`: `lidar_to_global.py` and `radar_to_global.py` convert the sensor-frame LiDAR and radar scans into the
  scene frame, see [Sensor frame to scene frame](dataset_notes.md#sensor-frame-to-scene-frame).
* `assets/`: the images of the dataset card.
* `scenes/`: one zip archive per flight.

<p align="center">
  <img src="../assets/layout_scene.png" alt="Contents of one scene archive: rgb/, thermal/, lidar/, radar/, ins/, recon_poses.csv" width="690"><br>
  <em>Contents of one scene archive. All files of a sample share the frame id NNNN.</em>
</p>

See [File Description](file_description.md) for the exact location of every file. 
