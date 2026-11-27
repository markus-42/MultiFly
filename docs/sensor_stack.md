# Sensor Stack

## Sensors

| Sensor | Model | Data in this release | Rate |
|---|---|---|---|
| RGB camera | FLIR Blackfly S GigE BFS-PGE-31S4C-C, Tamron M112FM06 lens | 2048x1536 px, 8-bit RGB | 10 Hz |
| Thermal camera | IRCAM NIK III microbolometer | 1280x1024 px, 16-bit raw + 8-bit normalized | 20 Hz raw, 10 Hz selected |
| LiDAR | Ouster OS1-128 | 128 beams, forward 90° sector of each scan | 10 Hz |
| Radar | 2 x Continental ARS 548 RDI | detections (point clouds) | 10 Hz |
| GNSS-RTK / INS | OxTS xRED 3000, dual GNSS antenna | pose, velocity, IMU, position std, RTK status | 100 Hz |

## Synchronization

All sensors share a PTP time base with the INS as grandmaster. The LiDAR (10 Hz, 100 ms per rotation) triggers the RGB
camera so that the image is taken when the LiDAR sweep passes through the camera field of view; the thermal camera is
triggered by scheduled GigE Vision action commands; the radars run at the same 10 Hz with a compensated phase offset.

The resulting time offsets between the sensors of one sample are listed in
[Dataset Notes: Frame ids and timing](dataset_notes.md#frame-ids-and-timing).

## Sensor Rig

<p align="center">
  <img src="../assets/sensor_rig.jpg" alt="MultiFly sensor rig" width="640"><br>
  <em>Sensor rig (left) and sensor layout with axis conventions and network connections (right).</em>
</p>

## Calibration

The release contains the intrinsics of the RGB and the thermal camera and five extrinsic transforms that connect the
INS, the LiDAR, both cameras and both radars, with the LiDAR as the root of the calibration tree. The calibration is the
same for all flights. File formats and transform conventions:
[File Description: Calibration](file_description.md#calibration-calibration).
