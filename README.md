<div align="center">

# MultiFly: A Real-World Multimodal Aerial Dataset with Annotation-Efficient Label Transfer and Cross-Modal Semantic Consistency

[![Project](https://img.shields.io/badge/Project-Page-blue.svg)](https://markus-42.github.io/multifly/)&nbsp;&nbsp;
[![arXiv](https://img.shields.io/badge/arXiv-Preprint-red.svg)](https://arxiv.org/abs/2610.10359)&nbsp;&nbsp;
[![MultiFly Dataset](https://img.shields.io/badge/HuggingFace-MultiFly%20Dataset-e58f00?logo=huggingface&logoColor=white&labelColor=555)](https://huggingface.co/datasets/Fraunhofer-IVI-Ingolstadt/MultiFly)

[Markus Gross](https://markus-42.github.io/)<sup>1,2,3,4,\*</sup>,&nbsp;
[Andreas Greiner](https://www.linkedin.com/in/andreas--greiner/)<sup>1,5,\*</sup>,&nbsp;
[Taehyoung Kim](https://www.linkedin.com/in/taehyoung-kim-935949140)<sup>1,\*</sup>,&nbsp;
[Sivasubiramaniam Subbiah](https://www.linkedin.com/in/sivasubiramaniam-subbiah-61a997217/)<sup>1</sup>,&nbsp;
[Tomaž Cotič](https://www.linkedin.com/in/toma%C5%BE-coti%C4%8D-080663333/)<sup>1</sup>,&nbsp;
[Conrad Christoph](https://www.linkedin.com/in/conrad-christoph-216255341/)<sup>1</sup>,&nbsp;
[Oussema Dhaouadi](https://ussaema.github.io/)<sup>2,3,4</sup>,&nbsp;
[Simon Zieher](https://www.linkedin.com/in/simon-zieher-86b314222/)<sup>1</sup>,&nbsp;
[Surya Kumar](https://www.linkedin.com/in/surya-kiran-v/)<sup>1</sup>,&nbsp;
[Gordon Elger](https://scholar.google.com/citations?user=klF8NzoAAAAJ&hl=en)<sup>5</sup>,&nbsp;
[Henri Meeß](https://www.linkedin.com/in/henri-meess/)<sup>1</sup>,&nbsp;
[Olaf Wysocki](https://scholar.google.com/citations?user=9xQhtFcAAAAJ&hl=en)<sup>4</sup>,&nbsp;
[Paul Spannaus](https://www.linkedin.com/in/paulspannaus/)<sup>1</sup>,&nbsp;
[Daniel Cremers](https://scholar.google.com/citations?user=cXQciMEAAAAJ&hl=en)<sup>2,3</sup>


<sup>1</sup> [Fraunhofer IVI](https://www.ivi.fraunhofer.de/en/research-fields/advanced-air-mobility/autonomous-flying.html)&nbsp;&nbsp;&nbsp;&nbsp;
<sup>2</sup>
[TU Munich](https://cvg.cit.tum.de/)&nbsp;&nbsp;&nbsp;&nbsp;
<sup>3</sup>
[MCML](https://mcml.ai/research/groups/cremers/)&nbsp;&nbsp;&nbsp;&nbsp;
<sup>4</sup>
[Uni Cambridge](https://cv4dt.github.io/)&nbsp;&nbsp;&nbsp;&nbsp;
<sup>5</sup>
[TH Ingolstadt](https://www.thi.de/en/research/institute-of-innovative-mobility-iimo/)&nbsp;&nbsp;&nbsp;&nbsp;


![Alt text](assets/MultiFly.png)

</div>




# News 🚀
- **[2026/11]:** Data and code released on [Hugging Face](https://huggingface.co/datasets/Fraunhofer-IVI-Ingolstadt/MultiFly) 🤗
- **[2026/10]:** [Project page](https://markus-42.github.io/multifly/) online
- **[2026/10]:** [Preprint](https://arxiv.org/abs/2610.10359) available on arXiv


# Table of Contents
1. [Abstract](#1-abstract)
2. [Download MultiFly Dataset](#2-download-multifly-dataset)
3. [MultiFly Dataset Documentation](#3-multifly-dataset-documentation)
4. [Scripts](#4-scripts)
5. [Other Datasets](#5-other-datasets)
6. [Citation](#6-citation)
7. [License and Commercial Use](#7-license-and-commercial-use)


# 1. Abstract

We introduce MultiFly, a real-world, low-altitude UAV dataset for semantic perception across RGB, thermal, LiDAR, and
radar modalities. MultiFly provides 17,272 synchronized samples from four suburban scenes with frame-wise annotations
for 15 semantic classes, together with calibration and GNSS-RTK/IMU measurements. To avoid costly and inconsistent
modality-specific annotation, we propagate labels from only 115 manually annotated RGB images through shared geometric
representations to all four modalities. This approach generates semantic labels for 17,157 additional RGB images,
17,272 thermal images, 840M LiDAR points, and 3.4M radar points. Transferred annotations achieve 89.93% average
agreement with held-out manual annotations, and 90.94% average semantic consistency across all six modality pairs. We
further establish semantic segmentation benchmarks for all four modalities, revealing distinct architectural behavior
for dense LiDAR and sparse radar data. Taken together, MultiFly provides a scalable foundation for multimodal aerial
perception and, to the best of our knowledge, the first public real-world low-altitude aerial benchmark that combines
consistent frame-wise semantic annotations for RGB, thermal, LiDAR, and radar.


# 2. Download MultiFly Dataset

The dataset is hosted on [Hugging Face](https://huggingface.co/datasets/Fraunhofer-IVI-Ingolstadt/MultiFly): the
calibration, splits, scripts and class list as plain files, and one zip archive per flight (about 173 GB in total,
191 GB unpacked).

### Prerequisites
- Python >= 3.9
- The Hugging Face CLI: `pip install -U huggingface_hub`

### Download
```bash
# whole dataset
hf download Fraunhofer-IVI-Ingolstadt/MultiFly --repo-type dataset --local-dir MultiFly

# or only certain flights
hf download Fraunhofer-IVI-Ingolstadt/MultiFly --repo-type dataset --local-dir MultiFly \
    --include "scenes/scene_4_*.zip" "calibration/*" "splits/*" "scripts/*" "classes.xml"
```

### Unpack
Run in the dataset root. Each archive unpacks to `scenes/scene_<1-4>_<30|50>m/`:
```bash
cd MultiFly
unzip -q 'scenes/*.zip'
```


# 3. MultiFly Dataset Documentation

MultiFly has 17,272 samples from four scenes flown at 30 m and 50 m (scenes 1-3 train, scene 4 test). Each sample
contains an RGB image, a thermal image, a LiDAR scan and two radar scans with semantic labels for 15 classes, plus INS
and camera poses.

For detailed documentation, check the following readme files in `docs/`:

- [Sensor Stack](docs/sensor_stack.md): sensors, synchronization, sensor rig and calibration overview
- [Directory Structure](docs/directory_structure.md): scenes and splits, dataset root and the contents of a scene archive
- [File Description](docs/file_description.md): formats of the calibration, image, LiDAR, radar, INS, pose and split files
- [Dataset Notes](docs/dataset_notes.md): semantic classes, label creation, frame ids and timing, coordinate frames and poses


# 4. Scripts

`scripts/lidar_to_global.py` and `scripts/radar_to_global.py` (available in both this repo and the HF dataset) convert the
sensor-frame scans of LiDAR/radar into their corresponding scene frame. This reproduces the aggregated point clouds that were used for semantic label propagation during data generation.

- Requires Python3, numpy, and pandas
- Scene folder as argument (`-h` for all options)

```bash
python3 scripts/lidar_to_global.py scenes/scene_2_50m                 # all frames -> scenes/scene_2_50m/lidar_global/
python3 scripts/lidar_to_global.py scenes/scene_2_50m --frames 0 84 --out /tmp/out
python3 scripts/radar_to_global.py scenes/scene_2_50m                 # -> scenes/scene_2_50m/radar_global/
```

The output files have the same columns with x, y, z in the scene frame. The functions `to_global(...)` in both scripts
can be imported to convert single frames in your own code. The transformation rules are described in
[Dataset Notes: Sensor frame to scene frame](docs/dataset_notes.md#sensor-frame-to-scene-frame).


# 5. Other Datasets
- **[OccuFly](https://markus-42.github.io/publications/2026/occufly/) [CVPR 2026 Oral]:** A real-world aerial RGB benchmark for semantic scene completion (i.e. 3D semantic voxel grids) and metric monocular depth estimation.
- **[SegFly](https://markus-42.github.io/publications/2026/segfly/) [ECCV 2026]:** Extends OccuFly with 2D semantic maps, additional RGB-thermal image pairs, and corresponding semantic labels.


# 6. Citation

If this repository or our work was helpful to you, we would appreciate citing our paper and giving the repository a
star ⭐

```bibtex
@article{gross2026multifly,
  title   = {MultiFly: A Real-World Multimodal Aerial Dataset with Annotation-Efficient Label Transfer
             and Cross-Modal Semantic Consistency},
  author  = {Gross, Markus and Greiner, Andreas and Kim, Taehyoung and Subbiah, Sivasubiramaniam and
             Coti{\v{c}}, Toma{\v{z}} and Christoph, Conrad and Dhaouadi, Oussema and Zieher, Simon and
             Kumar, Surya V. and Elger, Gordon and Mee{\ss}, Henri and Wysocki, Olaf and Spannaus, Paul and
             Cremers, Daniel},
  journal = {arXiv preprint arXiv:2610.10359},
  year    = {2026},
  url     = {https://arxiv.org/abs/2610.10359}
}
```


# 7. License and Commercial Use

MultiFly is licensed under the [Creative Commons Attribution-NonCommercial 4.0 International License
(CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/). The license covers all data, labels, calibration
files and scripts. See the [LICENSE](LICENSE) file for the full legal terms. For commercial use, please contact Dr.-Ing. Paul Spannaus (paul.spannaus@ivi.fraunhofer.de).



