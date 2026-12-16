# Açık kararlar

## Purpose

Ekibin ve danışmanın vermesi gereken kararları, her biri için önerilen yanıtı ve kodun ya da ölçümün
bugün fiilen hangi yanıtı varsaydığını yan yana tutmak. Bir karar verilmeden fiilî durum karar gibi
aktarılmasın diye vardır.

## Scope

- In: 2026-09-30 paketindeki 16 açık soru, deney ve final hazırlığından doğan sorular, her birinin
  karar sahibi ve statüsü
- Out: önerilerin tam gerekçesi (`wiki/sources/claude-science-results/07_acik_sorulara_oneriler.md`),
  verilmiş kararlar (`wiki/decisions/`, ilk ADR ile oluşur)

## Statü

**Final için önce 26–29. soruları görüşün.** Diğer başlıklar tez, devam araştırması ve yayın kararları içindir. Kapsamı belirleyen metinler [CSE 491 önerisi](../thesis/proposal/proposal.md), [ara rapor](../thesis/midterm/report.md) ve [TÜBİTAK formu](../thesis/tubitak/form.md). Kaynak paketinin önerileri ekip kararı sayılmaz.

Karar sahibi kısaltmaları: **E** ekip, **D** danışman (Arş. Gör. Dr. Taha Yiğit Alkan), **U** üç hadis
uzmanı (Prof. Dr. Rifat Atay ve belirlenecek iki uzman).

## Finalde kanıtlanacaklar

| # | Soru | Öneri | Fiilî durum | Sahip |
|---|---|---|---|---|
| 26 | S1 ve S2 nasıl gösterilecek? | 100 kayıtlık panel provasına ek olarak insan incelemeli örnek ve tekrar yazma denetimi | Kural tabanlı test ve panel provası geçti. [Kanıt ve sınır](roadmap.md) | E, D |
| 27 | Hangi 50 metin çift etiketlenecek? | Sanadset kaynağını doğrulayarak pilot dışından altı kitaba yayılmış bir liste seçmek. 300'lük kümeyle ortaklık varsa kullanılan metni açıkça belirtmek | [Hazır tablo](../../giraffegraph-core/evaluation/annotation/hadiths_to_label.tsv) geliştirme pilotu. [Veri notu](../../data/README.md) A, B ve D | E, D, U |
| 28 | Uzmanlara hangi tarihte ulaşılacak, yetişmezse ne teslim edilecek? | Üç uzman, biri katılamazsa iki bağımsız uzman. Ölçülemeyenler için ayrı takvim | Kesin teyitler ve final günü kayıtlı değil. Öneri §8 ve form §3.2 | E, D, U |
| 29 | Atlanan ravileri bulma deneyi ek analiz olsun mu? | Aynı sayıda hadis üzerinde rastgele seçimle karşılaştırıp süreyi de ölçmek | [Çevrimdışı analiz](../evaluation/engine-experiments.md) yalnız İfta ile yapıldı. İnsan ölçümü yok | E, D |

## Kapsam ve konumlandırma

| # | Soru | Öneri (Claude Science, 2026-09-30) | Fiilî durum | Sahip |
|---|---|---|---|---|
| 1 | TÜBİTAK başvurusunun durumu nedir? | Kabulse revizyonlar yazılı onaya sunulur; değerlendirmedeyse kaynakça hemen düzeltilir; retse kısıt kalkar | Danışman TYBS'de onayladı (2026-11-06); kurum e-imzası ve destek sonucu teyit edilmedi. Metin `wiki/thesis/tubitak/form.md`; destek çıkarsa harcamadan önce iki soru netleşmeli: yurt dışı API faturasının 12.000 TL hizmet alımında kabul edilip edilmediği (çağrı m. 6.2) ve ÜYZ Rehberi m. 1.5.3'ün ön çalışmadaki yapay zekâ kullanımını kapsayıp kapsamadığı (form notları 9 ve 10) | E |
| 2 | Tezde hangi iddia öne çıkacak? | Hangi kontrolün hangi hatayı azalttığı. Karar kaydı iki çalışmayla desteklenir | Proje I kapsamı öneri §3 ile belirli. Daha genel iddia için tez kararı ayrı. [Çerçeve](overview.md) | E, D |
| 3 | İkinci alan nasıl anlatılacak? | Kod deneyini S5 destek çalışmasıyla sınırla | Öneri §2–3 iki destek çalışmasını içeriyor. Kod sonuçları [ajan deneylerinde](../evaluation/wiki-for-agents-experiments.md). Kur’an için karşılaştırmalı deney yok | E, D |

## Veri

