"""Google Merchant Center icin ek urun kaynagi.

SoftTr'nin urun dosyasinda ek fotograf, marka, Google kategorisi ve urun turu bos
geliyor, basliklar da tamami buyuk harf. Bu betik eksikleri sitedeki urun
sayfalarindan tamamlar ve merchant/urun-ek.xml dosyasina yazar. Fiyat ve stok
bilerek yazilmaz: onlar her zaman SoftTr dosyasindan gelir.

Ikinci dosya merchant/dukkan-stok.xml, Arakli dukkaninin yerel envanteridir. Omer
sitede satilan urunlerin dukkanda da ayni fiyatla bulundugunu bildirdi (29 Aralik
2026). Fiyat yazilmadigi icin Google urunun internet fiyatini kullanir.

Kullanim: python scripts/google_urun_ek.py
"""
import html
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from xml.sax.saxutils import escape

KAYNAK = "https://www.karadenizciftlik.com/xmlexport/export.php?id=1&source=softtr"
GORSEL = "https://www.karadenizciftlik.com/img/products/"
HEDEF = Path(__file__).resolve().parent.parent / "merchant" / "urun-ek.xml"
STOK_HEDEF = HEDEF.with_name("dukkan-stok.xml")
MAGAZA_KODU = "17184509391979287845"   # Google Isletme Profili Yoneticisi'ndeki kod
# Hazir paketler yalniz internette satilir. Urun sayfasindaki "dukkanimizda stokta"
# satiri da ayni kurala bakar (KC KUSURSUZ blogu, urun()).
YALNIZ_INTERNET = re.compile(r"paket|kampanya")
G = "{http://base.google.com/ns/1.0}"
EN_COK_FOTO = 10

# Uzerinde buyuk yazi olan kart gorselleri Google kurallarina uymaz.
YAZILI_KART = re.compile(r"-4-[0-9a-f]{7}\.webp$")
YAZILI_TEK = ("tam-yagli-inek-peyniri-3-", "ihlamur-2-", "kurut-peyniri-2-")

# Google urun kategorisi: ilk eslesen kural gecerli.
# https://www.google.com/basepages/producttype/taxonomy-with-ids.en-US.txt
KATEGORI = [
    (r"paket", 136),              # Food Gift Baskets
    (r"tereyag|sade yag", 5827),                    # Butter & Margarine
    (r"peynir|cokelek", 429),                       # Cheese
    (r"sucuk|kavurma", 4628),                       # Meat
    (r"sirke", 2140),                               # Vinegar
    (r"salca", 6922),                               # Tomato Paste
    (r"kocari cay|mayis cay|ihlamur", 2073),       # Tea & Infusions
    (r"findik ezmesi|^tahin \d", 3965),             # Nut Butters
    (r"helva|pestil|kome|lokum", 4748),             # Candy & Chocolate
    (r"kurabiye", 2229),                            # Cookies
    (r"recel", 2188),                               # Jams & Jellies
    (r"pekmez", 4943),                              # Syrup
    (r"polen|macun|surub|ozu", 0),                  # emin olunmayan: Google secsin
    (r"bali", 4947),                                # Honey
    (r"eriste", 434),                               # Pasta & Noodles
    (r"tarhana", 2423),                             # Soups & Broths
    (r"misir unu", 2775),                           # Flour
    (r"bulgur|misir kirmasi", 431),                 # Grains, Rice & Cereal
    (r"fasulye|nohut|mercimek", 5796),              # Dry Beans
    (r"zeytin", 5760),                              # Olives & Capers
    (r"hurma|incir|kayisi|uzum", 1755),             # Dried Fruits
    (r"findik|ceviz|badem|fistik", 433),            # Nuts & Seeds
]

# Google, peynirlerde "Çeşit" bilgisinin yazilmasini istiyor. Ilk eslesen kural gecerli.
PEYNIR_CESIDI = [
    (r"eski kasar|tam olgunlastirilmis\s+kasar", "Eski kaşar"),
    (r"taze kasar", "Taze kaşar"),
    (r"telli", "Telli peynir"),
    (r"kolot", "Kolot peyniri"),
    (r"dil peyniri", "Dil peyniri"),
    (r"az tuzlu tulum", "Az tuzlu tulum peyniri"),
    (r"tulum", "Tulum peyniri"),
    (r"aho", "Aho (eski) peyniri"),
    (r"varil", "Varil peyniri"),
    (r"kurut", "Kurut (keş) peyniri"),
    (r"minci", "Minci (çökelek)"),
    (r"inek peyniri", "İnek peyniri (sert)"),
]


def sade(s):
    s = s.replace("İ", "i").replace("I", "i").lower()
    return s.translate(str.maketrans("ıöüşğç", "iousgc")).replace("\u0307", "")


def indir(url, deneme=4):
    for n in range(deneme):
        try:
            istek = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (urun-ek)"})
            with urllib.request.urlopen(istek, timeout=40) as r:
                return r.read().decode("utf-8", "ignore")
        except OSError as hata:
            if n == deneme - 1:
                raise
            print("yeniden deneniyor:", url, hata, file=sys.stderr)
            time.sleep(3 * (n + 1))


