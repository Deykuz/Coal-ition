# Coal-ition: coal plant closures, air pollution and respiratory discharges in Europe

DSA 101 final project. Team Coal-ition: Büşra Konyalı, Diğdem Erdoğdu, Yiğit Ali Ünverdi, Utku Zeyd Çınar.

**Question.** Did coal plant closures in European NUTS-2 regions (2013–2021) lower measured air pollution (SO₂, PM2.5, NO₂) and respiratory hospital discharges (ICD-10 J00–J99)?

**Answer.** Closures did not reduce measured regional SO₂ or PM2.5 by the amount implied by the removed emissions. For NO₂ and respiratory discharges the data cannot decide. See `paper/Coal-ition_Final_Paper.pdf`.

## Reproduce the paper's results

All model results (Tables III and IV) and all figures in the paper come from one notebook:
`03_model/Coal-ition_Model_Final.ipynb`. It reads only two files in this repository:

- `02_master/master_nuts2_yil_v1_5.csv` (3,006 region-years × 143 columns; SHA-256 starts with `10a7e6a7a4d2`)
- `03_model/stable_station_check.csv`

**In Google Colab**

1. File → Open notebook → GitHub, and open `03_model/Coal-ition_Model_Final.ipynb` from this repository.
2. Insert a cell at the top and run it, so that the data files are next to the notebook:
   ```
   !git clone https://github.com/Deykuz/Coal-ition.git
   %cd Coal-ition/03_model
   ```
3. Runtime → Run all (the clone cell must stay first).

**Locally:** `pip install pandas numpy scipy statsmodels matplotlib`, then run the notebook from the repository root or from `03_model/`. The notebook installs `csdid==0.4.5` itself.

The notebook finds the repository by looking for `02_master/master_nuts2_yil_v1_5.csv` next to it or one folder up, so it does not need Google Drive. Outputs are written to `03_model/cikti_ana_model/`, `03_model/cikti_duyarlilik/` and `03_model/makale_sekil_tablo/`. Bootstrap draws use the fixed seed 20261221 (999 iterations).

## Folder map

| Folder | Content | Author |
|---|---|---|
| `01_coal/` | GEM coal units → NUTS-2 (versions 1–4), CEIP grid → NUTS-2 sector emissions, national-total and EDGAR checks | Büşra Konyalı |
| `04_air/` | EEA stations → NUTS-2 annual means (air data v4); source regression and coal-share table | Diğdem Erdoğdu |
| `02_master/scripts/` | Eurostat discharges and population, national alternative sources, master table v1 → v1.5 (see its README) | Yiğit Ali Ünverdi |
| `03_model/` | Eurostat control variables; final model, power, ablation, 17 robustness checks, stable-station diagnosis, paper figures and tables | Utku Zeyd Çınar |
| `02_master/` | Final master table used by the model | team |
| `paper/` | Final paper (PDF) | team |

Table II is computed from the master table; the row counts in Table I come from the data notebooks.

The data notebooks in `01_coal/`, `04_air/` and `02_master/scripts/` document how the master table was built. They start from raw files that are not in this repository (see below), so they need those files and their paths set at the top (`BASE`, `PROJE` or `COALITION_KOK`). For the air notebook, point `BASE` to the folder with the station files and remove the Drive mount line.

## Raw data (not redistributed)

| Source | Licence | How to get it |
|---|---|---|
| Global Energy Monitor, Global Coal Plant Tracker, July 2026 | CC BY 4.0 | Request through the form on globalenergymonitor.org |
| EMEP/CEIP 2026 gridded emissions (0.1°) | CC BY 4.0 | Download the SOx, PM10, PM2.5 and NOx zip files (2013–2021) by hand from https://www.ceip.at/the-emep-grid/gridded-emissions and put them in the `ceip` folder (notebook 07 also tries to download SOx and PM2.5 itself) |
| EDGAR v8.1 air pollutants (consistency check only) | European Commission reuse notice | Downloaded by the code in `01_coal/` (NOx: notebook 06; SO₂ and PM2.5: notebook 07) |
| EEA air quality, verified E1a data | CC BY 4.0 | Downloaded by `04_air/06_air_quality_nuts2.ipynb` from the EEA download service |
| Eurostat (hlth_co_disch1t, hlth_co_disch1, demo_r_d2jan, nama_10r_2gdp, demo_r_pjanind2, nrg_chddr2_a, hlth_rs_bdsrg, hlth_rs_bdsrg2) | Eurostat reuse policy (Decision 2011/833/EU) | Control variables: downloaded by `03_model/kontrol_degiskenleri_eurostat_Final.ipynb`. Health and population tables: downloaded by hand from the Eurostat database |
| SSB (Norway), DST (Denmark), NCZI (Slovakia), TAI (Estonia, COPD subgroup only) | see `DATA_LICENSES.md` | National statistics websites |
| GISCO NUTS 2021 boundaries | Non-commercial use; © EuroGeographics | GISCO website; not redistributed here |

Derived region-year tables in this repository are shared with attribution; see `DATA_LICENSES.md`.

## AI tools

All members used Claude (Anthropic) for code, checks and source search; Google AI Studio (Gemini) was used for the first version of the coal mapping code. Modelling decisions were made by the team. Details are in the paper's Statements section.