| # | Soru | Öneri | Fiilî durum | Sahip |
|---|---|---|---|---|
| 4 | Kaynak sürümü ve tam zincir hangi kayıttan doğrulanacak? | Ham metnin kaynağı ve sürümünü kimlikle birlikte kaydet | Dil Arapça, kılavuz Türkçe. Form §2.2 ve öneri §3. Örneklem için soru 27 | E, D, U |
| 5 | Ravi otorite listesi hangi kaynaktan, hangi lisansla gelir? Hatalarını kim düzeltir? | Hawramani ve `muslimscholars.info`; çelişkiler karar kaydına yazılır | İndirilen adaylar İfta ravi profilleri (20.957) ve AR-Sanad ravi tablosudur (18.298). Lisans beyanları kayıtlı, yazılı izin yok. Hiçbiri sisteme bağlanmadı | E, U |
| 6 | SemanticHadith ontolojisi yeniden kullanılır mı? | Evet, Hadith Schema onun üzerine kurulur | Kullanılmadı. İsnad şablonu 2 düğüm ve 2 ilişki tipiyle sıfırdan yazıldı | E, U |

## Mimari

| # | Soru | Öneri | Fiilî durum | Sahip |
|---|---|---|---|---|
| 7 | "Yüksek güven → otomatik kabul" kalır mı? | Kalır; güven skoruna değil deterministik risk işaretlerine bağlanır ve her otomatik kabul kayda geçer | Kapıdan geçen aday incelemesiz kabul edilir ve kabul kaydı `auto_validated` politikasını gösterir. Güven eşiği de durur. 300 hadiste güven skorunun ayırma gücü AUC 0,634; eşit sayıda ad önerisinde karşılaştırma için [inceleme analizi](../evaluation/engine-experiments.md) | E |
| 8 | Yeniden çıkarımda hangi kimlik kararı geçerli kalacak? | Form §2.4 uyarınca metin, standartlaştırılmış ad ve komşu bağlamını kullan | Proje I inceleme kaydı var. Motora kimlik defteri eklenmesi Proje II kapsamında | E |
| 9 | LLM şart mı? | Mention çıkarımı ve sıra için hayır; kimlik belirsizliği ve sîga çeşitliliği için evet. Deterministik bölütleme önce, LLM zincir başına | 300 hadiste kural tabanlı koşul şema-only LLM'i gevşek eşleşmede geçer, katı eşleşmede geride kalır; isnad-farkındalıklı LLM ikisini de geçer. Zincir başına çağrının tüm hadise üstünlüğü ölçülmedi (fark +0,008, aralık sıfırı içerir) | E |
| 10 | Model listesi güncellenir mi? | Evet, aynı ailelerin güncel sürümleriyle ve yazılı onayla; en az bir açık model şart | Koşulan tek model Claude Haiku 5.5. Açık model koşulmadı | E, D |

## Değerlendirme

| # | Soru | Öneri | Fiilî durum | Sahip |
|---|---|---|---|---|
| 11 | Bağımsız incelemeyi kim yapacak? | Deniz ve Alperen etiketler. Efe referansı üretmediği metinlerde inceleyici olur. Panel geliştirme sorumluluğu inceleme göreviyle karıştırılmaz | Öneri §6–7 ve form §2.2, §2.5 rol ayrımı gerektiriyor. Uzman katılımı ve inceleme tarihi teyit bekliyor | E, D, U |
| 12 | İki tekrar için model ayarları ne olacak? | Ayarları deneyden önce sabitle, kaydet | Form §2.5 üç model ve ikişer tekrar öngörüyor. Ön çalışma tek model ve koşul başına tek çalıştırma | E |
| 13 | Özet metrik F1 mi, F0.5 mi? | Birincil özet F0.5; F1 ve ham P / R yanında | Raporlanan P, R ve F1'dir | E, D |
| 17 | İnsan referansı tamamlanmazsa hangi ölçümler açık kalacak? | S3 ve S4 için eksik kalan koşulları ayrı göster | İfta ile uyum ön çalışmadır. Öneri §3 ve form §2.7 insan etiketi istiyor | D, U |
| 18 | Proje II için hangi soru kümesi hazırlanacak? | Kaynak gösterme ve cevapsız soruları da içeren bir değerlendirme | Öneri §3 soru-cevabı Proje II kapsamında tutuyor. L4 ölçülmedi | E, D |

## İletişim ve itibar

