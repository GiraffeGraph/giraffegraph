# GiraffeGraph ne yapıyor?

**Bir hadis metninden “kim, kimden aktardı?” sorusunun cevabını çıkarıyoruz. Sonra grafın her bağlantısı için “bunu metnin neresinden çıkardın, kim veya hangi kural kabul etti?” diye sorabiliyoruz.** Bitirme projesinde bu kontrollerin hangi hataları yakaladığını ölçeceğiz.

[18 Aralık görüşmesi](../thesis/meeting/2026-12-18/brief.html) · [İş bölümü ve yol haritası](roadmap.md) · [Deneyler](../evaluation/engine-experiments.md)

## Purpose

Ekibin prototipi tek bir örnek üzerinden anlatabilmesi ve eldeki kanıtı araştırma hedefinden ayırabilmesi.

## Scope

CSE 491 Proje I için kaynak, [teslim edilen proje önerisi](../thesis/proposal/proposal.md) §3–§6 ve [ara rapor](../thesis/midterm/report.md). Araştırmanın devamı için [TÜBİTAK metni](../thesis/tubitak/form.md) §2.2–2.7 esas alınır.

## Bir cümleyi birlikte okuyalım

> “Ali, Veli’den duydu. Veli de Hasan’dan duydu.” *(Öğretim için kurgulanmış Türkçe örnek. Uygulama Arapça çalışıyor.)*

Bu aktarım sırasına **isnad**, aktaran kişiye **ravi** denir. Bilgi grafı burada isimleri ve aralarındaki yönlü bağlantıları tutan bir kayıttır. Ok, sözü aldığı kişiyi gösterir.

```text
Ali ──kimden duydu?──▶ Veli ──kimden duydu?──▶ Hasan
```

- Model “Veli Yılmaz” yazarsa alıntıda “Yılmaz” yok. Sistem inceleme ister. İsmin tamamı doğru bile olsa bu metin onu desteklemiyor.
- Model “Ali → Hasan” yazarsa iki isim de metinde var. Yine de aradaki kişiyi atladı. Bir ismi doğrulamakla zincirin tamamını doğrulamak ayrı işler.
- İki farklı hadiste “Veli” yazması aynı kişiden söz edildiğini kanıtlamaz. Bir düğüm sayısını tarihî kişi sayısı diye sunamayız.

Gerçek metinde de benzer bir tercih var. Kaynakta yalnızca `سفيان` (Süfyân) yazıyorsa metinden çıkarılan ad budur. Hangi Süfyân olduğunu belirlemek ayrı bir kimlik kararıdır. [Etiketleme kılavuzu](../../giraffegraph-core/evaluation/annotation/GUIDELINE.md) bu ayrımı uygular. Hadisin sahihliği hakkında hüküm vermiyoruz.

## Ekranda yaptığım şeyin arkasında ne var?

| Adım | Ne oluyor? | Kodda bakılacak yer |
|---|---|---|
| Metni yükle | Kaynak saklanır. Ayrıştırıcı zinciri ve adların metindeki yerlerini bulmaya çalışır. | [Bölütleyici](../../giraffegraph-core/backend/src/app/domain/hadith/segmenter.py) |
| Aday çıkar | Kural tabanlı program veya dil modeli isim ve bağlantı önerir. Öneri bu aşamada grafa yazılmaz. | [İsnad şeması](../../giraffegraph-core/backend/src/app/infrastructure/template/catalog.py) |
| Kontrol et | Tür izinli mi? Alıntı kaynakta var mı? Önerilen ad bu alıntıda geçiyor mu? Şemada olmayan tür reddedilebilir. Kanıt sorunları incelemeye gider. | [Kontroller](../../giraffegraph-core/backend/src/app/application/use_cases/pipeline_management.py) · [Metin eşleştirme](../../giraffegraph-core/backend/src/app/domain/hadith/grounding.py) |
| İncele | Kabul, ret veya düzeltme yapılır. PostgreSQL çalışma kayıtlarını, inceleyiciyi ve süreyi tutar. Otomatik kabulün dayanağı da sorgulanabilir. | [Panel](../../giraffegraph-core/frontend/src/modules/review/components/review-screen.tsx) · [Kararlar](../../giraffegraph-core/backend/src/app/application/use_cases/review_management.py) |
| Grafa yaz ve oku | Açık inceleme işi varken o çalışmanın yazımı engellenir. Neo4j bağlantıları tutar. Zincir ekranı isim ve bağlantıları kanıtlarıyla gösterir. | [Yazma](../../giraffegraph-core/backend/src/app/application/use_cases/commit_management.py) · [Okuma](../../giraffegraph-core/backend/src/app/application/use_cases/exploration_management.py) |

## Araştırma sorusu

**Aynı metinlerde modele şema kontrolü, kaynak kontrolü ve insan incelemesi eklemek hangi hataları azaltıyor? Bunun için kaç öneriye, ne kadar süre bakmak gerekiyor?**

Bir sistem yalnızca emin olduğu isimleri yazarsa yazdıklarının çoğu doğru çıkabilir. Listenin yarısını atlayıp atlamadığını anlamak için iki soru sorarız.

- **Kesinlik (precision)** — Yazdıklarımızın kaçı cevap anahtarıyla eşleşti?
- **Duyarlılık (recall)** — Cevap anahtarındakilerin kaçını bulduk?

