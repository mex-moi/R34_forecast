# T1 Phase 1 Real-Data Acquisition Inventory

Generated on: `
2026-03-26
`

## JTWC

- `source`: JTWC Best Track via NOAA EMC ATCF b-deck mirror
- `years_requested`: 
2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024
- `years_received`: 
2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024
- `acquired_on`: 
2026-03-26
- `landing_dir`: `data/raw/jtwc/`
- `filenames_count`: 
346
- `format`: `ATCF b-deck .dat`
- `completeness`: `
complete
`
- `notes`: 
Source listing: NOAA EMC ATCF deck index for Western Pacific b-deck files. ATCF b-deck format compatibility has now been verified by parser smoke and real-data manifest smoke. Attempted recovery for missing remote-listed files: 161 Local JTWC deck set matches the full 2016-2024 remote listing. The Phase 1 acquisition output is now manifest-ready and consumable by downstream threads.

## IBTrACS

- `source`: NOAA NCEI IBTrACS v04r01 Western Pacific CSV
- `years_requested`: 
2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024
- `years_received`: 
2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024
- `acquired_on`: 
2026-03-26
- `landing_dir`: `data/raw/ibtracs/`
- `filenames_count`: 1
- `format`: `csv`
- `completeness`: `
complete
`
- `notes`: Downloaded the official Western Pacific basin CSV and confirmed rows for 2016-2024 are present.
