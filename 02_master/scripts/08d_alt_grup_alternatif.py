"""Alt grup (astım, KOAH, zatürre) taburcuları: alternatif kaynaklı bölgeler (NO, DK, tek bölgeli ülkeler).
Girdi : 00_ham/alternatif/ssb_10261_J_altgrup_2013_2021.csv (SSB 10261, 10.12.2026)
        00_ham/alternatif/dst_ind01_indl01_altgrup_2013_2021.csv (DST IND01+INDL01, 10.12.2026)
        00_ham/alternatif/eurostat_hlth_co_disch1_altgrup_2013_2021.csv (Eurostat ulusal, 10.12.2026)
        01_temiz/teshis_altgrup_nuts2_yil.csv (Eurostat NUTS-2, script 08c)
        00_ham/alternatif/tai_ph2_EE_J_altgrup_2013_2021.csv (TAI PH2, Estonya KOAH, 10.12.2026)
        00_ham/nufus/nufus_eurostat_ham.csv
Çıktı : 01_temiz/teshis_altgrup_nuts2_yil_v2.csv (Eurostat NUTS-2 + alternatif satırlar, kaynak ve tanım bayraklarıyla)
"""
import pandas as pd

# 26.12.2026 (yol düzeltmesi): betik hangi klasörden çalıştırılırsa çalıştırılsın
# yollar yiğit_ali_part1 klasörüne göre okunur (bu dosyanın bir üstü).
# Başka bir yerdeki kopya için: COALITION_KOK=<Coalition klasörü> python3 <betik>
import os as _os
from pathlib import Path as _P
_KOK = (_P(_os.environ['COALITION_KOK']) / 'yiğit_ali_part1') if _os.environ.get('COALITION_KOK') else _P(__file__).resolve().parents[1]
_os.chdir(_KOK)
ALT = '00_ham/alternatif/'
rows = []
def add(g, y, a, c, p, src, flag):
    rows.append(dict(NUTS_ID=g, Year=y, disch_asthma=a, disch_copd=c, disch_pneumonia=p, Source_altgrup=src, Flag_altgrup=flag))

# 1) Norveç: SSB 10261, fylke -> NUTS 2021 (08b ile aynı eşleme), 44 = astım, 45 = KOAH, 43 = zatürre + grip
NO = {'NO02': ['04', '05', '34'], 'NO06': ['16', '17', '50'], 'NO07': ['18', '19', '20', '54', '55', '56'],
      'NO08': ['01', '02', '03', '06', '30', '31', '32', '33'], 'NO09': ['07', '08', '09', '10', '38', '39', '40', '42'],
      'NO0A': ['11', '12', '14', '15', '46']}
s = pd.read_csv(ALT + 'ssb_10261_J_altgrup_2013_2021.csv', dtype=str)
s['v'] = pd.to_numeric(s['10261'], errors='coerce').fillna(0)
v = s.set_index(['Region', 'Diagnose3', 'Tid'])['v']
for y in range(2013, 2022):
    tot = {d: 0 for d in ['43', '44', '45']}
    for g, codes in NO.items():
        val = {d: sum(v.get((c, d, str(y)), 0) for c in codes) for d in tot}
        for d in tot: tot[d] += val[d]
        add(g, y, val['44'], val['45'], val['43'], 'ssb_10261',
            'pneumonia_incl_influenza' + ('|break_2015_daycases' if y == 2015 else ''))
    for d in tot:
        assert tot[d] == v[('0', d, str(y))], f'NO toplam tutmuyor {d} {y}'

# 2) Danimarka: DST D30 (zatürre) yatış sayısı, Eurostat taburcusundan ~1,4 kat yüksek.
#    08b'deki J yöntemiyle aynı: 2017-2018 bölgeye özgü Eurostat/DST oranıyla (2013-16 ortalaması) ölçeklenir.
#    2019-2021 (LPR3) eklenmez: kırılma, kalibrasyon yılı yok. Astım ve KOAH ayrı yok (045 birleşik) -> NA.
DKR = {'Region Hovedstaden': 'DK01', 'Region Sjælland': 'DK02', 'Region Syddanmark': 'DK03',
       'Region Midtjylland': 'DK04', 'Region Nordjylland': 'DK05'}
d = pd.read_csv(ALT + 'dst_ind01_indl01_altgrup_2013_2021.csv', sep=';')
d = d[d.DIAGNOSE == 'Pneumonia']
dkv = {(DKR[r['OMRÅDE']], int(r.TID)): int(r.INDHOLD) for _, r in d[d['OMRÅDE'].isin(DKR)].iterrows()}
_b = pd.read_csv('01_temiz/teshis_altgrup_nuts2_yil.csv').set_index(['NUTS_ID', 'Year'])['disch_pneumonia']
for g in DKR.values():
    ratio = sum(_b[(g, y)] / dkv[(g, y)] for y in range(2013, 2017)) / 4
    for y in (2017, 2018):
        add(g, y, None, None, round(dkv[(g, y)] * ratio), 'dst_ind01_scaled',
            f'scaled_ratio_{ratio:.3f}|asthma_copd_not_available')