| # | Soru | Öneri | Fiilî durum | Sahip |
|---|---|---|---|---|
| 14 | Site ile form ve kod arasındaki tutarsızlıklar hangi yöne düzeltilir? | Kodun gerçeğine doğru; katkıcı listesinde iki isim de rolleriyle yer alır | **Karar (proje sahibi, 2026-10-13):** kodun gerçeğine doğru. 6 dosyalık metin düzeltmesi `landing` `main`dedir ve yayındadır (commit `b92fc4b`). Katkıcı listesi kararı yok | E |
| 15 | Final kaynakçası hangi metne göre denetlenecek? | Her iddiayı asıl kaynağa bağla | Başvuru metni ve kaynakça [formda](../thesis/tubitak/form.md). Donmuş taslak kapsam belirlemez | E, D |
| 16 | Yayın hedefi nedir? | UBMK ya da INISTA bildirisi, arXiv ön baskı, bir uluslararası atölye | Makale biçimli taslak var, gönderilmedi. Hedef seçilmedi | E, D |
| 19 | Core hangi lisansla yayımlanır? | Yazılım ve üçüncü taraf veri izinlerini ayrı değerlendir | Repo herkese açık. Kök LICENSE dosyası yok. Form Hedef 5 | E |
| 20 | Hangi veri, hangi biçimde yeniden dağıtılabilir? | Kaynak bazında kontrol et | Değerlendirme kümeleri ve deney yedekleri herkese açık, raw/ izlenmiyor. [Veri notu](../../data/README.md) | E, D |
| 21 | Grubun kabul kontrolünde hangi yollar eksik? | Kural tabanı, model ve insan yollarını ayrı göster | Teknik test ve insan çalışması ayrımı [yol haritasında](roadmap.md) | E |

## Cache and Ledger çalışmasından doğanlar (2026-10-13)

| # | Soru | Öneri | Fiilî durum | Sahip |
|---|---|---|---|---|
| 22 | Destek çalışmalarının hangi sayıları raporda yer alacak? | Tekrar üretilebilen sayıları sınırlarıyla raporla | İki çalışma öneri §3 S5 içinde. [Yeniden üretme](../../giraffegraph-core/evaluation/README.md#reproduce-the-supporting-studies) | E, D |
| 23 | Kapsamı çelişkiyle daralan kimlik defteri Core'a alınır mı? | Öneri: içerik adresli karar hedefiyle (C3) birlikte alınır; önce gerçek bir inceleyiciyle küçük bir deneme | **Karar (proje sahibi, 2026-10-13):** benzetim ve testleri Core `main`dedir. Motor kodu yoktur; gerçek inceleyiciyle deneme yapılmadı | E |
| 24 | Cache and Ledger klasörü kendi reposuna alınır mı? | Öneri yok | **Karar (proje sahibi, 2026-10-13):** alınmaz. Klasör proje reposunun parçasıdır (`data/cache-and-ledger/`) | E |
| 25 | Bu wiki ajan için nasıl yazılır: davranışı anlatan cümle mi, karar ve yol çapası mı? | Öneri: karar, gerekçe ve çapa; kodun ne yaptığını anlatan cümle yazılmaz (`wiki/evaluation/wiki-for-agents-experiments.md`, Rules) | Yaşayan sayfalar türetilebilir olgu da taşır (test sayıları üç sayfada tekrar eder); sayfalardaki 968 sayının 80'i atıf verilen dosyalarda bulunmaz | E |

## Rules

- MUST: "Fiilî durum" bir karar gibi aktarılmaz. Gerekçe: öneri ile karar ayrıdır; onaysız varsayım
  raporda "karar verildi" diye geçerse danışman ve TÜBİTAK karşısında dayanağı olmaz.
- MUST: bir soru karara bağlandığında `wiki/decisions/ADR-NNN-<slug>.md` yazılır, satır bu sayfadan
  silinir ve ilgili konu sayfası güncellenir.
- MUST: yeni bir açık soru ortaya çıktığında sonraki numarayla bu sayfaya eklenir; numaralar yeniden
  kullanılmaz. 1–16 numaraları `wiki/sources/claude-science-context/13_open_questions.md` ile aynıdır.
- SHOULD: karar toplantısına her soru için fiilî durumun ölçümü götürülür
  (`wiki/evaluation/engine-experiments.md`).

## Source anchors

- `wiki/sources/claude-science-context/13_open_questions.md` — 16 sorunun özgün metni
- `wiki/sources/claude-science-results/07_acik_sorulara_oneriler.md` — öneriler ve gerekçeleri
- `wiki/sources/olcum-nasil-yapilir.html` — danışmana sorulacak üç soru (17, 18 ve katkının tanımı)
- `giraffegraph-core/evaluation/results/2026-10-12-sixbooks300/compare-ifta.md` — soru 7 ve 9'un ölçümü
- `giraffegraph-core/backend/src/app/application/use_cases/review_management.py:list_acceptance_records` — kabul kaydı politikası
- `data/README.md` — lisans beyanları

## Verification checklist

- [ ] Her satırın sahibi var
- [ ] Karara bağlanmış hiçbir soru bu sayfada durmuyor; `wiki/decisions/` ile çapraz kontrol
- [ ] "Fiilî durum" sütunundaki her sayı çapa verilen dosyada bulunuyor
- [ ] `git -C landing status --short` çıktısı soru 14'teki durumla aynı

## Related docs

- `wiki/project/tubitak-commitments.md`
- `wiki/project/roadmap.md`
- `wiki/project/overview.md`
- `wiki/evaluation/correctness-measurement.md`
- `wiki/evaluation/decision-ledger-experiments.md`
- `wiki/evaluation/wiki-for-agents-experiments.md`
- `wiki/sources/README.md`

## Last updated

2026-12-16