def fotograflar(sayfa, ana):
    adlar = re.findall(r'<img src="\.\./\.\./img/products/([^"/]+)"', sayfa)
    return [
        a for a in dict.fromkeys(adlar)
        if a != ana and not YAZILI_KART.search(a) and not a.startswith(YAZILI_TEK)
    ][:EN_COK_FOTO]


def baslik(sayfa):
    m = re.search(r"<title>(.*?)</title>", sayfa, re.S)
    b = html.unescape(m[1]).strip() if m else ""
    b = re.sub(r"\s*[-|–]\s*Karadeniz Çiftlik$", "", b)
    b = re.sub(r"\s+Fiyat(ı|ları)\b", "", b)          # fiyat sozu urun basligina girmez
    b = re.sub(r"\s*–?\s*(Kargo Bedava|Kampanyası)$", "", b)   # kampanya sozu de girmez
    return b if 5 < len(b) <= 150 else ""


def marka(ad):
    s = sade(ad)
    if "zuhre ana" in s:
        return "Zühre Ana"
    if "vatancay" in s:
        return "Vatançay"
    return "Karadeniz Çiftlik"


def kategori(ad):
    s = sade(ad)
    return next((k for desen, k in KATEGORI if re.search(desen, s)), 0)


def tur(etiket):
    kucuk = etiket.replace("İ", "i").replace("I", "ı").lower().replace("&", " & ")
    s = " ".join(k[:1].replace("i", "İ").upper() + k[1:] for k in kucuk.split())
    return s.replace(" Ve ", " ve ")


def urun(item):
    al = lambda e: (item.findtext(e) or "").strip()
    ad = al("title")
    ana = al(G + "image_link").rsplit("/", 1)[-1]
    sayfa = indir(al("link"))
    s = [f"<g:id>{escape(al(G + 'id'))}</g:id>"]
    b = baslik(sayfa)
    if b:
        s.append(f"<title>{escape(b)}</title>")
    s.append(f"<g:brand>{escape(marka(ad))}</g:brand>")
    k = kategori(ad)
    if k:
        s.append(f"<g:google_product_category>{k}</g:google_product_category>")
    if al(G + "custom_label_0"):
        s.append(f"<g:product_type>{escape(tur(al(G + 'custom_label_0')))}</g:product_type>")
    c = next((c for desen, c in PEYNIR_CESIDI if re.search(desen, sade(ad))), "") if k == 429 else ""
    if c:
        s.append("<g:product_detail><g:section_name>Genel</g:section_name>"
                 "<g:attribute_name>Çeşit</g:attribute_name>"
                 f"<g:attribute_value>{escape(c)}</g:attribute_value></g:product_detail>")
    fotolar = fotograflar(sayfa, ana)
    s += [f"<g:additional_image_link>{escape(GORSEL + a)}</g:additional_image_link>" for a in fotolar]
    return "<item>\n  " + "\n  ".join(s) + "\n</item>", len(fotolar)


def dukkan_stok(items):
    satirlar = [
        f"<item><g:id>{escape(i.findtext(G + 'id').strip())}</g:id>"
        f"<g:store_code>{MAGAZA_KODU}</g:store_code>"
        "<g:availability>in_stock</g:availability></item>"
        for i in items
        if (i.findtext(G + "availability") or "").strip().replace("_", " ") == "in stock"
        and not YALNIZ_INTERNET.search(i.findtext("link") or "")
    ]
    STOK_HEDEF.write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0">\n<channel>\n'
        "<title>Karadeniz Çiftlik Araklı dükkanı stok</title>\n"
        "<link>https://www.karadenizciftlik.com/</link>\n"
        "<description>Dükkanda satılan ürünler</description>\n"
        + "\n".join(satirlar) + "\n</channel>\n</rss>\n", encoding="utf-8")
    print(f"{len(satirlar)} urun dukkan stokuna yazildi.")


def main():
    items = list(ET.fromstring(indir(KAYNAK)).iter("item"))
    if len(items) < 50:
        sys.exit(f"Urun dosyasinda yalniz {len(items)} urun var, eski dosya korunuyor.")
    dukkan_stok(items)
    with ThreadPoolExecutor(3) as havuz:
        sonuc = list(havuz.map(urun, items))
    if sum(1 for _, n in sonuc if n) < len(items) // 2:
        sys.exit("Fotograflarin cogu okunamadi, eski dosya korunuyor.")
    HEDEF.write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0">\n<channel>\n'
        "<title>Karadeniz Çiftlik ek ürün bilgileri</title>\n"
        "<link>https://www.karadenizciftlik.com/</link>\n"
        "<description>Ek fotoğraf, marka ve kategori</description>\n"
        + "\n".join(x for x, _ in sonuc) + "\n</channel>\n</rss>\n", encoding="utf-8")
    print(f"{len(items)} urun, {sum(n for _, n in sonuc)} ek fotograf yazildi.")


if __name__ == "__main__":
    main()
