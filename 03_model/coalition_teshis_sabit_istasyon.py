# ==============================================================================
#  TEŞHİS · Sabit istasyon farkı nereden geliyor? (duyarlılık hücresinden sonra, aynı oturumda)
#  Test 17'de SO₂ tahmini ana modelin yaklaşık üçte birine düştü. İki şey birden değişti:
#   (a) ölçü: bütün istasyonların ortalaması → yalnız 9 yılın hepsinde ölçen istasyonlar
#   (b) örneklem: sabit istasyonu olan bölgeler daha az (SO₂'de 43/28 → 28/21)
#  Bu hücre ikisini ayırır: ANA ölçüyü (conc_*) yalnız test 17'nin bölgelerinde yeniden tahmin eder.
#   - "aynı bölgeler, ana ölçü" ana modele yakınsa → fark istasyon değişiminden geliyor (a)
#   - test 17'ye yakınsa → fark bölge örnekleminden geliyor (b)
#  Yeni bir duyarlılık testi değil; test 17'yi yorumlamak için teşhis. Karar kuralı uygulanmaz.
# ==============================================================================
import numpy as np, pandas as pd

if 'sens' not in globals() or dd_st is None:
    raise RuntimeError('Önce duyarlılık hücresini (sabit istasyon dosyası bulunmuş olarak) bu oturumda çalıştır.')

ana_att = res.set_index(['sonuc', 'kontrol'])['att']                    # ana model ATT'leri
t17 = sens[sens['test'] == 17].set_index(['sonuc', 'kontrol'])          # test 17 satırları

satirlar = []
for name in AIR:
    a17 = arg(name, dd=dd_st, y=BASE[name][0] + '_stable', ok=None)     # test 17'nin paneli
    p17, _, nt17, nc17 = build_s(a17['dd'], a17['y'], a17['ok'], a17['y0'], a17['y1'], a17['antic'], a17['cov_cols'])
    bolgeler = p17['nuts_id'].unique()                                   # test 17'ye giren bölgeler
    a0 = arg(name, dd=d[d['nuts_id'].isin(bolgeler)])                   # ana ölçü, yalnız bu bölgeler
    p0, xn0, nt0, nc0 = build_s(a0['dd'], a0['y'], a0['ok'], a0['y0'], a0['y1'], a0['antic'], a0['cov_cols'])
    for cg, cg_tr in CGS.items():
        r = fit_s(p0, xn0, cg, a0['antic'])                              # ana modelle aynı tahmin kuralı (DR → OR)
        satirlar.append({
            'sonuc': name, 'kontrol': cg_tr,
            'ana_model (tüm bölgeler, tüm istasyonlar)': ana_att.get((name, cg_tr), np.nan),
            'aynı bölgeler, tüm istasyonlar': r.get('att', np.nan),
            'aynı bölgeler, sabit istasyonlar (test 17)': t17['att'].get((name, cg_tr), np.nan),
            'n (aynı bölgeler)': f'{nt0}/{nc0}', 'n (test 17)': f'{nt17}/{nc17}',
            'se (aynı bölgeler)': r.get('se', np.nan)})

teshis = pd.DataFrame(satirlar)
pd.set_option('display.width', 220)
print('=== TEŞHİS: ölçü mü, örneklem mi? (ATT, log puanı) ===')
print(teshis.round(4).to_string(index=False))
teshis.to_csv(f'{SENS_OUT}/teshis_sabit_istasyon.csv', index=False)
print(f'\nDosya: {SENS_OUT}/teshis_sabit_istasyon.csv')
print('✅ TEŞHİS TAMAMLANDI')