F1 bu iki oranın harmonik ortalamasıdır. **Sıra için ayrıca** bir hadisteki ad listesinin baştan sona eksiksiz ve doğru sırada eşleşmesine bakarız. Bu bile paralel zincirlerin sınırlarını veya her bağlantının doğruluğunu tek başına ölçmez. [Puanlayıcı](../../giraffegraph-core/evaluation/scorer.py) · [Ölçüm sınırları](../evaluation/correctness-measurement.md)

**Altı isim de yerindeyse ne eksik kalabilir?** İfta’nın `AbuDawud:ifta-90817` kaydında model altı adı da doğru sırada buluyor. İfta’ya göre İbn Şihâb iki kişiden aktarıyor. İki yol da Ebû Hüreyre’ye ulaşıyor. Model ise Ebû Seleme’nin Ebû Hüreyre’den aktardığı bağlantıyı vermiyor. Bir ismi alıntıda aramak bu eksiği ortaya çıkaramaz. [İki yolun karşılaştırması ve sayım yöntemi](../evaluation/engine-experiments.md#ad-sırası-ile-bağlantıların-karşılaştırılması)

## Çerçeve

| Hangi iş? | Hangi soruya cevap veriyor? |
|---|---|
| **100 hadis · Proje I** | Prototip metni alıp grafı yazabiliyor, bağlantıyı tekrar okuyabiliyor mu? |
| **50 hadis · Proje I** | İki kişi sistemin cevabını görmeden etiketlediğinde, uzman denetimli cevap anahtarına göre hangi yöntem neyi kaçırıyor? |
| **300 hadis · ön çalışma** | Kayıtlı model önerileri hazır İfta etiketleriyle ne kadar örtüşüyor? İnsan etkisi burada ölçülmedi. |
| **300 hadis · TÜBİTAK hedefi** | İnsan etiketleriyle, üç model ve tekrarlarla sonuçlar korunuyor mu? Bir kimlik kararını tekrar kullanmak kaç soru ve fark edilmeyen hata doğuruyor? |

İlk fikir, güvenilir bir graf üzerinden kaynaklı soru cevaplamaya uzanıyor. **Proje I** için teslim ürünü çıkarım ve inceleme prototipi. **Proje II** için kimlik çözümleme, kararları yeniden kullanma ve graf destekli soru-cevap planlanıyor. [Öneri §3](../thesis/proposal/proposal.md) · [Form §2.7](../thesis/tubitak/form.md)

**Tasarım fikri** — Metne tekrar bakarak “Veli” adını çıkarabiliriz. Bir insanın belirsiz bir durumda hangi Veli’yi neden seçtiğini metinden geri alamayız. Bu yüzden kararın kendisini saklarız. Ravi kimliği benzetimi ve kodla ilgili soruları cevaplayan ajan deneyi bu fikri desteklemek için kullanılır. İkisi de S5 kapsamında, ikisi de gerçek insan incelemesinin etkisini ölçmüyor. [Karar defteri](../evaluation/decision-ledger-experiments.md) · [Kod deneyi](../evaluation/wiki-for-agents-experiments.md)

## Kimlik

Akdeniz Üniversitesi Bilgisayar Mühendisliği · CSE 491 · Grup 10

Yahya Efe Kuruçay, Deniz Büyükşahin, Alperen Ulukaya · Danışman Arş. Gör. Dr. Taha Yiğit Alkan

*A Human-in-the-Loop Knowledge Graph Generation Engine for Preventing Hallucination and Schema Drift in LLMs: An Application on Hadith Isnad Chains.*

Dersin final raporu, sunumu ve prototip gösterimi toplam notun %40'ını oluşturur. İzlence 15. haftayı / final dönemini belirtir. Kesin gün için ders duyurusu gerekir. TÜBİTAK için danışman onayı kayıtlıdır. Kurum e-imzası ve destek sonucu ayrıca doğrulanmalıdır.

## Rules

- MUST — İfta ile uyumu insan doğruluğu, her uyuşmazlığı uydurma, her otomatik kabulü insan kararı saymayın.
- SHOULD — Demoda bir bağlantıyı seçip hem özgün cümlesini hem kabul gerekçesini açın.

## Source anchors

- `wiki/thesis/proposal/proposal.md` §2–§8, `wiki/thesis/midterm/report.md`, [rapor arşivi](https://giraffegraph.com/reports/)
- `wiki/thesis/tubitak/form.md` §1–§3 ve `wiki/project/tubitak-commitments.md` (statü)
- `/Users/efe/cse/CSE-491-Senior-Design-Project-I/resources/2026-2027-fall/CSE491_Senior_Design_Project_I_Syllabus_Fall_2026-2027.pdf` §4–§6

## Verification checklist

- [ ] Her ekip üyesi “Ali → Hasan” hatasının niye kaçabildiğini açıklayabiliyor.
- [ ] Demoda kaynak, kabul biçimi ve sıra aynı örnek üzerinden gösterilebiliyor.
- [ ] 50, 100 ve 300 sayılarının ayrı amaçları anlatılabiliyor.

## Related docs

[Karar bekleyen konular](open-decisions.md) · [Motorun ayrıntıları](../domains/hadith/isnad-pipeline.md) · [Toplantılar](supervisor-meetings.md)

## Last updated

2026-12-16
