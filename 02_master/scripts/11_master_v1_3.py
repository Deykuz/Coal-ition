"""Görev 9: master v1.3 = v1.2 + kömür kapasitesi v3 + Büşra'nın Sütun A'sı + Utku'nun kontrol değişkenleri.
Girdi : yiğit_ali_part1/02_master/master_nuts2_yil_v1_2.csv (script 10)
        DSA101 Project/01_temiz/komur_nuts2_yil_v3.csv (Büşra, 11.12.2026; v2'den farkı FI1B/FI1C)
        DSA101 Project/01_temiz/kaynaklar_A_nuts2_yil.csv (Büşra, 13.12.2026; yalnızca 6 sütun alınır)
        DSA101 Project/01_temiz/kontrol_degiskenleri_nuts2_yil_v3.csv (Utku, 11.12.2026)
Kurallar (13.12.2026): nuts_id + year ile birleştir; ES70 ve FRY1-FRY5'in 54 satırı A'da boş kalır (0 yazılmaz);
yardımcı tablo (kaynaklar_A_yardimci_nuts2_yil.csv) master'a girmez.
Hava: Diğdem'in v4'ü (13.12.2026 kararı: CO kirletici listesinde; v4 v3'ten yalnızca CO sütunlarında farklı).
Sütun B: Büşra'nın sektör dosyası gelince emisB_<sektör>_<kirletici> ve shareB_<sektör>_<kirletici> sütunlarının
hepsi aynı anahtarla eklenecek (--b ile); boş hücreler boş kalır.
"""
import argparse, os, sys

# 26.12.2026 (yol düzeltmesi): betik hangi klasörden çalıştırılırsa çalıştırılsın
# yollar Coalition klasörüne göre okunur (bu dosyanın iki üstü; içinde yiğit_ali_part1/,
# 'DSA101 Project/' ve 'What büşra did/' var). Komut satırında verilen yollar da bu klasöre göredir.
# Başka bir yerdeki kopya için: COALITION_KOK=<Coalition klasörü> python3 <betik>
import os as _os
from pathlib import Path as _P
_KOK = _P(_os.environ['COALITION_KOK']) if _os.environ.get('COALITION_KOK') else _P(__file__).resolve().parents[2]
_os.chdir(_KOK)
import pandas as pd

P = 'DSA101 Project/01_temiz/'
ap = argparse.ArgumentParser()
ap.add_argument('--master', default='yiğit_ali_part1/02_master/master_nuts2_yil_v1_2.csv')
ap.add_argument('--komur', default=P + 'komur_nuts2_yil_v3.csv')
ap.add_argument('--a', default=P + 'kaynaklar_A_nuts2_yil.csv')
ap.add_argument('--yeni', default=P + 'komur_yeni_kapasite_nuts2_yil.csv')
ap.add_argument('--hava', default=P + 'hava_master_sutunlari_v4.csv')
ap.add_argument('--kontrol', default=P + 'kontrol_degiskenleri_nuts2_yil_v3.csv')
ap.add_argument('--b', default=None, help="Büşra'nın Sütun B (sektör) dosyası")
ap.add_argument('--cikti', default='yiğit_ali_part1/02_master/master_nuts2_yil_v1_3.csv')
a = ap.parse_args()
if os.path.exists(a.cikti):
    sys.exit(f'HATA: {a.cikti} zaten var; üzerine yazılmıyor.')

K = ['nuts_id', 'year']
def oku(yol, ad):
    df = pd.read_csv(yol, encoding='utf-8-sig').rename(columns={'NUTS_ID': 'nuts_id', 'Year': 'year'})
    df['year'] = df['year'].astype(int)
    assert not df.duplicated(K).any(), f'{ad}: nuts_id × year tekrarı var'
    print(f'[{ad}] {len(df)} satır, {df.nuts_id.nunique()} bölge')
    return df

m = oku(a.master, 'master v1.2')
n0, kodlar = len(m), set(m.nuts_id)
def ekle(m, df, ad):
    disarida = sorted(set(df.nuts_id) - kodlar)
    if disarida: print(f'  [{ad}] master\'da olmayan kodlar düşüyor: {disarida}')
    cak = [c for c in df.columns if c in m.columns and c not in K]
    assert not cak, f'{ad}: çakışan sütun {cak}'
    m = m.merge(df, on=K, how='left', validate='one_to_one')
    assert len(m) == n0
    return m

# 1) Kömür kapasitesi v3: eski kömür sütunlarını değiştir, first_closure_year ve event_time yeniden hesapla
kv = oku(a.komur, 'kömür v3').rename(columns={'Operating_MW': 'coal_mw', 'Retired_MW': 'retired_mw',
                                               'Cumulative_Retired_MW': 'retired_mw_cum'})
eski = m[K + ['coal_mw', 'retired_mw', 'retired_mw_cum']]
m = m.drop(columns=['coal_mw', 'retired_mw', 'retired_mw_cum', 'first_closure_year', 'event_time'])
m = ekle(m, kv, 'kömür v3')
fark = eski.merge(kv, on=K, suffixes=('_v2', '_v3'))
for c in ['coal_mw', 'retired_mw', 'retired_mw_cum']:
    d = fark[(fark[c + '_v2'] - fark[c + '_v3']).abs() > 0.01]
    print(f'  {c}: v2→v3 değişen {len(d)} satır {sorted(d.nuts_id.unique())}')
ilk = m[m['retired_mw'] > 0].groupby('nuts_id')['year'].min()
m['first_closure_year'] = m['nuts_id'].map(ilk).astype('Int64')
m['event_time'] = (m['year'] - m['first_closure_year']).astype('Int64')

