"""Instagram'dan son gonderileri ceker, gorselleri kucultup docs/ altina yazar.

Ortam degiskenleri:
  IG_TOKEN  Instagram anahtari (zorunlu). Birlesik giris sistem kullanicisi (EAA...)
            ya da Instagram Login (IG...) anahtari olabilir.
  IG_USER_ID Birlesik giriste Instagram hesap kimligi (istege bagli, bulunamazsa gerekir)
  GH_PAT    Anahtar yenilendiginde IG_TOKEN sirrini guncellemek icin (istege bagli)
  POST_COUNT Kac gonderi gosterilecek (varsayilan 8)
"""
import datetime as dt
import io
import json
import os
import subprocess
import sys
from pathlib import Path

import requests
from PIL import Image

API = "https://graph.instagram.com"
FB_API = "https://graph.facebook.com/v21.0"
ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
IMG = DOCS / "img"
COUNT = int(os.environ.get("POST_COUNT", "8"))
SIZE = 640


def get(url, **params):
    r = requests.get(url, params=params, timeout=30)
    if r.status_code != 200:
        # Anahtari asla loglama; sadece hata govdesini yaz.
        sys.exit(f"Instagram API hatasi {r.status_code}: {r.text[:300]}")
    return r.json()


def is_ig_token(token):
    # Instagram Login anahtarlari "IG" ile baslar; birlesik giris (sistem kullanicisi) anahtarlari "EAA" ile.
    return token.startswith("IG")


def find_ig_user(token):
    """Birlesik giris anahtari icin Instagram hesap kimligini bulur."""
    uid = os.environ.get("IG_USER_ID", "").strip()
    if uid:
        return uid
    pages = get(f"{FB_API}/me/accounts", fields="name,instagram_business_account", access_token=token)
    for pg in pages.get("data", []):
        ig = pg.get("instagram_business_account")
        if ig:
            print(f"Instagram hesabi bulundu: {pg.get('name')} -> {ig['id']}")
            return ig["id"]
    sys.exit("Instagram hesap kimligi bulunamadi. IG_USER_ID sirrini ekleyin.")


def refresh_token(token):
    """Haftada bir anahtari yeniler (60 gunluk sure bastan baslar)."""
    if not is_ig_token(token):
        return  # sistem kullanicisi anahtari suresiz, yenileme gerekmez
    if dt.date.today().weekday() != 0 and not os.environ.get("FORCE_REFRESH"):
        return
    data = get(f"{API}/refresh_access_token", grant_type="ig_refresh_token", access_token=token)
    new = data.get("access_token")
    days = int(data.get("expires_in", 0)) // 86400
    print(f"Anahtar yenilendi, kalan sure ~{days} gun.")
    if new and new != token:
        pat = os.environ.get("GH_PAT")
        repo = os.environ.get("GITHUB_REPOSITORY")
        if not pat or not repo:
            print("UYARI: yeni anahtar farkli ama GH_PAT yok; IG_TOKEN sirrini elle guncelleyin.")
            return
        subprocess.run(
            ["gh", "secret", "set", "IG_TOKEN", "--repo", repo],
            input=new.encode(), check=True, env={**os.environ, "GH_TOKEN": pat},
        )
        print("IG_TOKEN sirri guncellendi.")


def save_image(url, path):
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    im = Image.open(io.BytesIO(r.content)).convert("RGB")
    w, h = im.size
    s = min(w, h)  # kare kirp (ortadan)
    im = im.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2))
    im = im.resize((SIZE, SIZE), Image.LANCZOS)
    im.save(path, "WEBP", quality=78, method=6)


def main():
    token = os.environ.get("IG_TOKEN")
    if not token:
        sys.exit("IG_TOKEN tanimli degil.")
    refresh_token(token)

    fields = "id,caption,media_type,media_url,thumbnail_url,permalink,timestamp"
    if is_ig_token(token):
        base = f"{API}/me"
    else:
        base = f"{FB_API}/{find_ig_user(token)}"
    me = get(base, fields="username", access_token=token)
    media = get(
        f"{base}/media",
        fields=fields,
        limit=COUNT + 4,
        access_token=token,
    ).get("data", [])

    IMG.mkdir(parents=True, exist_ok=True)
    posts, keep = [], set()
    for m in media:
        src = m.get("thumbnail_url") if m.get("media_type") == "VIDEO" else m.get("media_url")
        if not src:
            continue
        name = f"{m['id']}.webp"
        path = IMG / name
        if not path.exists():
            try:
                save_image(src, path)
            except Exception as e:  # tek gorsel hatasi tum akisi durdurmasin
                print(f"Gorsel atlandi {m['id']}: {e}")
                continue
        keep.add(name)
        cap = (m.get("caption") or "").strip().split("\n")[0][:140]
        posts.append({
            "id": m["id"],
            "type": m.get("media_type"),
            "img": f"img/{name}",
            "link": m.get("permalink"),
            "caption": cap,
            "date": m.get("timestamp"),
        })
        if len(posts) >= COUNT:
            break

    for f in IMG.glob("*.webp"):  # eski gorselleri temizle
        if f.name not in keep:
            f.unlink()

    out = {
        "username": me.get("username"),
        "updated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "posts": posts,
    }
    old = None
    fj = DOCS / "feed.json"
    if fj.exists():
        old = json.loads(fj.read_text(encoding="utf-8"))
    if old and old.get("posts") == posts:
        print("Yeni gonderi yok, dosya degismedi.")
        return
    fj.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(posts)} gonderi yazildi.")


if __name__ == "__main__":
    main()
