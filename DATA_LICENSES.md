# Data licences and attribution

The derived tables in this repository (`02_master/master_nuts2_yil_v1_5.csv`, `03_model/stable_station_check.csv`) combine and transform the sources below. Raw files are not included.

- **Global Energy Monitor, Global Coal Plant Tracker, July 2026 release.** Distributed under a Creative Commons Attribution 4.0 International License. Recommended citation: "Global Energy Monitor, Global Coal Plant Tracker, July 2026 release." We aggregated unit capacities to NUTS-2 regions and years.
- **EMEP/CEIP 2026 gridded emissions (0.1° × 0.1°, GNFR sectors), Centre on Emission Inventories and Projections, Vienna.** CC BY 4.0. We summed grid cells into NUTS-2 regions by area share. Accessed 15 and 17 December 2026.
- **Crippa, M. et al. (2026): EDGAR v8.1 Global Air Pollutant Emissions. European Commission, Joint Research Centre [Dataset]. doi:10.2905/JRC.E1ZGQER.** European Commission reuse notice. Used only for a consistency check of the coal share.
- **European Environment Agency, Air Quality download service, verified E1a data 2013–2021.** CC BY 4.0. We filtered station-years (≥75% valid days) and averaged stations within NUTS-2 regions. Accessed 4–5 November and 10 December 2026.
- **Eurostat** (hlth_co_disch1t, hlth_co_disch1, demo_r_d2jan, nama_10r_2gdp, demo_r_pjanind2, nrg_chddr2_a, hlth_rs_bdsrg, hlth_rs_bdsrg2). Reused under Commission Decision 2011/833/EU; source: Eurostat; data were modified (rates per 100,000, NUTS 2021 matching). Control variables accessed 11 December 2026.
- **Statistics Norway (SSB), StatBank table 10261.** CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Counties were matched to NUTS 2021 regions.
- **Source: Statistics Denmark, StatBank.dk/IND01 and INDL01.** Own calculations based on data from Statistics Denmark; free reuse with attribution. Rows for 2017–2018 are scaled by each region's mean Eurostat/DST ratio in 2013–2016.
- **NCZI (Slovakia), Štatistika hospitalizovaných v SR 2013–2017, tables T 2.5 and T 2.6**: no written licence found; only derived regional values are included, scaled to Eurostat national totals.
- **TAI (Estonia), table PH2**: used only for the COPD subgroup column (9 rows), which is not used in the paper. Licence not checked.
- **GISCO NUTS 2021 boundaries**: © EuroGeographics for the administrative boundaries. Non-commercial use; the boundary file is not redistributed.
