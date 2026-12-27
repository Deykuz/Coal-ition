# Yiğit Ali – sağlık verisi ve master birleştirme kodları (Coal-ition, DSA 101)

## Ham veri

Ham veriler Eurostat'tan elle indirildi (hlth_co_disch1t ve demo_r_d2jan, 23.11.2026; alt gruplar 10.12.2026). Filtreler: icd10 = J (alt gruplar J12–J18, J45_J46, J40–J44_J47), sex = T, unit = NR, indic_he = INPAT, 2013–2021, yalnızca NUTS-2 kodları. Norveç (SSB 10261), Danimarka (DST IND01), Slovakya (NCZI) ve Estonya (TAI PH2) verileri de ilgili kurumların sitelerinden indirildi. Ham dosyalar `yiğit_ali_part1/00_ham/` klasöründe; kaynak, filtre ve tarih ayrıntıları `00_ham/*/kaynak_notu.md` dosyalarında. Kod bu ham dosyalardan başlar.

## Sıra ve çıktılar

| # | Betik | Ne yapar | Çıktı |
|---|---|---|---|
| 1 | `08b_alternatif_kaynak_entegrasyonu.py` | Eurostat NUTS-2 + tek bölgeli ülkeler, Norveç (SSB), Danimarka (DST), Slovakya (NCZI); oran ve t+1 | `01_temiz/teshis_nuts2_yil_v3.csv` |
| 2 | `08c_alt_grup_oranlari.py` | Alt grup oranları, Eurostat NUTS-2 | `01_temiz/teshis_altgrup_nuts2_yil.csv` |
| 3 | `08d_alt_grup_alternatif.py` | Alt gruplara alternatif kaynaklar | `01_temiz/teshis_altgrup_nuts2_yil_v2.csv` |
| 4 | `09_master_birlestirme.py` | Kömür + teşhis + hava + alt gruplar | `02_master/master_nuts2_yil_v1_1.csv` |
| 5 | `10_master_pano_bicimi.py` | Panodaki sütun adları, örneklem göstergeleri, event_time, covid | `02_master/master_nuts2_yil_v1_2.csv` |
| 6 | `11_master_v1_3.py` | Kömür v3, Sütun A, kontrol değişkenleri, hava v4 | `02_master/master_nuts2_yil_v1_3.csv` (+ `--b` ile v1_4) |
| 7 | `12_master_v1_5.py` | Son master | `02_master/master_nuts2_yil_v1_5.csv` (3.006 × 143) |

Dosyalar üzerine yazılmaz: çıktı varsa betik durur (08b, 08c, 08d hariç; bunlar `01_temiz/` dosyasını yeniden yazar).

## Klasör düzeni

1–6 numaralı betikler aşağıdaki düzende çalışır. Betik hangi klasörden çağrılırsa çağrılsın, yollar betiğin yerine göre bulunur (26.12.2026 düzeltmesi). Başka bir yerdeki kopya için `COALITION_KOK=<Coalition klasörü>` verin.

```
Coalition/
  yiğit_ali_part1/
    scripts/            (08b, 08c, 08d, 09, 10, 11)
    00_ham/             (saglik/, nufus/, alternatif/)
    01_temiz/
    02_master/
  DSA101 Project/
    01_temiz/           (Büşra, Diğdem, Utku'nun dosyaları)
    00_ham/esleme/nuts_adaylar/nuts2_sinir_2021.geojson
  What büşra did/coal_by_nuts2_2013_2021 (1).csv   (yalnızca 08b'nin kapsam raporu için)
```

`12_master_v1_5.py` Drive'daki "DSA101 Project" düzeninde çalışır (`kod/` klasöründe; kök = bir üst klasör, dosyalar alt klasörlerde aranır).

## Doğrulama (26.12.2026)

- 08b → 11 zinciri, düzeltilmiş betiklerle başka bir klasörden yeniden çalıştırıldı. 9 çıktı dosyasının hepsi (teşhis v3, alt grup v1 ve v2, master v1_1, v1_2, v1_3 ve eksik değer raporları) eskileriyle **bayt bayt aynı**.
- `12_master_v1_5.py` 19.12.2026'da Drive kopyasından çalıştırıldı; master v1_5 ile birebir aynı.

Python 3, pandas 2.x.
