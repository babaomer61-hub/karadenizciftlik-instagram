"""yayin/plan.json'daki paylasimlari saati gelince Instagram'a gonderir.

Komutlar:
  dogrula   Plani ve dosyalari denetler, Instagram'a baglanmaz.
  kontrol   Anahtarin paylasim izni var mi bakar, hicbir sey paylasmaz.
  calistir  Yaklasan paylasimlari bekler, hazirlar ve saatinde yayinlar.

Cift paylasim nasil onlenir: Instagram'daki taslagin (container) kimligi yayin
komutundan ONCE yayin/durum.json ile depoya yazilir. Is yarida kesilirse sonraki
calisma ayni taslagin PUBLISHED olup olmadigina bakar, yenisini acmaz.

Ortam: IG_TOKEN, IG_USER_ID, GITHUB_REPOSITORY; hata bildirimi icin GITHUB_TOKEN.
"""
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
from PIL import Image

SURUM = "v26.0"
GRAPH = f"https://graph.facebook.com/{SURUM}"
RUPLOAD = f"https://rupload.facebook.com/ig-api-upload/{SURUM}"
KOK = Path(__file__).resolve().parent.parent
TR = ZoneInfo("Europe/Istanbul")
TURLER = {"REELS", "HIKAYE", "GONDERI", "KAYDIRMALI"}
ALANLAR = {"id", "saat", "tur", "medya", "metin", "kapak", "kapak_ms", "yapay_zeka", "en_gec_dk", "aktif"}
VIDEO = (".mp4", ".mov")

NOBET = 36 * 3600         # bu kadar yakin paylasim varsa calisma acik kalir, suresi dolunca yenisini baslatir
EN_UZUN = 4.5 * 3600      # calisma bu kadar bekledikten sonra nobeti devreder (is akisi siniri 350 dk)
UZATMA = 40 * 60          # devir aninda bu kadar yakin paylasim varsa once o yayinlanir
HAZIRLIK = 10 * 60        # taslak yayindan bu kadar once acilir
TAZELEME = 10 * 60        # beklerken plan bu aralikla yeniden okunur
GECIKME_DK = 360          # saati bundan fazla gecen paylasim kendiliginden cikmaz
DENEME = 3
BITMIS = {"yayinlandi", "basarisiz", "kacti"}


class Hata(Exception):
    pass


class PlanDegisti(Exception):
    pass


def simdi():
    return dt.datetime.now(TR)


def yaz(*a):
    print(f"[{simdi():%d.%m %H:%M:%S}]", *a, flush=True)


# ---------- plan ve durum ----------

def oku(ad, varsayilan):
    p = KOK / "yayin" / ad
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else varsayilan


def saat(k):
    return dt.datetime.strptime(k["saat"], "%Y-%m-%d %H:%M").replace(tzinfo=TR)


