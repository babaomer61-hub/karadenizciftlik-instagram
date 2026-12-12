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
