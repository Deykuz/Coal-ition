"""Gorev 9 - Master veri seti: komur (temel) + teshis + hava (+ komur payi, geldiginde).

Calistirma (herhangi bir klasörden):
    python3 "yiğit_ali_part1/scripts/09_master_birlestirme.py"                      # komur payi olmadan (master v1)
    python3 "yiğit_ali_part1/scripts/09_master_birlestirme.py" --pay "DSA101 Project/01_temiz/komur_payi_nuts2_yil.csv"
    python3 "yiğit_ali_part1/scripts/09_master_birlestirme.py" --pay "DSA101 Project/01_temiz/komur_payi_ulke_yil.csv"   # B plani

Kurallar (ekip notu): anahtarlar NUTS_ID (metin) + Year (tam sayi); komur tablosu temel, satir sayisi degismez;
ulke kodlari Eurostat bicimi (UK, EL); dosyalarin uzerine yazilmaz (--cikti ile yeni ad verilir).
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
ap.add_argument('--komur', default=P + 'komur_nuts2_yil_v2.csv')
ap.add_argument('--teshis', default='yiğit_ali_part1/01_temiz/teshis_nuts2_yil_v3.csv')
ap.add_argument('--hava', default=P + 'hava_master_sutunlari_v3.csv')  # 10.12.2026: Diğdem'in son sürümü; hava_nuts2_yil.csv eski, kullanılmaz
ap.add_argument('--altgrup', default='yiğit_ali_part1/01_temiz/teshis_altgrup_nuts2_yil_v2.csv', help='astım/KOAH/zatürre alt grupları (08c + 08d); "" verilirse eklenmez')
ap.add_argument('--pay', default=None, help='komur_payi_nuts2_yil.csv (A plani) veya komur_payi_ulke_yil.csv (B plani)')
ap.add_argument('--cikti', default='yiğit_ali_part1/02_master/')
a = ap.parse_args()

def oku(yol, ad):
    df = pd.read_csv(yol, dtype={'NUTS_ID': str, 'nuts_id': str, 'Country': str}, encoding='utf-8-sig')
    df = df.rename(columns={'nuts_id': 'NUTS_ID', 'year': 'Year'})  # hava v3 küçük harfli anahtar kullanıyor
    df['Year'] = df['Year'].astype(int)
    for c in ('NUTS_ID', 'Country'):
        if c in df:
            df[c] = df[c].str.strip().str.replace(r'^GB', 'UK', regex=True).str.replace(r'^GR', 'EL', regex=True)
    df = df[df['Year'].between(2013, 2021)]
    anahtar = ['NUTS_ID', 'Year'] if 'NUTS_ID' in df else ['Country', 'Year']
    tekrar = df.duplicated(anahtar).sum()
    print(f'[{ad}] {len(df)} satir, {df[anahtar[0]].nunique()} {anahtar[0]}, tekrar: {tekrar}')
    if tekrar:
        sys.exit(f'HATA: {ad} tablosunda {anahtar} tekrari var')
    return df, anahtar

komur, _ = oku(a.komur, 'komur')
temel_n = len(komur)
kodlar = set(komur['NUTS_ID'])

def ekle(master, df, ad, anahtar, onek=None):
    if onek:  # cakisan sutun adlarini onle
        df = df.rename(columns={c: f'{onek}_{c}' for c in df.columns if c not in anahtar})
    if anahtar[0] == 'NUTS_ID':
        disarida = sorted(set(df['NUTS_ID']) - kodlar)
        if disarida:
            n = df['NUTS_ID'].isin(disarida).sum()
            print(f'  [{ad}] komur verisinde olmayan {len(disarida)} kod, {n} satir dusuyor: {disarida}')
    m = master.merge(df, on=anahtar, how='left', validate='one_to_one' if anahtar[0] == 'NUTS_ID' else 'many_to_one')
    assert len(m) == temel_n, f'{ad} eklenince satir sayisi degisti'
    return m

master = komur.copy()
master.insert(2, 'Country', master['NUTS_ID'].str[:2])

teshis, k = oku(a.teshis, 'teshis')
teshis = teshis.rename(columns={'Source': 'Resp_source', 'Geo_basis': 'Resp_geo_basis', 'Flag': 'Resp_flag'})
master = ekle(master, teshis, 'teshis', k)

hava, k = oku(a.hava, 'hava')
master = ekle(master, hava, 'hava', k)

if a.altgrup:  # 10.12.2026: alt gruplar; alternatif kaynaklı satırlar aynı sütunda, kaynak ve tanım bayrağıyla (ekip kararı: en az iş)
    alt, k = oku(a.altgrup, 'altgrup')
    alt = alt.drop(columns=['Population'])
    master = ekle(master, alt, 'altgrup', k)

# 10.12.2026 ekip kararı: CY 2021 kapsam kırılması (özel hastaneler eklendi) için gösterge; satır çıkarılmaz
master['Coverage_break'] = ((master['NUTS_ID'] == 'CY00') & (master['Year'] == 2021)).astype(int)

if a.pay:
    pay, k = oku(a.pay, 'komur_payi')
    master = ekle(master, pay, 'komur_payi', k)
    surum = 'v2'
else:
    print('[komur_payi] verilmedi; master komur payi olmadan uretiliyor')
    surum = 'v1'

os.makedirs(a.cikti, exist_ok=True)
ad = {'v1': 'master_nuts2_yil.csv', 'v2': 'master_nuts2_yil_v2.csv'}[surum]
if a.altgrup and surum == 'v1': ad = 'master_nuts2_yil_v1_1.csv'  # v1 + alt gruplar + Coverage_break
out = os.path.join(a.cikti, ad)
if os.path.exists(out):
    sys.exit(f'HATA: {out} zaten var; ekip kurali geregi uzerine yazilmiyor. --cikti ile baska klasor ver ya da eskisini tasi.')
master.to_csv(out, index=False)

# Eksik deger raporu: Column x Country x Year
veri = [c for c in master.columns if c not in ('NUTS_ID', 'Year', 'Country')]
uzun = master.melt(id_vars=['NUTS_ID', 'Year', 'Country'], value_vars=veri, var_name='Column')
rap = (uzun.assign(eksik=uzun['value'].isna())
       .groupby(['Column', 'Country', 'Year'], sort=False)['eksik'].agg(N='size', N_missing='sum').reset_index())
rap['Pct_missing'] = (rap['N_missing'] / rap['N'] * 100).round(1)
rap_out = out.replace('master_nuts2_yil', 'eksik_deger_raporu')
rap.to_csv(rap_out, index=False)

print(f'\nMaster: {out}  ({len(master)} satir, {master.shape[1]} sutun)')
print(f'Eksik raporu: {rap_out}')
ozet = master[veri].isna().mean().mul(100).round(1)
print('\nSutun bazinda eksik %:\n' + ozet.to_string())
tam = master[['Resp_rate_100k', 'conc_so2', 'conc_pm25']].notna().all(axis=1)
print(f'\nOran + SO2 + PM2.5 tam: {tam.sum()} bolge-yil, {master.loc[tam, "NUTS_ID"].nunique()} bolge')
