# GiraffeGraph yol haritası

**İlk iş uzman takvimini ve bağımsız etiketlenecek metinleri kesinleştirmek.** Motoru bugün yeniden sınayabiliriz. İki kişinin birbirinden bağımsız çalışmasını ve uzman kararını teslim gecesine bırakamayız.

[Projeyi örnekle öğren](overview.md) · [18 Aralık sunumu](../thesis/meeting/2026-12-18/brief.html) · [Kapsam kararları](open-decisions.md)

## Purpose

Ekibin hangi işi neden yaptığını, kimin üstleneceğini ve neyi gösterince bitmiş sayacağını belirlemek.

## Scope

CSE 491 kabul ölçütleri [önerinin §3 bölümünden](../thesis/proposal/proposal.md), görevler [5. toplantı formundan](../thesis/meeting/drafts/10_CSE491_Meeting5.pdf) gelir. Tarihler ve aşağıdaki sıra **18 Aralık 2026 Cuma günü görüşülecek öneridir**. Final için kesin gün kayıtlı değil. [Ara rapor](../thesis/midterm/report.md) ve [TÜBİTAK formu §2.7](../thesis/tubitak/form.md) dönem sınırını birlikte tarif eder.

## Cuma günü söyleyeceğimiz şey

> Hocam, bir hadiste kimin kimden aktardığını gösteriyoruz. Her bağlantıdan alıntıya ve kabul gerekçesine dönebiliyoruz. Yüz hadisle teknik akışı sınadık. Arşivde altı adı da doğru sırada bulup bir bağlantıyı kaçırdığımız bir örnek var. Şimdi elli yeni metinde kontrollerin ve insan incelemesinin hangi hataları azalttığını ölçmek istiyoruz. Dallanan örneklerde bağlantıları da ayrıca işaretlemeyi deneyebilir miyiz?

