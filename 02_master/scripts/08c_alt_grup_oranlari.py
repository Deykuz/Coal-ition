"""Görev 3 / 8: Eurostat hlth_co_disch1t alt grup (astım, KOAH, zatürre) taburcu oranları, NUTS-2, 2013-2021.
Girdi : 00_ham/saglik/hlth_co_disch1t_J_altgruplar_NUTS2_2013_2021.csv (Eurostat API, 10.12.2026)
        01_temiz/fr_kod_donusum.csv, 01_temiz/teshis_nuts2_yil_v3.csv (Population paydası)
Çıktı : 01_temiz/teshis_altgrup_nuts2_yil.csv
Not   : Alt gruplar yalnızca Eurostat NUTS-2 satırlarında var (alternatif kaynaklı NO, DK, SK, tek bölgeli ülkeler hariç).
"""
import pandas as pd

# 26.12.2026 (yol düzeltmesi): betik hangi klasörden çalıştırılırsa çalıştırılsın
# yollar yiğit_ali_part1 klasörüne göre okunur (bu dosyanın bir üstü).
# Başka bir yerdeki kopya için: COALITION_KOK=<Coalition klasörü> python3 <betik>
import os as _os
from pathlib import Path as _P
_KOK = (_P(_os.environ['COALITION_KOK']) / 'yiğit_ali_part1') if _os.environ.get('COALITION_KOK') else _P(__file__).resolve().parents[1]
_os.chdir(_KOK)
s = pd.read_csv('00_ham/saglik/hlth_co_disch1t_J_altgruplar_NUTS2_2013_2021.csv')
fr = pd.read_csv('01_temiz/fr_kod_donusum.csv')
s['NUTS_ID'] = s.geo.map(dict(zip(fr.Old_NUTS_ID, fr.New_NUTS_ID))).fillna(s.geo)
w = s.pivot_table(index=['NUTS_ID', 'year'], columns='icd10', values='value', aggfunc='sum').reset_index()
w = w.rename(columns={'year': 'Year', 'J': 'disch_J', 'J45_J46': 'disch_asthma',
                      'J40-J44_J47': 'disch_copd', 'J12-J18': 'disch_pneumonia'})
v3 = pd.read_csv('01_temiz/teshis_nuts2_yil_v3.csv')
m = w.merge(v3[['NUTS_ID', 'Year', 'Resp_discharges', 'Population']], on=['NUTS_ID', 'Year'], how='left')
assert (m.dropna(subset=['Resp_discharges']).eval('disch_J == Resp_discharges')).all(), 'J toplamı v3 ile tutmuyor'
assert not m.duplicated(['NUTS_ID', 'Year']).any()
for k in ['asthma', 'copd', 'pneumonia']:
    m[f'resp_rate_{k}'] = (m[f'disch_{k}'] / m.Population * 1e5).round(2)
m = m.drop(columns='Resp_discharges').sort_values(['NUTS_ID', 'Year'])
m.to_csv('01_temiz/teshis_altgrup_nuts2_yil.csv', index=False)
print(len(m), 'satır;', m.NUTS_ID.nunique(), 'bölge; nüfussuz', m.Population.isna().sum())
print(m[['resp_rate_asthma', 'resp_rate_copd', 'resp_rate_pneumonia']].describe().round(1))
