"""Görev 9 (2 Aralık panosu): master'ı panodaki sütun adlarına çevirir ve Yiğit Ali'nin türettiği sütunları ekler.
Girdi : yiğit_ali_part1/02_master/master_nuts2_yil_v1_1.csv (script 09)
        DSA101 Project/00_ham/esleme/nuts_adaylar/nuts2_sinir_2021.geojson (bölge adları, GISCO NUTS 2021; Utku)
Çıktı : yiğit_ali_part1/02_master/master_nuts2_yil_v1_2.csv + eksik_deger_raporu_v1_2.csv
Geçici tanımlar (Utku/Büşra değiştirebilir):
  in_air_sample    = SO2, PM2.5 veya NO2'den en az birinde conc_ok = 1 (onaylı kirletici listesi)
  in_health_sample = resp_rate dolu
  first_closure_year = 2013-2021 içinde retired_mw > 0 olan ilk yıl (Büşra'nın değeri gelince onunla değişir;
                       2013 öncesi kapanışlar bu veride görünmez)
  event_time = year - first_closure_year (kapanışı olmayan bölgede boş)
  covid = 2020-2021 için 1
"""
import json, os, sys

# 26.12.2026 (yol düzeltmesi): betik hangi klasörden çalıştırılırsa çalıştırılsın
# yollar Coalition klasörüne göre okunur (bu dosyanın iki üstü; içinde yiğit_ali_part1/,
# 'DSA101 Project/' ve 'What büşra did/' var). Komut satırında verilen yollar da bu klasöre göredir.
# Başka bir yerdeki kopya için: COALITION_KOK=<Coalition klasörü> python3 <betik>
import os as _os
from pathlib import Path as _P
_KOK = _P(_os.environ['COALITION_KOK']) if _os.environ.get('COALITION_KOK') else _P(__file__).resolve().parents[2]
_os.chdir(_KOK)
import pandas as pd

GIRDI = 'yiğit_ali_part1/02_master/master_nuts2_yil_v1_1.csv'
CIKTI = 'yiğit_ali_part1/02_master/master_nuts2_yil_v1_2.csv'
if os.path.exists(CIKTI):
    sys.exit(f'HATA: {CIKTI} zaten var; üzerine yazılmıyor.')
m = pd.read_csv(GIRDI)
n0 = len(m)

ad = {'NUTS_ID': 'nuts_id', 'Year': 'year', 'Country': 'country',
      'Operating_MW': 'coal_mw', 'Retired_MW': 'retired_mw', 'Cumulative_Retired_MW': 'retired_mw_cum',
      'Resp_rate_100k': 'resp_rate', 'Resp_rate_100k_t1': 'resp_rate_next',
      'Resp_discharges': 'discharges', 'Population': 'population',
      'Resp_source': 'resp_source', 'Resp_geo_basis': 'resp_geo_basis', 'Resp_flag': 'resp_flag',
      'Source_altgrup': 'altgrup_source', 'Flag_altgrup': 'altgrup_flag', 'Coverage_break': 'coverage_break'}
m = m.rename(columns=ad)

# Bölge adı: GISCO NUTS 2021 (LEVL_CODE 2)
g = json.load(open('DSA101 Project/00_ham/esleme/nuts_adaylar/nuts2_sinir_2021.geojson', encoding='utf-8'))
adlar = {f['properties']['NUTS_ID']: f['properties'].get('NAME_LATN') or f['properties'].get('NUTS_NAME') for f in g['features']}
m.insert(3, 'region_name', m['nuts_id'].map(adlar))

# Türetilen sütunlar
ok = m[['conc_ok_so2', 'conc_ok_pm25', 'conc_ok_no2']].fillna(0)
m['in_air_sample'] = (ok == 1).any(axis=1).astype(int)
m['in_health_sample'] = m['resp_rate'].notna().astype(int)
ilk = m[m['retired_mw'] > 0].groupby('nuts_id')['year'].min()
m['first_closure_year'] = m['nuts_id'].map(ilk).astype('Int64')
m['event_time'] = (m['year'] - m['first_closure_year']).astype('Int64')
m['covid'] = m['year'].isin([2020, 2021]).astype(int)

# Panodaki sıraya yakın düzen
on = ['nuts_id', 'year', 'country', 'region_name', 'in_air_sample', 'in_health_sample',
      'coal_mw', 'retired_mw', 'retired_mw_cum', 'first_closure_year', 'event_time']
saglik = ['resp_rate', 'resp_rate_next', 'resp_rate_asthma', 'resp_rate_copd', 'resp_rate_pneumonia',
          'discharges', 'population', 'disch_asthma', 'disch_copd', 'disch_pneumonia']
hava = [c for c in m.columns if c.startswith(('conc_', 'n_stations_'))]
son = ['covid', 'coverage_break', 'resp_source', 'resp_geo_basis', 'resp_flag', 'altgrup_source', 'altgrup_flag']
sira = on + saglik + hava + son
assert set(sira) == set(m.columns), set(m.columns) ^ set(sira)
m = m[sira]
assert len(m) == n0 and not m.duplicated(['nuts_id', 'year']).any()
m.to_csv(CIKTI, index=False)

veri = [c for c in m.columns if c not in ('nuts_id', 'year', 'country')]
uzun = m.melt(id_vars=['nuts_id', 'year', 'country'], value_vars=veri, var_name='column')
rap = (uzun.assign(eksik=uzun['value'].isna()).groupby(['column', 'country', 'year'], sort=False)['eksik']
       .agg(n='size', n_missing='sum').reset_index())
rap['pct_missing'] = (rap['n_missing'] / rap['n'] * 100).round(1)
rap.to_csv(CIKTI.replace('master_nuts2_yil', 'eksik_deger_raporu'), index=False)

print(f'{CIKTI}: {len(m)} satır, {m.shape[1]} sütun')
print('region_name boş:', m['region_name'].isna().sum(), sorted(m.loc[m.region_name.isna(), 'nuts_id'].unique()))
print('in_air_sample=1:', m.in_air_sample.sum(), 'bölge-yıl,', m.loc[m.in_air_sample == 1, 'nuts_id'].nunique(), 'bölge')
print('in_health_sample=1:', m.in_health_sample.sum(), 'bölge-yıl,', m.loc[m.in_health_sample == 1, 'nuts_id'].nunique(), 'bölge')
print('ikisi birden:', ((m.in_air_sample == 1) & (m.in_health_sample == 1)).sum())
print('kapanışı olan bölge:', ilk.size, '; ilk kapanış yılı dağılımı:', ilk.value_counts().sort_index().to_dict())
