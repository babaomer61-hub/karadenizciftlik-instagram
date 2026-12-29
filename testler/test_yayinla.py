"""Sahte Instagram ve gercek bir gecici git deposuyla calisir; internete cikmaz."""
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import yayinla as y  # noqa: E402

ANAHTAR = "EAAgizli"


class Yanit:
    def __init__(self, veri, kod=200):
        self.veri, self.status_code, self.text = veri, kod, json.dumps(veri)

    def json(self):
        return self.veri


class SahteMeta:
    """Graph API'nin kullandigimiz kismi: taslak ac, durum sor, yayinla."""

    def __init__(self):
        self.taslak, self.yayin, self.istekler, self.yuklenen = {}, [], [], []
        self.eski, self.kota, self.yayin_hatasi = [], 0, None

    def request(self, yontem, adres, timeout=None, params=None, data=None):
        veri = params or data or {}
        yol = adres.removeprefix(y.GRAPH + "/")
        self.istekler.append((yontem, yol, veri))
        if yol == "1/content_publishing_limit":
            return Yanit({"data": [{"quota_usage": self.kota, "config": {"quota_total": 100}}]})
        if yol == "1/media" and yontem == "GET":
            return Yanit({"data": self.eski})
        if yol == "1/media":
            kimlik = f"t{len(self.taslak) + 1}"
            self.taslak[kimlik] = {"kod": "FINISHED", **veri}
            return Yanit({"id": kimlik})
        if yol == "1/media_publish":
            t = self.taslak[veri["creation_id"]]
            if self.yayin_hatasi == "once":
                return Yanit({"error": {"code": 2, "message": f"gecici {ANAHTAR}"}}, 500)
            assert t["kod"] == "FINISHED", "ayni taslak iki kez yayinlandi"
            t["kod"] = "PUBLISHED"
            self.yayin.append(t)
            if self.yayin_hatasi == "sonra":
                raise y.requests.ConnectionError("koptu")
            return Yanit({"id": f"m{len(self.yayin)}"})
        if yol in self.taslak:
            return Yanit({"status_code": self.taslak[yol]["kod"]})
        return Yanit({"permalink": f"https://instagram.com/p/{yol}/"})

    def post(self, adres, data=None, headers=None, timeout=None):
        self.yuklenen.append((adres, len(data.read()), headers))
        return Yanit({"success": True})