dk_nat = pd.to_numeric(d[d['OMRÅDE'] == 'All Denmark'].set_index('TID')['INDHOLD'], errors='coerce')

# 3) Tek bölgeli ülkeler: Eurostat hlth_co_disch1 ulusal = NUTS-2
e = pd.read_csv(ALT + 'eurostat_hlth_co_disch1_altgrup_2013_2021.csv')
ew = e.pivot_table(index=['geo', 'year'], columns='icd10', values='value', aggfunc='first')
SINGLE = {'EE': 'EE00', 'LV': 'LV00', 'CY': 'CY00', 'MT': 'MT00', 'LU': 'LU00', 'IS': 'IS00', 'LI': 'LI00', 'ME': 'ME00'}
for c, g in SINGLE.items():
    for y in range(2013, 2022):
        if (c, y) not in ew.index: continue
        r = ew.loc[(c, y)]
        f = []
        if c == 'CY' and y == 2021: f.append('break_2021_private_hospitals')
        if c == 'LI': f.append('very_small_counts')
        add(g, y, r.get('J45_J46'), r.get('J40-J44_J47'), r.get('J12-J18'), 'eurostat_hlth_co_disch1_national', '|'.join(f))

# 4) Estonya KOAH: Eurostat'ta yok -> TAI PH2 (J40 + J41-J42 + J44 + J47; J43 amfizem tabloda yok).
#    TAI toplamları Eurostat'tan ~%1 yüksek (J, zatürre, astım karşılaştırması; 10.12.2026).
t = pd.read_csv(ALT + 'tai_ph2_EE_J_altgrup_2013_2021.csv', na_values='..')
t = t[t['Type of care'] == 'Type of care total']
tw = t.pivot_table(index='Year', columns='Diagnosis (ICD-10)', values='Number of discharges All age groups')
tw.columns = [c.strip('.').split('(')[-1].rstrip(')') for c in tw.columns]
ee_copd = tw[['J40', 'J41-J42', 'J44', 'J47']].sum(axis=1)
for r in rows:
    if r['NUTS_ID'] == 'EE00' and pd.isna(r['disch_copd']):
        r['disch_copd'] = int(ee_copd[r['Year']])
        r['Flag_altgrup'] = (r['Flag_altgrup'] + '|' if r['Flag_altgrup'] else '') + 'copd_from_tai_ph2_excl_J43'
alt = pd.DataFrame(rows)
# Eurostat NUTS-2 satırları (08c)
base = pd.read_csv('01_temiz/teshis_altgrup_nuts2_yil.csv')
base = base[['NUTS_ID', 'Year', 'disch_asthma', 'disch_copd', 'disch_pneumonia']].assign(
    Source_altgrup='eurostat_hlth_co_disch1t_nuts2', Flag_altgrup='')
ov = set(zip(alt.NUTS_ID, alt.Year)) & set(zip(base.NUTS_ID, base.Year))
print('Eurostat NUTS-2 varken düşen alternatif satır', sorted(ov))  # Eurostat NUTS-2 önceliklidir
alt_all = alt.copy()
alt = alt[[k not in ov for k in zip(alt.NUTS_ID, alt.Year)]]
m = pd.concat([base, alt], ignore_index=True)
P = pd.read_csv('00_ham/nufus/nufus_eurostat_ham.csv').rename(columns={'geo': 'NUTS_ID', 'year': 'Year', 'population': 'Population'})
m = m.merge(P[['NUTS_ID', 'Year', 'Population']], on=['NUTS_ID', 'Year'], how='left')
for k in ['asthma', 'copd', 'pneumonia']:
    m[f'resp_rate_{k}'] = (m[f'disch_{k}'] / m.Population * 1e5).round(2)
assert not m.duplicated(['NUTS_ID', 'Year']).any()
m = m.sort_values(['NUTS_ID', 'Year'])
m.to_csv('01_temiz/teshis_altgrup_nuts2_yil_v2.csv', index=False)

print('satır', len(m), 'bölge', m.NUTS_ID.nunique())
print(m.groupby('Source_altgrup')[['disch_asthma', 'disch_copd', 'disch_pneumonia']].count())
print('nüfussuz', m[m.Population.isna()][['NUTS_ID', 'Year']].values.tolist())
# Kontroller
eno = ew.loc['NO']
print('NO SSB/Eurostat astım', (alt_all[alt_all.NUTS_ID.str.startswith('NO')].groupby('Year').disch_asthma.sum() / eno['J45_J46']).round(3).to_dict())
print('NO SSB/Eurostat KOAH', (alt_all[alt_all.NUTS_ID.str.startswith('NO')].groupby('Year').disch_copd.sum() / eno['J40-J44_J47']).round(3).to_dict())
print('DK Eurostat J12-J18 / DST D30', (ew.loc['DK']['J12-J18'] / dk_nat.reindex(ew.loc['DK'].index)).round(3).dropna().to_dict())
