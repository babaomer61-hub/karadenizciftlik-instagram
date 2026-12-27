"""Kategori, yazı ve ürün metinlerinin sonuna eklenen bağlantı paragrafları. ek.json yazar."""
import json, pathlib
from uret import a, h, p
E = {
 "products_categories": {
  "68": p(f"Fındığı {a('findik5','500 gramlık')} ya da {a('findik1','1 kiloluk çifte kavrulmuş')} paketlerde, kırmadan saklamak isteyenler için de {a('kabuklu','kabuklu')} olarak satıyoruz. Fındıklı tatlı arayanlar {a('muska','muska pestile')} bakabilir."),
  "69": h("Çay yanına, sofraya ve hediyeye")
      + p(f"Çayın yanında en bilinen eşlikçi {a('kurabiye','Trabzon kurabiyesidir')}. Tatlı sevenler için {a('kome','cevizli köme')}, {a('pestil','cevizli dut pestili')}, {a('muska','fındık dolgulu muska')}, {a('helva5','500 gram')} ve {a('helva8','800 gram beton tahin helvası')} ile {a('irmik5','500 gram')} ve {a('irmik8','800 gram kakaolu irmik helvası')} var. Çayımız {a('cay1','ilk hasat mayıs çayı')}.")
      + p(f"Mutfak için {a('eriste','el yapımı köy eriştesi')} ve {a('tarhana1','köy tarhanası')} bulunur, tarhananın {a('tarhana5','500 gramlık paketi')} de var. Hediye seçerken {a('b_alinir','Trabzon’dan ne alınır')} yazımız işinizi kolaylaştırır."),
  "72": p(f"Islatma süresi, düdüklü ve tencere dakikaları, tereyağlı tarif {a('b_ispir','İspir fasulyesi nasıl pişirilir')} yazısında."),
  "73": p(f"Koku, renk ve tava işaretlerini, evde yapılan testlerin ne kadar güvenilir olduğunu {a('b_tereyagi','gerçek Trabzon tereyağı nasıl anlaşılır')} yazısında anlattık."),
  "75": p(f"Peynirleri tanımak isteyenler için {a('b_peynir','Karadeniz peynirleri rehberi')}, rendelenerek yenen sert peynir için {a('b_kurut','kurut (keş) peyniri nedir')} yazısı var."),
 },
 "blog": {
  "5": p(f"Kurabiyenin yanına başka ne koyacağınıza karar veremediyseniz {a('b_alinir','Trabzon’dan ne alınır')} listemize bakın."),
  "6": p(f"Kurutun nasıl ezildiğini ve hangi yemeklere konduğunu {a('b_kurut','kurut (keş) peyniri')} yazısında ayrıca anlattık."),
 },
 "products": {
  "111": p(f"Alırken nelere bakmanız gerektiğini {a('b_tereyagi','gerçek Trabzon tereyağı nasıl anlaşılır')} yazısında topladık."),
  "159": p(f"Ölçülü tarif, ıslatma ve düdüklü süreleri {a('b_ispir','İspir fasulyesi nasıl pişirilir')} yazısında."),
 },
}
pathlib.Path(__file__).with_name("ek.json").write_text(json.dumps(E, ensure_ascii=False, indent=1))