class Test(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        uzak, self.kok = Path(t.name, "uzak.git"), Path(t.name, "is").resolve()
        self.sh("git", "init", "-q", "--bare", "-b", "main", str(uzak), cwd=t.name)
        self.sh("git", "clone", "-q", str(uzak), str(self.kok), cwd=t.name)
        self.sh("git", "config", "user.name", "t")
        self.sh("git", "config", "user.email", "t@t")
        self.sh("git", "checkout", "-q", "-B", "main")
        medya = self.kok / "yayin" / "medya"
        medya.mkdir(parents=True)
        Image.new("RGB", (1080, 1350)).save(medya / "a.jpg")
        Image.new("RGB", (1080, 1920)).save(medya / "h.jpg")
        Image.new("RGB", (1080, 1350)).save(medya / "a.png")
        (medya / "v.mp4").write_bytes(b"x" * 1000)
        self.saat = dt.datetime(2027, 1, 28, 11, 0, tzinfo=y.TR)
        self.meta, self.uyari, self.beklerken, self.devir = SahteMeta(), [], None, []
        for p in (mock.patch.object(y, "KOK", self.kok), mock.patch.object(y.requests, "post", self.meta.post),
                  mock.patch.object(y, "simdi", lambda: self.saat),
                  mock.patch.dict(os.environ, {"GITHUB_REPOSITORY": "k/d"})):
            p.start()
            self.addCleanup(p.stop)

    def sh(self, *a, cwd=None):
        return subprocess.run(a, cwd=cwd or self.kok, check=True, capture_output=True, text=True).stdout

    def plan(self, *k, durum=None):
        (self.kok / "yayin/plan.json").write_text(json.dumps(k))
        if durum is not None:
            (self.kok / "yayin/durum.json").write_text(json.dumps(durum))
        self.sh("git", "add", "-A")
        self.sh("git", "commit", "-q", "-m", "plan")
        self.sh("git", "push", "-q", "-u", "origin", "main")

    def bekle(self, sn):
        self.saat += dt.timedelta(seconds=sn)
        if self.beklerken:
            self.beklerken()

    def calistir(self):
        ig = y.Instagram(ANAHTAR, "1", self.bekle)
        ig.s = self.meta
        self.y = y.Yayinci(ig, y.Depo(), self.bekle, lambda: self.saat, lambda b, m: self.uyari.append((b, m)),
                           lambda: self.devir.append(self.saat))
        self.y.calistir()
        return json.loads(self.sh("git", "show", "origin/main:yayin/durum.json") or "{}")

    HIKAYE = {"id": "h", "saat": "2027-01-28 12:00", "tur": "HIKAYE", "medya": ["yayin/medya/h.jpg"]}
    REELS = {"id": "r", "saat": "2027-01-28 12:00", "tur": "REELS", "medya": ["yayin/medya/v.mp4"],
             "metin": "Kuymak\n\n#kuymak", "kapak_ms": 1700, "yapay_zeka": True}
    KAYDIRMALI = {"id": "k", "saat": "2027-01-28 12:00", "tur": "KAYDIRMALI", "metin": "Üç kare",
                  "medya": ["yayin/medya/a.jpg"] * 3}

    def test_hikaye_tam_saatinde_cikar(self):
        self.plan(self.HIKAYE)
        d = self.calistir()
        self.assertEqual(d["h"]["durum"], "yayinlandi")
        self.assertEqual(d["h"]["zaman"], "2027-01-28T12:00:00+03:00")
        t, = self.meta.yayin
        self.assertEqual(t["media_type"], "STORIES")
        self.assertRegex(t["image_url"], r"^https://raw.githubusercontent.com/k/d/[0-9a-f]{40}/yayin/medya/h.jpg$")

    def test_reels_alanlari_ve_yukleme(self):
        self.plan(self.REELS)
        self.calistir()
        t, = self.meta.yayin
        self.assertEqual((t["media_type"], t["thumb_offset"], t["is_ai_generated"], t["share_to_feed"], t["caption"]),
                         ("REELS", "1700", "true", "true", "Kuymak\n\n#kuymak"))
        adres, boyut, bas = self.meta.yuklenen[0]
        self.assertTrue(adres.startswith("https://rupload.facebook.com/ig-api-upload/"))
        self.assertEqual((boyut, bas["file_size"]), (1000, "1000"))

    def test_kaydirmali(self):
        self.plan(self.KAYDIRMALI)
        self.calistir()
        t, = self.meta.yayin
        self.assertEqual((t["media_type"], t["children"], t["caption"]), ("CAROUSEL", "t1,t2,t3", "Üç kare"))

    def test_ayni_saatteki_iki_paylasim_da_cikar(self):
        self.plan(self.HIKAYE, self.REELS)
        self.calistir()
        self.assertEqual(len(self.meta.yayin), 2)

    def test_erken_ise_beklemez(self):
        self.saat -= dt.timedelta(hours=40)
        once = self.saat
        self.plan(self.HIKAYE, durum={})
        self.calistir()
        self.assertEqual((self.meta.istekler, self.saat, self.devir), ([], once, []))

    def test_nobet_devredilerek_saatinde_cikar(self):
        """GitHub 35 saat boyunca tek calisma baslatsa da paylasim saatinde cikar."""
        self.saat -= dt.timedelta(hours=34)
        self.plan(self.HIKAYE, durum={})
        for tur in range(1, 12):
            basla, onceki = self.saat, len(self.devir)
            d = self.calistir()
            self.assertLess((self.saat - basla).total_seconds(), 340 * 60)
            if len(self.devir) == onceki:
                break
        self.assertGreater(tur, 5)
        self.assertEqual((d["h"]["zaman"], len(self.meta.yayin)), ("2027-01-28T12:00:00+03:00", 1))

    def test_devir_sirasinda_yakin_paylasim_beklenir(self):
        self.saat -= dt.timedelta(hours=4)  # 07:00, sure 11:30'da dolar, paylasim 12:00'de
        self.plan(self.HIKAYE)
        self.assertEqual(self.calistir()["h"]["zaman"], "2027-01-28T12:00:00+03:00")
        self.assertEqual(self.devir, [])

    def test_devir_istegi(self):
        with mock.patch.object(y.requests, "post", return_value=Yanit({}, 204)) as p:
            y.devret()
        self.assertTrue(p.call_args.args[0].endswith("/repos/k/d/actions/workflows/yayin.yml/dispatches"))
        with mock.patch.object(y.requests, "post", return_value=Yanit({}, 403)), mock.patch.object(y.time, "sleep"):
            self.assertRaises(y.Hata, y.devret)

    def test_ikinci_calisma_yeniden_paylasmaz(self):
        self.plan(self.HIKAYE)
        self.calistir()
        self.calistir()
        self.assertEqual(len(self.meta.yayin), 1)

    def test_yanit_kaybolursa_yeniden_paylasmaz(self):
        self.meta.yayin_hatasi = "sonra"
        self.plan(self.HIKAYE)
        self.assertEqual(self.calistir()["h"]["durum"], "yayinlandi")
        self.assertEqual((len(self.meta.yayin), self.uyari), (1, []))

    def test_yarida_kalan_calisma_cikmissa_yeniden_paylasmaz(self):
        self.meta.taslak["t1"] = {"kod": "PUBLISHED"}
        self.plan(self.HIKAYE, durum={"h": {"durum": "hazir", "taslak": "t1", "ozet": y.ozet(self.HIKAYE)}})
        self.assertEqual(self.calistir()["h"]["durum"], "yayinlandi")
        self.assertEqual(self.meta.yayin, [])

    def test_yarida_kalan_hazir_taslak_kullanilir(self):
        self.meta.taslak["t1"] = {"kod": "FINISHED"}
        self.plan(self.HIKAYE, durum={"h": {"durum": "hazir", "taslak": "t1", "ozet": y.ozet(self.HIKAYE)}})
        self.calistir()
        self.assertEqual((len(self.meta.yayin), len(self.meta.taslak)), (1, 1))

    def test_metricool_ayni_metni_paylastiysa_atlar(self):
        self.meta.eski = [{"caption": "Kuymak \n\n#kuymak", "permalink": "L", "timestamp": "2027-01-28T07:00:00+0000"}]
        self.plan(self.REELS)
        self.assertIn("L", self.calistir()["r"]["not"])
        self.assertEqual(self.meta.yayin, [])

    def test_gecici_hatada_uc_kez_dener_sonra_bildirir(self):
        self.meta.yayin_hatasi = "once"
        self.plan(self.HIKAYE)
        d = self.calistir()
        self.assertEqual((d["h"]["durum"], d["h"]["deneme"], len(self.uyari)), ("basarisiz", 3, 1))
        self.assertTrue(self.y.sorun)
        self.assertNotIn(ANAHTAR, json.dumps(d) + str(self.uyari))

    def test_gecici_hata_duzelirse_cikar(self):
        self.meta.yayin_hatasi = "once"

        def duzelt():
            if self.saat > dt.datetime(2027, 1, 28, 12, 1, tzinfo=y.TR):
                self.meta.yayin_hatasi = None
        self.beklerken = duzelt
        self.plan(self.HIKAYE)
        self.assertEqual(self.calistir()["h"]["durum"], "yayinlandi")
        self.assertEqual((len(self.meta.yayin), self.uyari), (1, []))

    def test_cok_gecikirse_cikmaz_bildirir(self):
        self.saat += dt.timedelta(hours=8)
        self.plan(self.HIKAYE)
        self.assertEqual(self.calistir()["h"]["durum"], "kacti")
        self.assertEqual((self.meta.yayin, len(self.uyari)), ([], 1))

    def test_biraz_gecikirse_cikar(self):
        self.saat += dt.timedelta(hours=3)
        self.plan(self.HIKAYE)
        self.calistir()
        self.assertEqual(len(self.meta.yayin), 1)

    def test_beklerken_iptal_edilirse_cikmaz(self):
        self.plan(self.HIKAYE)

        def iptal():
            if self.meta.taslak and self.beklerken:  # taslak acildiktan sonra, son anda
                self.beklerken = None
                self.plan({**self.HIKAYE, "aktif": False})
        self.beklerken = iptal
        self.calistir()
        self.assertIsNone(self.beklerken)
        self.assertEqual(self.meta.yayin, [])

    def test_depoya_yazilamazsa_yayinlamaz(self):
        self.plan(self.HIKAYE)
        self.sh("git", "remote", "set-url", "--push", "origin", "/yok")
        with self.assertRaises(y.Hata), mock.patch.object(y.time, "sleep"):
            self.calistir()
        self.assertEqual(self.meta.yayin, [])

    def test_instagram_siniri_doluysa_yayinlamaz(self):
        self.meta.kota = 100
        self.plan(self.HIKAYE)
        self.assertEqual(self.calistir()["h"]["durum"], "basarisiz")

    def test_ayni_uyari_acikken_ikincisi_acilmaz(self):
        with mock.patch.dict(os.environ, {"GITHUB_TOKEN": "g"}), \
                mock.patch.object(y.requests, "get", lambda *a, **k: Yanit([{"title": "Plan hatali"}])), \
                mock.patch.object(y.requests, "post", return_value=Yanit({}, 201)) as post:
            y.bildir("Plan hatali", "m")
            post.assert_not_called()
            y.bildir("Baska", "m")
            self.assertEqual(post.call_args.kwargs["json"]["assignees"], ["k"])

    def test_denetim_hatalari_yakalar(self):
        def tek(**k):
            return y.dogrula([{**self.REELS, **k}])
        self.assertEqual(y.dogrula([self.HIKAYE, self.REELS, self.KAYDIRMALI]), [])
        for k in ({"saat": "28.01.2027"}, {"tur": "VIDEO"}, {"medya": ["yayin/medya/yok.mp4"]}, {"medya": []},
                  {"medya": ["scripts/x.mp4"]}, {"medya": ["yayin/medya/../../x.mp4"]}, {"id": "Boşluk var"},
                  {"metin": "a" * 2201}, {"metin": "#a " * 31}, {"tür": 1}, {"tur": "HIKAYE", "kapak_ms": None},
                  {"tur": "GONDERI", "kapak_ms": None, "medya": ["yayin/medya/a.png"]},
                  {"tur": "GONDERI", "kapak_ms": None, "medya": ["yayin/medya/h.jpg"]}):
            self.assertTrue(tek(**k), k)
        self.assertTrue(y.dogrula([self.REELS, self.REELS]))


if __name__ == "__main__":
    unittest.main()