Görüşmede [altı isimli örneği](overview.md#araştırma-sorusu) gösterin. Ardından [teknik provayı](#ne-kadarını-kanıtladık) ve [hazır etiketlerle ölçümün sınırlarını](../evaluation/engine-experiments.md#ad-sırası-ile-bağlantıların-karşılaştırılması) açın.

1. **Kabul.** Gerçek veritabanında 100 hadislik kural tabanlı panel provası ile ayrıca model ve insan incelemesi örneği S1–S2 için yeterli mi? Yüzünün de modelle çalışması bekleniyorsa gösterim takvimini buna göre ayıralım.
2. **Veri.** Öneride Arapça kaynak Sanadset. Hazır 50'lik tablo geliştirme pilotu. Pilot dışında, altı kitabı kapsayan hangi 50 kaynak metni sabitleyelim? TÜBİTAK'ın 300'lük kümesinden seçmek için kaynak eşleşmesi ve kapsam onayı gerekir.
3. **İnsan.** Kılavuza kimler hangi gün bakabilir? Üç uzman hedefi için iletişim ve teslim günlerini belirleyelim. Biri katılamazsa önerideki iki uzman seçeneğini kullanalım mı? İki uzmanın da yetişmediği durumda eksik ölçümleri nasıl teslim edeceğimizi kararlaştıralım.
4. **Takvim.** Final raporu, demo süresi, teslim günü ve beş formun imza durumunu teyit edelim.

Toplantıdan çıkarken her açık işin yanına **isim, gün ve teslim edilecek dosyayı** yazın. Kararları görüşmeden sonra [toplantı kaydına](supervisor-meetings.md) işleyin.

## Ne kadarını kanıtladık?

| Önerideki ölçüt | Doğrulanan | Kabul için kalan |
|---|---|---|
| S1 · 100 hadis | 16 Aralık 2026 tarihinde aynı 100 hadis hem otomatik testte hem Next.js panelinden yüklenerek PostgreSQL 16 ve Neo4j 5 ile işlendi. [Panel sonucu](../../giraffegraph-core/evaluation/results/2026-12-16-panel/extra-tables-isnad.json) | Bu koşu kural tabanlı. Model ve insan örneğini ayrıca göster, danışmanla kabul kapsamını teyit et. |
| S2 · Her olgunun izi | Paneldeki 526 ad kaydı 402 düğümde toplandı. Graf düğümleri ve 426 yönlü bağlantı okuma ekranını besleyen API ile karşılaştırıldı. Görünen her ad ve bağlantı için özgün alıntı ve otomatik kabul kontrol edildi. | İnsan kabulü, ret, düzeltme ve eksik kanıt yollarını aynı gözle denetle. Açık iş varken yazma engelini ve yinelenen yazımda kopya oluşmadığını göster. |
| S3 · Dört yöntem | 300 hadislik hazır etiket karşılaştırması ve puanlayıcı mevcut. Bu dört çalışma farklı istemler ve ayrıştırma yöntemleri kullanıyor. | İnsan referanslı **aynı 50 metinde** kural, ham model, kontrollü model, kontrollü model + insan karşılaştırması gerekiyor. |
| S4 · İnsanlar arası uyum | [Kılavuz ve araçlar](../../giraffegraph-core/evaluation/annotation/) hazır. Tamamlanmış bağımsız tablolar ve uzman kararları doğrulanamadı. | İki etiketleyicinin karşılıklı F1'i, üç uzmanın Fleiss’ kappa değeri, tartışmalı öğe sayısı, süreler. |
| S5 · İki destek çalışması | 16 Aralık'ta temiz yerel klonda AR-Sanad benzetimi ile arşivlenmiş ajan cevaplarının analizi kayıtlı sonuçlarla eşleşti. [Komutlar](../../giraffegraph-core/evaluation/README.md#reproduce-the-supporting-studies) | Finalde kullanılan her sayıyı ilgili çıktı alanına bağla. Ajan cevapları tekrar puanlanmadı, kayıtlı hükümlerden istatistikler yeniden hesaplandı. |

**Panel provasını tekrarlamak için** [Core'u başlatın](../../giraffegraph-core/README.md). Aşağıdaki komutu depo kökünde çalıştırın. Yeni projede **Metin yükle** adımında oluşturulan dosyayı seçin. Ardından **Zincirleri çıkar → Kurallarla → 100 hadisin zincirini çıkar → Zincirleri oku** yolunu izleyin. Son ekranda “100 hadis grafta” yazısını, örnek bir zincirde kabul gerekçesini ve kaynak alıntısını açın.

```bash
python3 - <<'PY'
import json, tempfile
from pathlib import Path
rows = json.loads(Path("data/eval/sixbooks-fresh/hadiths.json").read_text())[::3]
output = Path(tempfile.mkdtemp()) / "100-hadis.json"
output.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
print(output)
PY
```

S1–S2 testinin kaynağı [test_hundred_hadiths_from_api_to_graph_and_back](../../giraffegraph-core/backend/tests/integration/test_realdb_isnad_flow.py). Veritabanı testi yalnızca o koşuda yazılanların izini sınar. İsmin gerçek kişiye bağlandığını veya zincirin eksiksiz olduğunu kanıtlamaz. [S3 ön ölçümleri ve eksik ravi deneyi](../evaluation/engine-experiments.md).

## Uygulama sırası ve sahipleri

### 16–17 Aralık · Ekibin provası

- **Efe** bir alıntıdan adın nasıl kontrol edildiğini, yanlış alarmı ve kaçan ismi anlatır. Puanlama komutlarını çalıştırır.
- **Deniz** [inceleme ekranında](../../giraffegraph-core/frontend/src/modules/review/components/review-screen.tsx) kabul, ret, düzeltme, süre ve inceleyici kaydını gösterir. Uzman için [hazır soruları](../../giraffegraph-core/evaluation/annotation/expert/brief.md) derler.
- **Alperen** [testi](../../giraffegraph-core/README.md#run-the-backend-tests) çalıştırır. Bir bağlantıyı iki yönde izler. Aynı iki adın farklı hadislerdeki aktarımlarını ve tekrarlanan yazma isteğini gösterir.
- **Herkes** aynı örneği, yalnız kendi kısmını anlatmakla yetinmeden, baştan sona anlatır. Prova için kurgusal örnek veya geliştirme pilotu kullanılır. Etiketlenecek metinlerin model cevapları açılmaz.

### 18 Aralık sonrası · Eş zamanlı iki iş

**İnsan referansı (S4 → S3).** Kılavuzu uzmanlara incelet. Liste ve metin sürümünü sabitle. Pilot 50'yi kullanma. [Veri notundaki](../../data/README.md) pilot hariç tutma ve kaynak eşleştirme kurallarını kontrol et. Aynı numara farklı baskılarda aynı metni garanti etmez. Onaylanan metinlerden [build_sheet.py](../../giraffegraph-core/evaluation/annotation/build_sheet.py) ile iki ayrı kör kopya çıkar. Deniz ve Alperen ilk 10 metinde süreyi ölçüp kalan iş yükünü hesaplar, ardından 50'yi bağımsız tamamlar. Efe kuralları geliştirdiği için etiketlemez.

- İki dosyayı [to_reference.py](../../giraffegraph-core/evaluation/annotation/to_reference.py) ile karşılaştır. Boş satır, eksik süre ve zincir ayraçlarını kontrol et. Tek kişinin çıktısını nihai referans sayma.
- Uzmanlar anlaşmazlıkları ve uzlaşılanlardan rastgele 10 hadisi birbirlerinin cevaplarını görmeden inceler. Çoğunluk kararı alınır. Üç ayrı yanıtta öğe tartışmalı sayılır, ana puandan ayrılır. İki uzmanlı yedek planda da uzlaşılamayanlar ayrılır.
- Uyum ve süreleri raporla. Nihai referansı dondur. Sistemi inceleyen kişi referansı üretmemiş olmalı. Efe bu rol için önerilir. Deniz panelin teknik kontrolünü yapabilir.

**Danışman onayına bağlı küçük deney.** Final kümesinden ayrı 10 alıştırmada, metindeki adları geçiş sırasıyla numaralandırın. İki kişi sistem cevabını görmeden “kim kimden aktardı” çiftlerini ayrı ayrı yazsın. Bir ad iki kaynaktan aktarıyorsa iki ok yazılabilir. Emin olunmayan okları uzman için ayırın. Adlarda anlaşmazlık varsa önce hangi metin parçasının kastedildiğini belirleyin. Bağlantılardaki uyumu ve ek süreyi ölçün. Bu alıştırma S3’teki dört koşulun ve S4’teki bağımsız etiketlemenin dışında kalır.

**Devam kararı.** Okları güvenilir biçimde etiketleyebilirsek, yeni metinlerde aynı uzman süresinde kaç gerçek eksiğin bulunduğunu karşılaştıralım. [Bağlantı uyarısını](../evaluation/engine-experiments.md#ad-sırası-ile-bağlantıların-karşılaştırılması), ad ve bağlantı sayılarıyla yapılan basit sıralamayla sınayalım. Uyarı ek fayda sağlamazsa basit sıralamayı kullanalım. Etiketleyiciler okların anlamında uzlaşamazsa önce kılavuzu düzeltelim.

**Teknik gösterim (S1–S2 → final).** Alperen sabit 100 girdi ve test çıktısını, Deniz ayrı bir örneğin panel işlem kaydını, Efe grafın kanıt denetimini hazırlar. Aynı önerilerin kontrol öncesini, sonrasını ve insan kararından sonraki hâlini koruyun. İstemi de değiştirirseniz farkın kontrolden mi istemden mi geldiğini bilemezsiniz. Aynı çalışmada bekleyen aday, kabul edilen aday ve gerçekten grafa yazılan olguyu ayrı sayın.

### Finalden önce · Tekrar üretme ve anlatma

1. S3 için katı ve gevşek ad eşleşmesinde kesinlik, duyarlılık, F1 ve hadis düzeyinde yeniden örneklemeyle %95 güven aralığı verin. Her kontrolün tek başına işaretlediği uyuşmazlıkları **aynı sayıda** öneriyi inceleyen güven sıralamasıyla karşılaştırın. Eşit skoru nasıl çözeceğinizi ölçümden önce yazın.
2. Referans yetişmezse mevcut teknik testi, hazır etiketli ön çalışmayı ve toplanan gerçek verinin sayısını ayrı gösterin. S3 ve S4'ü eksik olarak raporlayın. Yeni teslim planı danışman onayı ister.
3. S5'i temiz kopyadan tekrarlayın. Rapor, README, sunum, gösterim kaydı, veri ve model sürümleri, hata listesi, bireysel katkılar, yapay zekâ kullanım beyanı ve Proje II planını birlikte kontrol edin.

### Proje II ve altı aylık araştırma

Aşağıdaki aylar [form §3.1](../thesis/tubitak/form.md) iş paketleridir. Başlangıç ve destek kararı varsayılmaz.

| Dönem | Çıktı |
|---|---|
| Ay 1–2 | İlk 50 ile kılavuzu sınama, kararları kalıcı hedefe bağlama. Dönem verisi ancak aynı protokol ve kaynak koşullarını sağlıyorsa sayılır. |
| Ay 2–4 | 300 bağımsız etiketli hadis, karşılıklı F1 hedefi ≥ 0,85. Kural tabanı ve model, + şema, + kanıt koşulları. Model koşullarında en az biri açık ağırlıklı üç model, ikişer tekrar. H1 ve H2. |
| Ay 3–5 | Seçilen tek çıktıda işaretli ve işaretsiz önerileri değerlendirme. Gerçek kimlik kararlarını ad, öğrenci + ad ve çelişkide daralan kapsamla tekrar oynatma. H3 ve H4. |
| Ay 5–6 | Hata analizi, güven aralıkları ve yeniden üretme. Uygun lisanslarla yazılım, betik ve kendi etiketlerini paylaşma, bildiri gönderimi ve ön baskı hedefi. |

Proje II'deki soru-cevap deneyi için önce kimliği ve bağlantıları doğrula. Sonra aynı sorularda yalnız metin kullanan sistemle grafı da kullanan sistemi, cevap ve gösterdikleri kaynağa göre karşılaştır. Bu iş TÜBİTAK deneylerinin dışında.

## Rules

- MUST — Önerideki hedef, yazılım testi ve insanlarla ölçülmüş sonuç ayrı raporlanır.
- SHOULD — Yeni özelliğe başlamadan önce hangi kabul ölçütüne hizmet ettiğini veya hangi ek araştırma sorusunu sınadığını yazın.

## Source anchors

- `wiki/thesis/proposal/proposal.md` §3, §5–§8 · `wiki/thesis/midterm/report.md` · `wiki/thesis/meeting/drafts/10_CSE491_Meeting5.pdf`
- `wiki/thesis/tubitak/form.md` §1.2, §2.2–2.7, §3.1–3.2 · `data/README.md` A, B ve D
- `giraffegraph-core/backend/tests/integration/test_realdb_isnad_flow.py` · `giraffegraph-core/evaluation/review_signals.py`

## Verification checklist

- [ ] Sunumdaki her sayı bir testten veya kayıtlı sonuçtan üretilebiliyor.
- [ ] Gösterim ile etiketleme verileri ayrıldı, roller ve tarihler teyit edildi.
- [ ] S1–S5 için raporda kanıt veya eksik gerekçesi var.

## Related docs

[Taahhütler](tubitak-commitments.md) · [Ölçüm](../evaluation/correctness-measurement.md) · [İsnad akışı](../domains/hadith/isnad-pipeline.md)

## Last updated

2026-12-16