# 1b) Hava v4: v1.2'deki hava sütunlarını (v3) çıkar, v4'ü ekle
hv = oku(a.hava, 'hava v4')
hsut = [c for c in hv.columns if c not in K]
eski_h = m[K + [c for c in hsut if c in m.columns]]
m = m.drop(columns=[c for c in hsut if c in m.columns])
m = ekle(m, hv, 'hava v4')
hf = eski_h.merge(hv, on=K, how='left', suffixes=('_v3', '_v4'))
deg = {c: int(((hf[c + '_v3'].fillna(-9) - hf[c + '_v4'].fillna(-9)).abs() > 1e-9).sum()) for c in hsut if c + '_v3' in hf}
print('  hava v3→v4 değişen hücre:', {k: v for k, v in deg.items() if v})
# 13.12.2026 düzeltmeleri:
#  - hava verisi olmayan satırlarda n_stations_* ve conc_ok_* = 0 (istasyon yok, eşik geçilmedi); conc_* boş kalır
#  - in_air_sample = hava dosyasında herhangi bir kirleticide (SO2, PM2.5, PM10, NO2, CO) conc_ok = 1
sayac = [c for c in m.columns if c.startswith(('n_stations_', 'conc_ok_'))]
havasiz = ~pd.Series(list(zip(m.nuts_id, m.year))).isin(set(zip(hv.nuts_id, hv.year))).values
print(f'  hava verisi olmayan satır: {havasiz.sum()}; {len(sayac)} sayaç sütunu 0 yapıldı')
m[sayac] = m[sayac].fillna(0).astype(int)
m['in_air_sample'] = (m[[c for c in m.columns if c.startswith('conc_ok_')]] == 1).any(axis=1).astype(int)
print(f'  in_air_sample = 1: {m.in_air_sample.sum()} (hava satırı {(~havasiz).sum()})')

# Yeni kapasite (Büşra): added_mw, added_mw_cum
m = ekle(m, oku(a.yeni, 'yeni kapasite'), 'yeni kapasite')

# health_scaled: sağlık değeri başka bir toplama ölçeklenerek elde edildiyse 1 (SK 2013-2017 NCZI, DK 2017-2018 DST), diğer tüm satırlar 0
m['health_scaled'] = m['resp_source'].isin(['nczi_pdf_scaled', 'dst_ind01_scaled']).astype(int)
print(f'  health_scaled = 1: {m.health_scaled.sum()} satır')

# 2) Sütun A: yalnızca 6 sütun
A_SUT = ['emis_total_so2', 'emis_coal_so2', 'shareA_coal_so2', 'emis_total_pm25', 'emis_coal_pm25', 'shareA_coal_pm25']
A = oku(a.a, 'kaynaklar A')[K + A_SUT]
m = ekle(m, A, 'kaynaklar A')
bos = m[m[A_SUT].isna().all(axis=1)]
print(f'  A tamamen boş: {len(bos)} satır {sorted(bos.nuts_id.unique())}')
assert set(bos.nuts_id) == {'ES70', 'FRY1', 'FRY2', 'FRY3', 'FRY4', 'FRY5'} and len(bos) == 54

# 3) Kontrol değişkenleri (Utku)
kt = oku(a.kontrol, 'kontrol v3')
m = ekle(m, kt, 'kontrol v3')

# 4) Sütun B (geldiğinde)
if a.b:
    B = oku(a.b, 'kaynaklar B')
    bs = [c for c in B.columns if c.startswith(('emisB_', 'shareB_'))]
    m = ekle(m, B[K + bs], 'kaynaklar B')
    print(f'  B: {len(bs)} sütun eklendi')

# Sütun sırası: anahtar + örneklem + kömür + A + B + sağlık + hava + kontrol + bayraklar
on = ['nuts_id', 'year', 'country', 'region_name', 'in_air_sample', 'in_health_sample',
      'coal_mw', 'retired_mw', 'retired_mw_cum', 'added_mw', 'added_mw_cum', 'first_closure_year', 'event_time']
B_sut = [c for c in m.columns if c.startswith(('emisB_', 'shareB_'))]
kontrol = [c for c in kt.columns if c not in K]
son = ['covid', 'coverage_break', 'health_scaled', 'resp_source', 'resp_geo_basis', 'resp_flag', 'altgrup_source', 'altgrup_flag']
orta = [c for c in m.columns if c not in on + A_SUT + B_sut + kontrol + son]
m = m[on + A_SUT + B_sut + orta + kontrol + son]
assert len(m) == n0 and not m.duplicated(K).any()
m.to_csv(a.cikti, index=False)

veri = [c for c in m.columns if c not in ('nuts_id', 'year', 'country')]
uzun = m.melt(id_vars=['nuts_id', 'year', 'country'], value_vars=veri, var_name='column')
rap = (uzun.assign(eksik=uzun['value'].isna()).groupby(['column', 'country', 'year'], sort=False)['eksik']
       .agg(n='size', n_missing='sum').reset_index())
rap['pct_missing'] = (rap['n_missing'] / rap['n'] * 100).round(1)
rap.to_csv(a.cikti.replace('master_nuts2_yil', 'eksik_deger_raporu'), index=False)

print(f'\n{a.cikti}: {len(m)} satır, {m.shape[1]} sütun')
print('kapanışı olan bölge:', ilk.size)
print('eksik %:', m[A_SUT + kontrol[:7]].isna().mean().mul(100).round(1).to_dict())
