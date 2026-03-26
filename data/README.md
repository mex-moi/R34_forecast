# Data Layout

## `raw/`
- `jtwc/`: source JTWC best-track files
- `ibtracs/`: cross-check metadata
- `himawari/`: raw Himawari imagery or download manifests

Thread `1` real-data download and landing rules are frozen in
`docs/plans/t1_real_data_download_freeze.md`.

## `interim/`
- `storm_manifest/`: storm-level normalized tables
- `image_cube/`: cropped dual-scale image cubes
- `sample_index/`: trainable sequence-sample tables

## `processed/`
- optional split-ready exports for training or sharing

Keep source filenames unchanged in `raw/` whenever possible.