def ozet(k):
    return hashlib.sha256(json.dumps(k, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def video_mu(yol):
    return yol.split("?")[0].lower().endswith(VIDEO)


def dogrula(plan):
    """Plandaki hatalarin listesini dondurur."""
    hatalar, kimlikler = [], set()
    for i, k in enumerate(plan):
        ad = k.get("id") or f"{i + 1}. kayit"

        def h(m):
            hatalar.append(f"{ad}: {m}")

        if not re.fullmatch(r"[a-z0-9-]+", k.get("id") or ""):
            h("id yalniz kucuk harf, rakam ve tire icerebilir")
        if k.get("id") in kimlikler:
            h("ayni id iki kez var")
        kimlikler.add(k.get("id"))
        if set(k) - ALANLAR:
            h(f"bilinmeyen alan: {', '.join(sorted(set(k) - ALANLAR))}")
        try:
            saat(k)
        except (KeyError, ValueError, TypeError):
            h("saat 'YYYY-AA-GG SS:DD' biciminde olmali (Turkiye saati)")
        tur, medya, metin = k.get("tur"), k.get("medya") or [], k.get("metin") or ""
        if tur not in TURLER:
            h(f"tur {', '.join(sorted(TURLER))} olmali")
        if not isinstance(medya, list) or not all(isinstance(m, str) for m in medya):
            h("medya bir liste olmali")
            continue
        if tur == "KAYDIRMALI" and not 2 <= len(medya) <= 10:
            h("kaydirmali gonderide 2-10 dosya olmali")
        if tur != "KAYDIRMALI" and len(medya) != 1:
            h("tek dosya olmali")
        if tur == "REELS" and not all(map(video_mu, medya)):
            h("Reels dosyasi mp4 ya da mov olmali")
        if tur == "GONDERI" and any(map(video_mu, medya)):
            h("GONDERI tek gorseldir, video icin REELS kullanin")
        if tur == "HIKAYE" and metin:
            h("hikayeye Instagram metin eklemiyor, metin bos olmali")
        if len(metin) > 2200 or len(re.findall(r"#\w+", metin)) > 30 or len(re.findall(r"(?<!\w)@\w", metin)) > 20:
            h("metin siniri: 2.200 karakter, 30 etiket, 20 bahsetme")
        if (k.get("kapak") or k.get("kapak_ms") is not None) and tur != "REELS":
            h("kapak yalniz Reels icindir")
        for m in medya + ([k["kapak"]] if k.get("kapak") else []):
            for s in dosya_hatasi(m, tur, m == k.get("kapak")):
                h(f"{m}: {s}")
    return hatalar


def dosya_hatasi(yol, tur, kapak):
    if yol.startswith("https://"):
        return
    p = (KOK / yol).resolve()
    if KOK / "yayin" / "medya" not in p.parents:
        yield "dosya yayin/medya icinde ya da https adresi olmali"
        return
    if not p.is_file():
        yield "dosya yok"
        return
    boyut = p.stat().st_size / 1e6
    if video_mu(yol):
        if kapak:
            yield "kapak JPEG olmali"
        if boyut > (100 if tur == "HIKAYE" else 300):
            yield f"video cok buyuk ({boyut:.0f} MB)"
        return
    try:
        with Image.open(p) as im:
            bicim, (w, g) = im.format, im.size
    except OSError:
        yield "gorsel acilamadi"
        return
    if bicim != "JPEG":
        yield f"Instagram yalniz JPEG alir, bu {bicim}"
    if boyut > 8:
        yield f"gorsel 8 MB'tan buyuk ({boyut:.1f} MB)"
    if tur in ("GONDERI", "KAYDIRMALI") and not 0.8 - 0.005 <= w / g <= 1.91 + 0.005:
        yield f"oran 4:5 ile 1,91:1 arasinda olmali ({w}x{g})"


# ---------- depo ----------

class Depo:
    def git(self, *a, kontrol=True):
        r = subprocess.run(["git", *a], cwd=KOK, capture_output=True, text=True, timeout=180)
        if kontrol and r.returncode:
            raise Hata(f"git {a[0]} olmadi: {r.stderr.strip()[-300:]}")
        return r.stdout.strip()

    def tazele(self):
        self.git("pull", "--rebase", "--quiet")

    def commit(self):
        return self.git("rev-parse", "HEAD")

    def durum_yaz(self, durum, mesaj):
        """Durumu depoya yazar. Gonderilemezse hata verir: yazilmadan yayin yapilmaz."""
        p = KOK / "yayin" / "durum.json"
        p.write_text(json.dumps(durum, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        self.git("add", "yayin/durum.json")
        if not self.git("status", "--porcelain", "yayin/durum.json"):
            return
        self.git("commit", "-q", "-m", f"Yayin: {mesaj}")
        for i in range(4):
            try:
                self.git("push", "--quiet")
                return
            except Hata:
                if i == 3:
                    raise
                time.sleep(2 ** i)
                self.tazele()


# ---------- Instagram ----------

class Instagram:
    def __init__(self, token, hesap, bekle=time.sleep):
        self.token, self.hesap, self.bekle = token, hesap, bekle
        self.s = requests.Session()
        self.s.headers["Authorization"] = f"Bearer {token}"

    def temiz(self, metin):
        return str(metin).replace(self.token, "***")

    def istek(self, yontem, yol, **veri):
        try:
            r = self.s.request(yontem, f"{GRAPH}/{yol}", timeout=90,
                               **{"params" if yontem == "GET" else "data": veri})
            j = r.json()
        except (requests.RequestException, ValueError) as e:
            raise Hata(self.temiz(f"Instagram'a ulasilamadi: {type(e).__name__}")) from None
        if r.status_code != 200 or "error" in j:
            e = j.get("error") or {}
            m = e.get("error_user_msg") or e.get("message") or ""
            raise Hata(self.temiz(f"Instagram hatasi {e.get('code', r.status_code)}/{e.get('error_subcode', '-')}: {m}"[:400]))
        return j

    def kota(self):
        d = self.istek("GET", f"{self.hesap}/content_publishing_limit", fields="quota_usage,config")
        d = (d.get("data") or [{}])[0]
        return d.get("quota_usage", 0), (d.get("config") or {}).get("quota_total")

    def dosya_yukle(self, kimlik, yol):
        p = KOK / yol
        try:
            with p.open("rb") as f:
                r = requests.post(f"{RUPLOAD}/{kimlik}", data=f, timeout=600, headers={
                    "Authorization": f"OAuth {self.token}", "offset": "0", "file_size": str(p.stat().st_size)})
            tamam = r.status_code == 200 and r.json().get("success")
        except (requests.RequestException, ValueError) as e:
            raise Hata(f"Video yuklenemedi: {type(e).__name__}") from None
        if not tamam:
            raise Hata(self.temiz(f"Video yuklenemedi ({r.status_code}): {r.text[:300]}"))

    def medya_ac(self, yol, adres, **alanlar):
        """Tek dosya icin taslak acar. Yerel video dogrudan yuklenir, gorselin adresi verilir."""
        if not video_mu(yol):
            return self.istek("POST", f"{self.hesap}/media", image_url=adres(yol), **alanlar)["id"]
        alanlar.setdefault("media_type", "VIDEO")
        if yol.startswith("https://"):
            return self.istek("POST", f"{self.hesap}/media", video_url=yol, **alanlar)["id"]
        kimlik = self.istek("POST", f"{self.hesap}/media", upload_type="resumable", **alanlar)["id"]
        self.dosya_yukle(kimlik, yol)
        return kimlik

    def hazirla(self, k, adres):
        ortak = {}
        if k.get("metin"):
            ortak["caption"] = k["metin"]
        if k.get("yapay_zeka"):
            ortak["is_ai_generated"] = "true"
        if k["tur"] == "KAYDIRMALI":
            parcalar = [self.medya_ac(m, adres, is_carousel_item="true") for m in k["medya"]]
            for p in parcalar:
                self.hazir_bekle(p)
            kimlik = self.istek("POST", f"{self.hesap}/media", media_type="CAROUSEL",
                                children=",".join(parcalar), **ortak)["id"]
        else:
            if k["tur"] == "HIKAYE":
                ortak["media_type"] = "STORIES"
            if k["tur"] == "REELS":
                ortak.update(media_type="REELS", share_to_feed="true")
                if k.get("kapak"):
                    ortak["cover_url"] = adres(k["kapak"])
                elif k.get("kapak_ms") is not None:
                    ortak["thumb_offset"] = str(k["kapak_ms"])
            kimlik = self.medya_ac(k["medya"][0], adres, **ortak)
        self.hazir_bekle(kimlik)
        return kimlik

    def taslak_durumu(self, kimlik):
        d = self.istek("GET", kimlik, fields="status_code,status")
        return d.get("status_code"), d.get("status")

    def hazir_bekle(self, kimlik):
        for _ in range(40):
            kod, ayrinti = self.taslak_durumu(kimlik)
            if kod in ("FINISHED", "PUBLISHED"):
                return
            if kod in ("ERROR", "EXPIRED"):
                raise Hata(self.temiz(f"Instagram dosyayi isleyemedi: {ayrinti or kod}"))
            self.bekle(15)
        raise Hata("Instagram dosyayi 10 dakikada isleyemedi")

    def yayinla(self, kimlik):
        return self.istek("POST", f"{self.hesap}/media_publish", creation_id=kimlik)["id"]

    def baglanti(self, medya_id):
        try:
            return self.istek("GET", medya_id, fields="permalink").get("permalink")
        except Hata:
            return None

    def ayni_metin(self, k):
        """Ayni metin son 3 gunde baska bir yoldan (or. Metricool) paylasildiysa baglantisini verir."""
        if not k.get("metin"):
            return None
        sinir = simdi() - dt.timedelta(days=3)
        d = self.istek("GET", f"{self.hesap}/media", fields="caption,permalink,timestamp", limit=25)
        for m in d.get("data", []):
            t = dt.datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z")
            if t > sinir and (m.get("caption") or "").split() == k["metin"].split():
                return m.get("permalink") or m.get("id") or "var"
        return None


# ---------- yayin ----------

def bildir(baslik, metin):
    """GitHub'da kayit acar; GitHub depo sahibine e-posta gonderir."""
    yaz("BILDIRIM:", baslik, "-", metin)
    anahtar, depo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not anahtar or not depo:
        return
    adres, bas = f"https://api.github.com/repos/{depo}/issues", {"Authorization": f"Bearer {anahtar}"}
    try:
        acik = requests.get(adres, timeout=30, headers=bas, params={"state": "open", "per_page": 100})
        if acik.status_code == 200 and any(i["title"] == baslik for i in acik.json()):
            return  # ayni uyari zaten acik, her calismada e-posta gitmesin
        r = requests.post(adres, timeout=30, headers=bas,
                          json={"title": baslik, "body": metin, "assignees": [depo.split("/")[0]]})
        if r.status_code != 201:
            yaz("Bildirim acilamadi:", r.status_code)
    except requests.RequestException as e:
        yaz("Bildirim acilamadi:", type(e).__name__)


def devret():
    """Ayni is akisini yeniden baslatir; yeni calisma bu bitince sirasini alir."""
    adres = f"https://api.github.com/repos/{os.environ.get('GITHUB_REPOSITORY')}/actions/workflows/yayin.yml/dispatches"
    neden = ""
    for i in range(3):
        try:
            r = requests.post(adres, timeout=30, json={"ref": "main"},
                              headers={"Authorization": f"Bearer {os.environ.get('GITHUB_TOKEN')}"})
            if r.status_code in (200, 204):
                return
            neden = f"GitHub yaniti {r.status_code}"
        except requests.RequestException as e:
            neden = type(e).__name__
        time.sleep(5 * (i + 1))
    raise Hata(f"Sonraki calisma baslatilamadi: {neden}")


class Yayinci:
    def __init__(self, ig, depo, bekle=time.sleep, an=simdi, bildir=bildir, devret=devret):
        self.ig, self.depo, self.bekle, self.an, self.bildir, self.devret = ig, depo, bekle, an, bildir, devret
        self.sorun = False

    def yukle(self):
        self.depo.tazele()
        self.plan = [k for k in oku("plan.json", []) if k.get("aktif", True)]
        self.durum = oku("durum.json", {})

    def kaydet(self, k, mesaj, **alan):
        d = self.durum.setdefault(k["id"], {})
        d.update(alan, zaman=self.an().isoformat(timespec="seconds"))
        self.depo.durum_yaz(self.durum, f"{k['id']} {mesaj}")

    def adres(self, yol):
        if yol.startswith("https://"):
            return yol
        return f"https://raw.githubusercontent.com/{os.environ['GITHUB_REPOSITORY']}/{self.depo.commit()}/{yol}"

    def bekleyen(self):
        k = [k for k in self.plan if self.durum.get(k["id"], {}).get("durum") not in BITMIS]
        return min(k, key=saat, default=None)

    def calistir(self):
        basla = self.an()
        while True:
            self.yukle()
            hatalar = dogrula(self.plan)
            if hatalar:
                self.sorun = True
                self.bildir("Instagram plani hatali, paylasim durdu", "\n".join(hatalar))
                return
            k = self.bekleyen()
            if not k:
                yaz("Bekleyen paylasim yok.")
                return
            kalan = (saat(k) - self.an()).total_seconds()
            gecen = (self.an() - basla).total_seconds()
            if kalan > NOBET:
                yaz(f"Siradaki: {k['id']}, {k['saat']}. Henuz erken.")
                return
            if gecen >= EN_UZUN and kalan > UZATMA:
                self.devret()
                yaz(f"{k['id']} icin nobet sonraki calismaya devredildi.")
                return
            if kalan > HAZIRLIK:
                yaz(f"{k['id']} bekleniyor, {kalan / 60:.0f} dk var.")
                self.bekle(min(kalan - HAZIRLIK, TAZELEME))
                continue
            try:
                self.isle(k)
            except PlanDegisti:
                yaz(f"{k['id']} planda degisti, yeniden okunuyor.")
            except Hata as e:
                self.basarisiz(k, e)

    def basarisiz(self, k, e):
        n = self.durum.get(k["id"], {}).get("deneme", 0) + 1
        yaz(f"{k['id']} deneme {n}: {e}")
        if n < DENEME:
            self.kaydet(k, f"deneme {n} olmadi", durum="bekliyor", deneme=n, hata=str(e))
            self.bekle(120 * n)
            return
        self.sorun = True
        self.kaydet(k, "paylasilamadi", durum="basarisiz", deneme=n, hata=str(e))
        self.bildir(f"Instagram paylasimi cikmadi: {k['id']}",
                    f"{k['saat']} paylasimi {n} denemede cikmadi.\n\nSebep: {e}\n\n"
                    "Elle paylasmadan once Instagram'da cikip cikmadigina bakin.")

    def bitti(self, k, taslak, medya_id=None, not_=None):
        link = self.ig.baglanti(medya_id) if medya_id else None
        self.kaydet(k, "yayinlandi", durum="yayinlandi", taslak=taslak, medya=medya_id, link=link, hata=None,
                    **({"not": not_} if not_ else {}))
        yaz(f"{k['id']} YAYINLANDI {link or ''}")

    def isle(self, k):
        d = self.durum.get(k["id"], {})
        taslak = d.get("taslak")
        if taslak:  # onceki calisma yarida kalmis olabilir
            kod, _ = self.ig.taslak_durumu(taslak)
            if kod == "PUBLISHED":
                return self.bitti(k, taslak, not_="Onceki calismada cikmis, yeniden paylasilmadi.")
            if kod != "FINISHED" or d.get("ozet") != ozet(k):
                taslak = None

        gec = (self.an() - saat(k)).total_seconds() / 60
        if gec > k.get("en_gec_dk", GECIKME_DK):
            self.sorun = True
            self.kaydet(k, "saati gecti", durum="kacti")
            self.bildir(f"Instagram paylasiminin saati gecti: {k['id']}",
                        f"{k['saat']} paylasimi {gec / 60:.1f} saat gecikti ve kendiliginden cikmadi. "
                        "Yeni saat vermek icin planda id ve saati degistirin.")
            return

        var = self.ig.ayni_metin(k)
        if var:
            return self.bitti(k, None, not_=f"Ayni metin zaten paylasilmis: {var}")

        if not taslak:
            kullanilan, toplam = self.ig.kota()
            if toplam and kullanilan >= toplam:
                raise Hata(f"Instagram'in 24 saatlik siniri dolu ({kullanilan}/{toplam})")
            taslak = self.ig.hazirla(k, self.adres)
            self.kaydet(k, "hazir", durum="hazir", taslak=taslak, ozet=ozet(k))
            yaz(f"{k['id']} hazir.")

        kalan = (saat(k) - self.an()).total_seconds()
        if kalan > 0:
            self.bekle(kalan)
        self.yukle()  # son anda iptal edildiyse ya da degistiyse cikmasin
        if not any(ozet(x) == ozet(k) for x in self.plan):
            raise PlanDegisti
        try:
            medya_id = self.ig.yayinla(taslak)
        except Hata:
            self.bekle(20)  # yanit kaybolmus olabilir: ciktiysa ikinci kez gonderme
            if self.ig.taslak_durumu(taslak)[0] == "PUBLISHED":
                return self.bitti(k, taslak)
            raise
        self.bitti(k, taslak, medya_id)


def main():
    komut = sys.argv[1] if len(sys.argv) > 1 else "dogrula"
    if komut == "dogrula":
        plan = oku("plan.json", [])
        hatalar = dogrula(plan)
        print("\n".join(hatalar) or f"Plan temiz: {len(plan)} paylasim.")
        sys.exit(bool(hatalar))
    token = os.environ.get("IG_TOKEN", "").strip()
    if not token.startswith("EAA"):
        sys.exit("IG_TOKEN yok ya da birlesik giris anahtari degil (EAA ile baslamali).")
    ig = Instagram(token, os.environ["IG_USER_ID"])
    if komut == "kontrol":
        try:
            kullanilan, toplam = ig.kota()
        except Hata as e:
            sys.exit(f"PAYLASIM IZNI YOK: {e}")
        print(f"Paylasim izni var. Son 24 saatte {kullanilan} paylasim, sinir {toplam}.")
    elif komut == "calistir":
        y = Yayinci(ig, Depo())
        try:
            y.calistir()
        except Hata as e:
            bildir("Instagram zamanlayicisi durdu", f"{e}\n\nSonraki calismada yeniden denenecek.")
            sys.exit(1)
        sys.exit(y.sorun)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
