# karadenizciftlik.com Instagram akışı

Her gün 07:00 ve 16:00'da (TR) @karadenizciftlik hesabının son 8 gönderisini çeker. Görselleri küçültüp `docs/` klasörüne yazar ve GitHub Pages ile yayınlar. Site bu adresten okur:

`https://babaomer61-hub.github.io/karadenizciftlik-instagram/feed.json`

Görüntüleme sınırı yok, ücret yok.

## Gerekli sırlar (Settings > Secrets and variables > Actions)

| Ad | Ne |
|---|---|
| `IG_TOKEN` | Meta uygulama panelinden alınan 60 günlük Instagram anahtarı |
| `GH_PAT` | Anahtar yenilenince `IG_TOKEN` sırrını güncellemek için GitHub anahtarı (yalnızca bu depo, "Secrets: Read and write") |

Anahtar her pazartesi yenilenir, yani 60 günlük süre dolmaz.

## Elle çalıştırma

Actions > "Instagram akisini guncelle" > Run workflow.

## Bir şey bozulursa

- Actions sekmesinde kırmızı çalışma varsa kaydına bakın. "Instagram API hatasi 190" anahtarın süresi geçmiş demektir. Meta panelinden yeni anahtar alıp `IG_TOKEN` sırrına yapıştırın.
- Sitedeki kod `feed.json` boşsa bölümü hiç göstermez, sayfa bozulmaz.

# Zamanlanmış paylaşım

`yayin/plan.json` dosyasındaki Reels, hikâye ve gönderileri saati gelince Instagram'ın resmi bağlantısıyla paylaşır. Aylık sınır yoktur; Instagram kendi tarafında 24 saatte en çok 50-100 paylaşıma izin verir.

```json
[
 {"id": "ornek-reels", "saat": "2027-02-03 10:00", "tur": "REELS",
  "medya": ["yayin/medya/ornek.mp4"], "metin": "Açıklama", "kapak_ms": 1700, "yapay_zeka": true},
 {"id": "ornek-hikaye", "saat": "2027-02-03 12:00", "tur": "HIKAYE", "medya": ["yayin/medya/ornek.jpg"]}
]
```

| Alan | Ne |
|---|---|
| `id` | Küçük harf, rakam, tire. Bir kez kullanılır; aynı `id` ikinci kez paylaşılmaz |
| `saat` | Türkiye saati |
| `tur` | `REELS`, `HIKAYE`, `GONDERI` (tek görsel), `KAYDIRMALI` (2-10 dosya) |
| `medya` | `yayin/medya/` içindeki dosya ya da herkese açık https adresi. Görseller JPEG |
| `metin` | Açıklama. Hikâyede boş |
| `kapak_ms` / `kapak` | Reels kapağı: videodaki an (milisaniye) ya da JPEG dosya |
| `yapay_zeka` | `true` ise Instagram'ın yapay zekâ etiketi eklenir |
| `en_gec_dk` | Bu kadar dakikadan fazla gecikirse paylaşılmaz (varsayılan 360) |
| `aktif` | `false` ise paylaşılmaz (iptal) |

- GitHub zamanlanmış çalışmaları geciktirebilir ya da atlayabilir. 36 saat içinde paylaşım varsa çalışma açık kalıp bekler ve süresi dolunca kendi devamını başlatır; günde bir başlangıç yeter.
- İptal ya da değişiklik son dakikaya kadar geçerlidir: plan yayından hemen önce yeniden okunur.
- Sonuç `yayin/durum.json` dosyasına yazılır. Paylaşım çıkmazsa bu depoda bir kayıt (Issue) açılır.
- Aynı metin son 3 günde başka bir yoldan paylaşıldıysa atlanır. Hikâyede metin olmadığı için bu kontrol yapılamaz; aynı hikâyeyi iki yerde birden zamanlamayın.
- Bu depo herkese açıktır: plan ve medya paylaşım saatinden önce de görülebilir.
- `IG_TOKEN` anahtarında `instagram_content_publish` izni olmalıdır. Her PR'da "Denetim" çalışması bunu paylaşım yapmadan kontrol eder.

## Mesaj asistanı (`asistan/`)

Instagram mesajlarını yapay zekâyla cevaplar. Cloudflare Workers üzerinde 10 saniyede bir mesajlara bakar; ücretsiz planda günde 10.000 yapay zekâ birimi vardır.

- Fiyatları sitedeki ürün listesinden saat başı alır. Listede olmayan bir tutar ya da yabancı bir link yazarsa mesaj gönderilmez, sohbet ekibe bırakılır.
- Sohbette biri elle yazdıysa 3 saat, ekibe bırakılan sohbette 12 saat susar. Kişi başına günde en çok 15 cevap verir.
- Mesaj içeriğini saklamaz ve kayda yazmaz.
- `wrangler.jsonc` içindeki `MOD`: `kapali`, `deneme` (yalnız `DENEME_HESAPLARI`), `canli`.
- Gerekli sırlar: `IG_TOKEN` ve `CLOUDFLARE_API_TOKEN` (Workers Scripts Edit, Workers KV Storage Edit, Workers AI Read, Account Settings Read). Cloudflare anahtarı yoksa kurulum atlanır.
- `canli` yapılmadan önce Business Suite'teki karşılama ve "Mesaj:" cevapları kapatılmalı, yoksa asistan onların cevapladığı mesaja karışmaz.

## Google ürün listeleri (Merchant Center)

`scripts/google_urun_ek.py` her gün 04:20'de sitedeki ürün sayfalarını okur ve `merchant/urun-ek.xml` dosyasını yeniler. Bu dosyada ek fotoğraf, marka, Google kategorisi, ürün türü ve düzgün yazılmış başlık vardır. Fiyat ve stok yoktur, onlar SoftTr'nin kendi dosyasından gelir. Merchant Center dosyayı "ek kaynak" olarak buradan alır:

`https://raw.githubusercontent.com/babaomer61-hub/karadenizciftlik-instagram/main/merchant/urun-ek.xml`

Sitede yeni ürün açılınca elle bir şey yapmak gerekmez.
