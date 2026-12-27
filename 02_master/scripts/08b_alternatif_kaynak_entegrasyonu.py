"""Gorev 8b: teshis_nuts2_yil_v2.csv + alternatif kaynaklar -> teshis_nuts2_yil_v3.csv
Calistirma: python3 scripts/08b_alternatif_kaynak_entegrasyonu.py  (herhangi bir klasörden)
"""
import csv, collections

# 26.12.2026 (yol düzeltmesi): betik hangi klasörden çalıştırılırsa çalıştırılsın
# yollar yiğit_ali_part1 klasörüne göre okunur (bu dosyanın bir üstü).
# Başka bir yerdeki kopya için: COALITION_KOK=<Coalition klasörü> python3 <betik>
import os as _os
from pathlib import Path as _P
_KOK = (_P(_os.environ['COALITION_KOK']) / 'yiğit_ali_part1') if _os.environ.get('COALITION_KOK') else _P(__file__).resolve().parents[1]
_os.chdir(_KOK)

ALT = '00_ham/alternatif/'
rows = {}  # (NUTS_ID, Year) -> dict(Resp_discharges, Source, Geo_basis, Flag)

# 1) Mevcut v2 (Eurostat hlth_co_disch1t NUTS-2)
for r in csv.DictReader(open('01_temiz/teshis_nuts2_yil_v2.csv', encoding='utf8')):
    rows[(r['NUTS_ID'], int(r['Year']))] = dict(d=float(r['Resp_discharges']), src='eurostat_hlth_co_disch1t_nuts2', geo='hospital', flag='')

def add(key, d, src, geo, flag=''):
    if key in rows:
        raise ValueError(f'cakisan anahtar: {key}')
    rows[key] = dict(d=d, src=src, geo=geo, flag=flag)

# 2) Tek bolgeli ulkeler (Eurostat hlth_co_disch1 ulke satiri = NUTS-2)
for r in csv.DictReader(open(ALT + 'eurostat_disch1_tek_bolge.csv', encoding='utf8')):
    add((r['NUTS_ID'], int(r['year'])), float(r['Resp_discharges']), 'eurostat_hlth_co_disch1_national_single_region', 'hospital', r['flag'])

# 3) Norvec SSB 10261: fylke -> NUTS 2021 (ulke toplamiyla birebir tutuyor)
NO = {'NO02': ['04', '05', '34'], 'NO06': ['16', '17', '50'], 'NO07': ['18', '19', '20', '54', '55', '56'],
      'NO08': ['01', '02', '03', '06', '30', '31', '32', '33'], 'NO09': ['07', '08', '09', '10', '38', '39', '40', '42'],
      'NO0A': ['11', '12', '14', '15', '46']}
ssb = {(r['region_code'], int(r['year'])): int(r['in_patient_stays_J']) for r in csv.DictReader(open(ALT + 'ssb_10261_J_2013_2021.csv', encoding='utf8'))}
for y in range(2013, 2022):
    s = 0
    for g, codes in NO.items():
        v = sum(ssb.get((c, y), 0) for c in codes); s += v
        add((g, y), v, 'ssb_10261', 'residence_probable')
    assert s == ssb[('0', y)], f'NO toplam tutmuyor {y}'

# 4) Danimarka 2017-2018: DST IND01 (LPR2, ikamet) x bolgeye ozgu Eurostat/DST orani (2013-16 ortalamasi)
dst = {(r['NUTS_ID'], int(r['year'])): int(r['admissions_X42']) for r in csv.DictReader(open(ALT + 'dst_ind01_indl01_X42.csv'))}
for g in ['DK01', 'DK02', 'DK03', 'DK04', 'DK05']:
    ratio = sum(rows[(g, y)]['d'] / dst[(g, y)] for y in range(2013, 2017)) / 4
    for y in (2017, 2018):
        add((g, y), round(dst[(g, y)] * ratio), 'dst_ind01_scaled', 'residence', f'scaled_ratio_{ratio:.3f}')
# 2019-2021 (LPR3) bilerek eklenmedi: LPR2->LPR3 kirilmasi, kalibrasyon yili yok.

# 5) Slovakya 2013-2017: NCZI kraj (hastane yeri), Eurostat ulusal toplamina olceklendi
KR = {'SK01': ['BL'], 'SK02': ['TA', 'TC', 'NI'], 'SK03': ['ZI', 'BC'], 'SK04': ['PV', 'KI']}
eu_sk = {2014: 77386, 2015: 78469, 2016: 77281, 2017: 78320}  # hlth_co_disch1, SK, J
for r in csv.DictReader(open(ALT + 'nczi_X_kraj_2013_2017.csv')):
    y = int(r['year']); f = eu_sk.get(y, eu_sk[2014]) / int(r['SR'])
    for g, ks in KR.items():
        add((g, y), round(sum(int(r[k]) for k in ks) * f), 'nczi_pdf_scaled', 'hospital',
            f'scaled_to_eurostat_national_{f:.3f}' + ('_ratio2014' if y == 2013 else ''))

# Nufus + oran + t+1
P = {(r['geo'], int(r['year'])): float(r['population']) for r in csv.DictReader(open('00_ham/nufus/nufus_eurostat_ham.csv', encoding='utf8'))}
rate = {}
for k, v in rows.items():
    p = P.get(k); v['p'] = p; v['rate'] = v['d'] / p * 1e5 if p else None; rate[k] = v['rate']
fmt = lambda x: '' if x is None else (f'{x:.2f}' if isinstance(x, float) else x)
cols = ['NUTS_ID', 'Year', 'Resp_discharges', 'Population', 'Resp_rate_100k', 'Resp_rate_100k_t1', 'Source', 'Geo_basis', 'Flag']
with open('01_temiz/teshis_nuts2_yil_v3.csv', 'w', newline='', encoding='utf8') as fh:
    w = csv.writer(fh); w.writerow(cols)
    for (g, y), v in sorted(rows.items()):
        w.writerow([g, y, int(v['d']), int(v['p']) if v['p'] else '', fmt(v['rate']), fmt(rate.get((g, y + 1))), v['src'], v['geo'], v['flag']])

# Rapor
print('satir', len(rows), 'bolge', len({k[0] for k in rows}))
print('kaynak', collections.Counter(v['src'] for v in rows.values()))
print('nufus eksik', [k for k, v in rows.items() if v['p'] is None])
coal = {(r['NUTS_ID'], int(r['Year'])) for r in csv.DictReader(open('../What büşra did/coal_by_nuts2_2013_2021 (1).csv', encoding='utf-8-sig'))}
have = {k for k, v in rows.items() if v['rate'] is not None}
print('komur paneli kapsam', len(coal & have), '/', len(coal))
