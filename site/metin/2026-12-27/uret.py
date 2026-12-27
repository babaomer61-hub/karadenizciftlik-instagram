"""27 Aralık 2026 metinleri. Çalıştırınca aynı klasöre metin.json yazar."""
import json, pathlib
S = "https://www.karadenizciftlik.com/"
L = {
 "tereyagi":"geleneksel-yayik-tereyagi-1000-gr-kod-1","misirunu":"tas-degirmen-misir-unu-1000-gr-kod-33",
 "firin":"firinlanmis-misir-unu-1000-gr-kod-35","kolot":"kolot-peyniri-1000-gr-kod-2",
 "telli":"kuymaklik-telli-peynir-1000-gr-kod-3","dil":"dil-peyniri-1000-gr-kod-4",
 "kurut":"kurut-peyniri--kes-peyniri--1000-gr-151","minci":"-minci--cokelek--1000-gr-140",
 "aho":"aho-peyniri-eski-peynir--1000-gr-131","ispir":"ispir-fasulyesi-1000-gr-kod-61",
 "seker":"seker-fasulyesi-1000-gr-126","sadeyag":"sade-yag-500-gr-123","eriste":"el-yapimi-koy-eristesi-1000-gr-kod-28",
 "tarhana1":"koy-tarhanasi-1000-gr-kod-53","tarhana5":"koy-tarhanasi-500-gr-kod-59","kurabiye":"trabzon-kurabiyesi-1000-gr-kod-46",
 "helva5":"beton-tahin-helvasi-500-gr-kod-41","helva8":"beton-tahin-helvasi-800-gr-kod-38","helvaf":"antep-fistikli-tahin-helvasi-500-gr-121",
 "irmik5":"cevizli-kakaolu-irmik-helva-500-gr-kod-56","irmik8":"cevizli-kakaolu-irmik-helva-800-gr-kod-32",
 "findik5":"kavrulmus-findik-500-gr-kod-54","findik1":"kavrulmus-findik-1000-gr-kod-31","kabuklu":"ozel-secme-kabuklu-findik-1000-gr-kod-34",
 "ezme":"findik-ezmesi-400-gr-156","cay5":"ilk-hasat-mayis-cayi-500-gr-kod-40","cay1":"ilk-hasat-mayis-cayi-1000-gr-kod-39",
 "kome":"katkisiz-cevizli-kome-1000-gr-kod-47","pestil":"katkisiz-cevizli-dut-pestili-1000-gr-kod-29","muska":"findik-dolgulu-muska-pestil-1000-gr-kod-48",
 "tahin":"--tahin-670-gr-kod-64","dut":"dut-pekmezi-1000-gr-kod-104","uzum":"uzum-pekmezi-1000-gr-125","keci":"keciboynuzu-pekmezi-1000-gr-124",
 "ceviz":"yerli-ceviz-ince-kabuk-ceviz-1000-gr-kod-30","badem":"cig-badem-500-gr-143","kestane":"trabzon-kestane-bali-1000-gr-kod-15",
 "kestane5":"trabzon-kestane-bali-500-gr-kod-20","cicek":"trabzon-suzme-cicek-bali-500-gr-kod-19","salca":"el-yapimi-domates-salcasi-1000-gr-159",
 "eskikasar":"olgunlastirilmis-eski-kasar-peyniri-1000-gr-kod-7","kavurma":"trabzon-kasap-kavurma-500-gr-kod-55",
 "tulum":"kahvaltilik-tulum-peyniri--500-gr-kod-12","uzumkuru":"kuru-uzum-500-gr-148",
 "yoresel":"yoresel-urunler","tarifler":"tarifler","yaglar":"etvesut-urunleri/yaglar","peynirler":"etvesut-urunleri/peynir-cesitleri",
 "b_kuymak":"kuymak-nasil-yapilir","b_hangi":"kuymak-hangi-peynirle-yapilir","b_kurabiye":"trabzon-sari-kurabiyesi",
 "b_peynir":"karadeniz-peynirleri","b_kestane":"gercek-kestane-bali-nasil-anlasilir","b_kahvalti":"karadeniz-kahvaltisi",
 "b_kurut":"kurut-kes-peyniri-nedir","b_tereyagi":"trabzon-tereyagi-nasil-anlasilir","b_ispir":"ispir-fasulyesi-nasil-pisirilir","b_alinir":"trabzondan-ne-alinir",
}
def a(k, t): return f'<a href="{S}{L[k]}">{t}</a>'
def d(u, t): return f'<a href="{u}" target="_blank" rel="noopener">{t}</a>'
def h(t): return f"<h3>{t}</h3>"
def h2(t): return f"<h2>{t}</h2>"
def p(t): return f"<p>{t}</p>"
def ul(*x): return "<ul>" + "".join(f"<li>{i}</li>" for i in x) + "</ul>"
def ol(*x): return "<ol>" + "".join(f"<li>{i}</li>" for i in x) + "</ol>"

U = {}   # UpdateForm id -> detail_tr
U[115] = (h("Kolot peyniri nedir?")
 + p(f"Kolot, Rize, Trabzon ve Artvin'de inek sütünden yapılan, yaklaşık 3 ay olgunlaştırılan bir kuymak peyniridir. Isınınca uzar, tadı {a('telli','telli peynire')} göre daha olgun ve tuzludur. Yörede golot ya da koloti diyenler de vardır.")
 + h("Nasıl yapılır?")
 + p("Süt mayalanır, lor kesilir ve peynir kıvamı alıncaya kadar pişirilir. Sonra küçük pide biçimli bez torbalara konup süzülür. Her peynir ayrı ayrı tuzlanıp olgunlaşmaya bırakılır.")
 + h("Kolot ile telli peynirin farkı")
 + p("İkisi de kuymağa girer ama işleri başkadır. Telli peynir uzun teller halinde uzar ve tadı yumuşaktır. Kolot bekletildiği için kuymağa asıl peynir tadını verir. Yarı yarıya karıştırdığınızda hem uzayan hem tadı belirgin bir kuymak olur.")
 + h("Kolot peyniri nerede kullanılır?")
 + ul(f"Kuymak ve mıhlamada, {a('tereyagi','tereyağı')} ve {a('misirunu','taş değirmen mısır unu')} ile", "Pide ve böreğin içinde", "Kahvaltıda dilimlenerek")
 + p(f"Tereyağını eritin, mısır ununu hafifçe kavurun, suyunu verdikten sonra küçük doğranmış kolotu ekleyip kısık ateşte bırakın. Ölçüler {a('b_kuymak','kuymak tarifimizde')}, kolot bulunmadığında işe yarayan peynirler ise {a('b_hangi','kuymak hangi peynirle yapılır')} yazısında.")
 + h("Saklama")
 + p("Buzdolabında kapalı kapta saklayın. Olgun bir peynir olduğu için taze peynirlerden daha uzun dayanır. Tuzu belirgindir, yemeğe tuz atmadan önce tadına bakın."))
U[100] = (h("Telli peynir (tel peynir) nedir?")
 + p("Telli peynir, inek sütünden yapılan, lif lif ayrılan ve ısınınca uzun teller halinde uzayan orta yağlı bir peynirdir. Tel, civil, çeçil, saçak ve çekme peynir adlarıyla da anılır. Bizimki Trabzon'un yerli inek sütünden yapılır ve en çok kuymak için alınır.")
 + h("Tel peynir nasıl kullanılır?")
 + ul(f"Kuymak ve mıhlamada, {a('tereyagi','tereyağı')} ve {a('misirunu','mısır unu')} ile", "Omlet, tost ve pide içinde", "Kahvaltıda tellerine ayrılarak, salata ve makarnanın üstünde")
 + h("Kuymak için ipucu")
 + p(f"Peyniri küçük parçalara ayırın, tereyağlı mısır unu ısınınca ekleyin ve kısık ateşte karıştırın. Ateş yüksek olursa peynir uzamak yerine topaklanır. Daha keskin bir tat isterseniz yarısını {a('kolot','kolot peyniriyle')} değiştirin. Adım adım anlatımı {a('b_kuymak','kuymak nasıl yapılır')} yazısında bulursunuz.")
 + p(f"Telli peyniri kolot, dil peyniri ve kaşarla {a('b_hangi','kuymak hangi peynirle yapılır')} yazısında karşılaştırdık.")
 + h("Saklama")
 + p("Buzdolabında kapalı kapta saklayın. Uzun süre kullanmayacaksanız kuymaklık porsiyonlara bölüp dondurun, kullanacağınız gün buzdolabında çözdürün."))
U[136] = (h("Trabzon kurabiyesi nedir?")
 + p("Trabzon kurabiyesi, mısır unuyla yapılan, sert ve sarı renkli bir kurabiyedir. Trabzon'da çoğu kişi ona sarı kurabiye der. Rengi mısır unundan gelir. Kolay bayatlamadığı için çay yanına, yolculuğa ve hediyeliğe uygundur.")
 + h("Nasıl yenir?")
 + p(f"Kurabiye serttir, yörede çaya batırılarak yenir. Sıcak çayda birkaç saniye bekletin, yumuşar ama dağılmaz. Kahve ve ılık sütle de gider. Yanına demlemek için {a('cay5','ilk hasat mayıs çayımız')} var.")
 + h("Saklama")
 + p("Kapağı kapanan bir kutuda, serin ve kuru yerde saklayın. Buzdolabında nem alır ve gevrekliğini kaybeder.")
 + h("Tarifi ve hediyelik seçenekler")
 + p(f"Neden sert olduğunu ve evde nasıl yapıldığını {a('b_kurabiye','Trabzon sarı kurabiyesi')} yazısında anlattık. Memleket kolisi hazırlıyorsanız {a('kome','cevizli köme')}, {a('muska','fındıklı muska pestil')} ve {a('helva5','tahin helvası')} yanına yakışır, daha fazlası için {a('b_alinir',chr(84)+'rabzon’dan ne alınır')} listemize bakın."))
U[254] = (h("Kurut (keş) peyniri nedir?")
 + p("Kurut, yoğurdun ya da yayık altı ayranının süzülüp tuzlanması, topak yapılması ve kurutulmasıyla elde edilen çok sert bir süt ürünüdür. Bazı yörelerde keş diye bilinir. Suyu uçtuğu için uzun süre dayanır, eskiden yazın bol sütü kışa saklamanın yoluydu.")
 + p("Doğu Karadeniz yaylalarında önce sütün tereyağı alınır. Kalan yayık altı topak haline getirilip kurutulur.")
 + h("Kurut nasıl kullanılır?")
 + ul(f"Rendeleyip makarnanın ve {a('eriste','köy eriştesinin')} üstüne serpin", "Ezip ılık suyla açın, mantı ve hamur yemeklerine sos yapın", f"{a('tarhana5','Tarhana')} ve erişte çorbasına pişmesine yakın ekleyin", "Meze tabağında küçük parçalar halinde yiyin")
 + p("Tuzu yüksektir, yemeğe ayrıca tuz koymadan önce tadına bakın.")
 + h("Saklama")
 + p("Kuru kalması yeterlidir. Ağzı kapalı bir kapta, serin ve kuru yerde tutun.")
 + p(f"Yörelere göre adları ve kullanıldığı yemekler {a('b_kurut','kurut ve keş peyniri')} yazısında, aho, minci ve kolotla karşılaştırması {a('b_peynir','Karadeniz peynirleri')} rehberinde."))

def helva(gr, diger, ek=""):
    return (h("Trabzon'da yapılan beton tahin helvası")
     + p(f"Beton helva, adını sertliğinden alan yoğun kıvamlı tahin helvasıdır. Kaşıkla dağılmaz, bıçakla dilimlenir. Bizimki Trabzon'da yapılır ve {gr} gramlık pakette gelir.")
     + h("Nasıl yenir?")
     + ul("Kahvaltıda ekmek arasında, çayla", "Balık yemeğinin ardından tatlı olarak", "Fırında, üzerine birkaç damla limon sıkılarak sıcak tatlı olarak")
     + h("Saklama") + p("Serin ve kuru bir yerde, ağzı kapalı saklayın. Sıcakta tahinin yağı yüzeye çıkabilir, bu bozulduğunu göstermez.")
     + p(diger))
U[124] = helva(800, f"Daha küçük paket isterseniz {a('helva5','500 gramlık beton helva')}, fıstıklısını isterseniz {a('helvaf','Antep fıstıklı tahin helvası')} var.")
U[128] = helva(500, f"Kalabalık sofralar için {a('helva8','800 gramlık paketimiz')}, değişik bir tat için {a('irmik5','cevizli kakaolu irmik helvası')} var.")
U[220] = (h("Antep fıstıklı tahin helvası")
 + p("Trabzon'da yapılan tahin helvasının içine Antep fıstığı katılmış hali. Tahinin yoğun tadını fıstık dengeler, dilimlediğinizde kesitte fıstıklar görünür.")
 + h("Nasıl yenir?") + p("Kahvaltıda ekmekle, balık yemeğinin ardından tatlı olarak ya da çay saatinde küçük dilimler halinde yenir.")
 + h("Saklama") + p("Serin ve kuru bir yerde, ağzı kapalı saklayın.")
 + p(f"Sade tahin helvası arayanlar {a('helva5','500 gramlık beton helvaya')} bakabilir."))
def irmik(diger):
    return (h("Cevizli kakaolu irmik helvası")
     + p("İrmik, ceviz içi, fındık içi, kakao ve tahinle hazırlanan, dilimlenebilen bir helvadır. Tahin helvasından farkı irmiğin verdiği taneli dokudur. İçinde %36 oranında irmik vardır.")
     + p("<strong>İçindekiler</strong> - Şeker, irmik, ceviz içi, fındık içi, asit düzenleyici (sitrik asit), kakao, tahin. Domuz yağı ya da domuzdan elde edilmiş ürün içermez.")
     + p("Kalite yönetim sistemi belgesine sahip tesiste üretilir.")
     + h("Nasıl yenir?") + p("Oda sıcaklığında dilimleyip çay ya da kahve yanında ikram edin. Yanına bir kaşık kaymak ya da sade dondurma koyabilirsiniz.")
     + h("Saklama") + p("Serin ve rutubetsiz yerde saklayın.")
     + p(diger))
U[105] = irmik(f"Denemek için {a('irmik5','500 gramlık paketi')}, klasik tat için {a('helva8','beton tahin helvasını')} seçebilirsiniz.")
U[154] = irmik(f"Daha büyük paket {a('irmik8','800 gramlık irmik helvası')}, klasik tat ise {a('helva5','beton tahin helvası')}.")

def pekmez(ad, neden, yer, kull, diger):
    return (h(f"{ad} pekmezi") + p(f"{neden} {yer} Yüksek ısıl işlem uygulanmaz, vakumlu kazanda düşük ısıda koyulaştırılır.")
     + h("Nerelerde kullanılır?") + ul(*kull)
     + h("Saklama") + p("Ağzı kapalı, serin ve güneş almayan bir yerde saklayın. Kavanoza kuru kaşık sokun.")
     + p(diger))
U[202] = pekmez("Dut", "Duttan elde edilen, koyu renkli bir pekmezdir.", "Elazığ ve Adıyaman yöresinde yetişen dutlardan yapılır.",
 [f"Kahvaltıda {a('tahin','tahinle')} karıştırılıp ekmeğe sürülerek", "Yoğurdun ve krepin üstünde", "Kek ve kurabiyede şekerin bir kısmının yerine"],
 f"Dut pekmezi {a('kome','cevizli kömenin')} ve {a('pestil','dut pestilinin')} de ana malzemesidir. Diğer pekmezlerimiz {a('uzum','üzüm')} ve {a('keci','keçiboynuzu')}.")
U[223] = pekmez("Keçiboynuzu", "Keçiboynuzu, doğada kendiliğinden yetişen bir ağacın meyvesidir. Pekmezi koyu renkli ve kakaoyu andıran tatlı bir tattadır.", "Mersin ve Akdeniz bölgesinin keçiboynuzlarından yapılır.",
 [f"Kahvaltıda {a('tahin','tahinle')} karıştırılarak", "Ilık süte bir kaşık katılarak", "Kakaolu kek ve kurabiyede"],
 f"Daha yumuşak bir tat isterseniz {a('uzum','üzüm pekmezi')} ya da {a('dut','dut pekmezi')} deneyin.")
U[224] = pekmez("Üzüm", "Üzüm suyunun koyulaştırılmasıyla yapılan, en bilinen pekmez çeşididir.", "Ege bölgesinin üzümlerinden yapılır.",
 [f"Kahvaltıda {a('tahin','tahinle')} karıştırılarak", "Kabak ve ayva tatlısında", "Yoğurdun ve sütlacın üstünde"],
 f"Diğer pekmezlerimiz {a('dut','dut')} ve {a('keci','keçiboynuzu')}.")
U[216] = (h("Arı poleni") + p("Polen, arıların çiçeklerden toplayıp kovana taşıdığı küçük, renkli taneciklerdir. Rengi toplandığı çiçeğe göre sarıdan turuncuya değişir. Tadı hafif buruk, kokusu çiçeksidir.")
 + h("Nasıl yenir?") + p(f"Yoğurda, süte ya da {a('cicek','çiçek balına')} karıştırılarak yenir. Taneleri kahvaltılık gevreğin ve meyve tabağının üstüne de serpebilirsiniz.")
 + h("Alerjisi olanlar için uyarı") + p("Polene ya da arı ürünlerine alerjiniz varsa yemeyin. Küçük çocuklara vermeden önce doktorunuza danışın.")
 + h("Saklama") + p("Ağzı kapalı kavanozda, buzdolabında ve nemden uzakta saklayın."))
U[244] = (h("Kırmızı mercimek") + p("Çorbaların temel bakliyatı. Kabuksuz ve ikiye ayrılmış olduğu için ıslatmaya gerek kalmadan çabuk pişer ve kendiliğinden ezilir.")
 + h("Nasıl pişirilir?") + p("Bolca yıkayın, ıslatmayın. Yaklaşık 30 dakikada pişer. Tuzu pişmeye yakın ekleyin.")
 + h("Nerelerde kullanılır?") + ul(f"Mercimek çorbasında, üzerine {a('tereyagi','tereyağında')} kızdırılmış pul biberle", f"Mercimek köftesinde, ince bulgur ve {a('salca','domates salçasıyla')}", "Sebze yemeklerini ve ezmeleri koyulaştırmakta")
 + h("Saklama") + p("Rutubetsiz, güneş almayan serin bir yerde, bez torbada ya da cam kavanozda saklayın.")
 + p(f"Diğer bakliyatlardan {a('ispir','İspir fasulyesi')} ve {a('seker','şeker fasulyesi')} de satışta."))
def cay(diger):
    return (h("İlk hasat mayıs çayı nedir?") + p("Karadeniz'de çay yılda dört defa, mayıs, haziran, temmuz ve ağustos aylarında toplanır. Mayıs çayı bunların ilkidir. Kıştan sonra yeni filizlenen en körpe yapraklardan yapılır.")
     + h("Nasıl demlenir?") + ol("Demliği sıcak suyla çalkalayın.", "Kişi başı bir tatlı kaşığı çay koyun, kaynamış suyu ekleyin.", "Altı kısık ateşte 12-15 dakika demleyin, kaynatmayın.")
     + p("Rengi açık gelirse suyu değil süreyi artırın. Demlenmiş çay yarım saatten fazla bekleyince acılaşır.")
     + h("Yanına ne gider?") + p(f"Trabzon'da çayın yanında {a('kurabiye','sarı kurabiye')} olur, çaya batırılarak yenir. {a('muska','Fındıklı muska pestil')} ve {a('findik5','kavrulmuş fındık')} da yakışır.")
     + h("Saklama") + p("Ağzı kapalı kutuda, nemden ve kokulu gıdalardan uzakta saklayın. Çay kokuyu kolay çeker.") + p(diger))
U[126] = cay(f"Daha küçük paket için {a('cay5','500 gramlık mayıs çayımıza')} bakın.")
U[127] = cay(f"Çok çay içilen evler için {a('cay1','1 kiloluk paketimiz')} de var.")
U[259] = (h("Katkısız Karadeniz fındık ezmesi") + p("Karadeniz fındığından yapılan, katkı maddesi içermeyen fındık ezmesi. Fındığın kendi yağıyla koyu ve sürülebilir bir kıvam alır.")
 + h("Nasıl yenir?") + ul("Kahvaltıda ekmeğe ya da krepe sürülerek", f"{a('uzum','Pekmez')} ya da balla karıştırılarak", "Kek, kurabiye ve pasta kremasında")
 + h("Yağı üste çıkarsa") + p("Fındık ezmesi bekledikçe yağı yüzeyde toplanır. Kuru bir kaşıkla karıştırın, eski kıvamına döner.")
 + h("Saklama") + p("Oda sıcaklığında, güneş almayan bir yerde, ağzı kapalı saklayın.")
 + p(f"Fındığı tane olarak sevenler için {a('findik5','çifte kavrulmuş fındık')} ve {a('kabuklu','kabuklu fındık')} var."))
U[98] = (h("El yapımı köy eriştesi") + p("Un, yumurta ve sütle yoğrulan hamur kalınca yufka olarak açılır, saçta hafif pişirilir ve ince ince kesilir. Saçta piştiği için makarnadan farklı, hafif kavruk bir tadı vardır.")
 + h("Erişte nasıl pişirilir?") + ol("Geniş bir tencerede suyu kaynatın, tuz ve fındık büyüklüğünde tereyağı ekleyin. Yağ eriştelerin yapışmasını önler.", "Erişteyi atın, istediğiniz yumuşaklığa gelene kadar karıştırarak pişirin.", f"Süzün, tavada kızdırdığınız {a('tereyagi','köy tereyağını')} üzerine dökün.")
 + h("Yörede nasıl yenir?") + p(f"Üzerine dövülmüş ceviz ve rendelenmiş {a('kurut','kurut (keş) peyniri')} serpilir. Kurut tuzlu olduğu için haşlama suyunun tuzunu az tutun. Erişteyi süzmeden pişirirseniz çorbası da olur.")
 + h("Saklama") + p("Ağzı kapalı bir kapta, serin ve kuru bir yerde saklayın."))
def findik(diger):
    return (h("Çifte kavrulmuş Giresun fındığı") + p("Giresun kalite fındık, kendi belirlediğimiz kavurma ve seçme reçetesine göre işlenir. Çifte kavrulduğu için rengi koyu, dokusu çıtır, kokusu belirgindir.")
     + h("Nerelerde kullanılır?") + ul("Çay ve kahve yanında atıştırmalık olarak", "Kek, kurabiye ve baklavada iri çekilerek", "Salata, yoğurt ve sütlacın üstünde")
     + p("Dövecekseniz kısa aralıklarla çekin. Uzun çekilen fındık yağını bırakır ve ezmeye döner.")
     + h("Saklama") + p("Ağzı kapalı kapta, serin ve kuru yerde saklayın. Paket açıldıktan sonra kavanoza alırsanız çıtırlığı daha uzun kalır.") + p(diger))
U[103] = findik(f"Denemek için {a('findik5','500 gramlık paketi')}, kırarak yemek için {a('kabuklu','kabuklu fındığı')}, sürmelik için {a('ezme','fındık ezmesini')} seçebilirsiniz.")
U[144] = findik(f"Büyük paket {a('findik1','1 kiloluk kavrulmuş fındık')}. Kabuklusunu sevenler {a('kabuklu','özel seçme kabuklu fındığa')} bakabilir.")
def taze(diger):
    return (h("Tam yağlı taze kaşar") + p("Pastörize sütten, sulu haşlama tekniğiyle üretilen tam yağlı taze kaşar peyniri. Bu teknik peynirin kolay ve eşit erimesini sağlar.")
     + h("Nerelerde kullanılır?") + ul("Tost, pizza ve pidede", "Fırın makarnanın ve sebze yemeklerinin üstünde", "Kahvaltıda dilimlenerek")
     + h("Kuymak için uygun mu?") + p(f"Uzar ama tadı hafif kalır. Yöredeki kuymağa daha yakın sonuç için {a('telli','telli peynir')} ya da {a('kolot','kolot')} kullanın.")
     + h("Saklama") + p("Buzdolabında, streç filme sarılı ya da kapalı kapta saklayın. Rendeleyip porsiyon halinde dondurabilirsiniz.") + p(diger))
U[211] = taze(f"Bekletilmiş, keskin tatlı kaşar arayanlar {a('eskikasar','eski kaşara')} bakabilir.")
U[227] = taze(f"Tadı daha keskin olan {a('eskikasar','olgunlaştırılmış eski kaşar')} da satışta.")
U[151] = (h("500 gram eski Kars kaşarı") + p("Eski Kars kaşarı, nisan, mayıs, haziran ve temmuz aylarında 1.500'den fazla çiçekli bitkinin yetiştiği Kars ve Ardahan yaylalarında beslenen yerel hayvan ırklarının sütünden üretilir. Bu paket, tam olgunlaştırılmış kaşarın 500 gramlık halidir.")
 + h("Nasıl yenir?") + p(f"Olgun kaşarın tadı keskindir, kahvaltıda ince dilimlemek yeter. Yanına {a('kestane5','kestane balı')} ya da {a('ceviz','ceviz')} koyun. Rendelenmiş hali makarnaya ve çorbaya yakışır. Yemekten yarım saat önce dolaptan çıkarırsanız kokusu açılır.")
 + h("Saklama") + p("Buzdolabında kapalı kapta saklayın.") + p(f"Yapılış aşamalarını {a('eskikasar','1 kg eski Kars kaşarı')} sayfasında anlattık."))
U[213] = (h("Trabzon kasap kangal sucuk") + p("%100 dana etinden yapılan kangal sucuk. Doğal fermantasyonla kurutulur, ısıl işlem görmeden olgunlaştırılır. Baharat kokusu pişerken belli olur.")
 + h("Nasıl pişirilir?") + p("Parmak kalınlığından ince dilimleyin. Tavaya yağ koymayın, sucuk kendi yağını bırakır. Orta ateşte her yüzünü bir iki dakika çevirin, uzun pişerse kurur.")
 + h("Nerelerde kullanılır?") + ul("Sucuklu yumurtada ve tostta", "Mangalda", f"Kuru fasulyede, {a('ispir','İspir fasulyesiyle')} birlikte")
 + h("Saklama") + p("Buzdolabında saklayın. Kestikten sonra ucunu streç filmle kapatın.") + p(f"Kahvaltı için bir seçenek de {a('kavurma','dana kavurma')}."))
U[234] = (h("Başbaşı bulgur nedir?") + p("Başbaşı bulgur, buğdayın taş değirmende iri kırılmasıyla elde edilen pilavlık bulgurdur. Diskli ve çekiçli değirmenlerde kırılan bulgurdan farkı, tanenin ezilmeden kırılmasıdır. Tadını ve kokusunu bu sayede korur.")
 + h("Pilavı nasıl yapılır?") + ol(f"Soğanı {a('tereyagi','tereyağında')} kavurun, bir kaşık {a('salca','domates salçası')} ekleyin.", "Yıkanıp süzülmüş bulguru ekleyip bir iki dakika çevirin.", "1 ölçü bulgura 2 ölçü sıcak su koyun, suyunu çekene kadar kısık ateşte pişirin.", "Altını kapatıp üzerine kağıt havlu örtün, 10-15 dakika dinlendirin.")
 + h("Saklama") + p("Ağzı kapalı bir kapta, serin ve kuru bir yerde saklayın."))
U[248] = (h("Kavrulmuş tuzlu fıstık") + p("Kavrulup tuzlanmış, çıtır yer fıstığı. Maç, film ve misafir sofralarının klasik atıştırmalığıdır.")
 + h("Nerelerde kullanılır?") + p(f"Doğrudan yenir, dövülüp salata ve noodle üstüne serpilir. {a('findik5','Kavrulmuş fındık')} ve {a('uzumkuru','kuru üzümle')} karıştırırsanız hazır kuruyemiş tabağı olur.")
 + h("Saklama") + p("Açıldıktan sonra ağzı kapalı bir kapta saklayın, böylece çıtırlığını korur."))

B = []
B.append(dict(u="kurut-kes-peyniri-nedir", t="Kurut (Keş) Peyniri Nedir, Nasıl Kullanılır?", k="Kurut (Keş) Peyniri Nedir, Nasıl Kullanılır?",
 d="Kurut ile keş aynı şey mi? Neyden yapılır, nasıl ezilir, hangi yemeğe konur? Erişte, mantı ve çorbada kurut kullanmanın yolu.", c="6", img="/img/products/", h=
 p("<strong>Kurut, yoğurdun ya da ayranın süzülüp tuzlandıktan sonra topak halinde kurutulmasıyla yapılır.</strong> Taş gibi serttir, tuzlu ve ekşidir. Dilimlenmez, rendelenir ya da suyla ezilir. Karadeniz'de ve Yörüklerde keş diye de bilinir.")
 + h2("Kurut ile keş aynı şey mi?")
 + p(f"Çoğu yerde evet, ama keş adı yöreye göre başka ürünlere de veriliyor. İstanbul Aydın Üniversitesi'nin gastronomi dergisindeki {d('https://aydingastronomy.aydin.edu.tr/wp-content/uploads/2016/08/3-Kurut-ve-T%C3%BCrk-Mutfa%C4%9F%C4%B1nda-Kullan%C4%B1m%C4%B1-Ekin-D%C4%B0N%C3%87EL-Ayla-%C3%9Cnver-AL%C3%87AY.pdf','kurut makalesi')} adları şöyle sıralıyor.")
 + '<table style="width:100%;border-collapse:collapse"><thead><tr><th style="text-align:left;padding:8px;border-bottom:2px solid #afc10e">Yöre</th><th style="text-align:left;padding:8px;border-bottom:2px solid #afc10e">Kullanılan ad</th></tr></thead><tbody>'
 + "".join(f'<tr><td style="padding:8px;border-bottom:1px solid #dbe5b8">{x}</td><td style="padding:8px;border-bottom:1px solid #dbe5b8">{y}</td></tr>' for x,y in [("Bolu, Yörükler","Keş"),("Siirt","Geşk"),("Bingöl","Keşk, çörten, torak"),("Mardin","Çortan"),("Türkmenler","Gurt")])
 + "</tbody></table>"
 + p("Aynı makaleye göre Bolu keşi süzülüp tuzlanmış inek yoğurdundan yapılıyor. Anamur'un kuru keşi ise daha sarı ve ufalanan bir ürün. Bir tarifte keş yazıyorsa hangi yörenin tarifi olduğuna bakmak iyi olur.")
 + h2("Nasıl yapılır?")
 + p("Yoğurt suyla çalkalanır, üstünde toplanan yağ alınır. Kalan ayran kaynatılıp bez torbada süzülür, tuzla yoğrulur ve küçük topaklar halinde bir iki hafta güneşte kurutulur. Makalede 1 kilo kurut için 15-17 kilo yoğurt gerektiği yazıyor.")
 + h2("Kurut nasıl ezilir?")
 + ol("Topağı rendeleyin ya da havanda kırın.", "Üzerini geçecek kadar ılık su ekleyip 20-30 dakika bekletin.", "Çatalla ya da el blenderıyla pürüzsüz olana kadar ezin.", "Koyu gelirse suyu kaşık kaşık artırın.")
 + p("Ezilmiş kurutu kaynayan yemeğe birden dökmeyin. Önce yemeğin suyundan bir kepçe ile ılıştırın, yoğurtlu çorbadaki gibi kesilmesini önlersiniz.")
 + h2("Hangi yemeklere konur?")
 + ul(f"<strong>Erişte ve makarna</strong> – rendelenip üstüne serpilir, kızdırılmış tereyağı dökülür. {a('eriste','El yapımı köy eriştesi')} ve dövülmüş cevizle iyi gider.",
      "<strong>Mantı ve hangel</strong> – ezilip sarımsaklı sos yapılır. Hangel Kars, Ardahan ve Artvin'in etsiz mantısıdır.",
      f"<strong>Çorba</strong> – {a('tarhana1','tarhana')}, erişte ve mercimek çorbasına pişmesine yakın katılır.",
      "<strong>Keledoş</strong> – Ağrı, Van, Bitlis ve Muş'ta buğday, nohut ve mercimekle yapılan, kurutlu bir yemek.")
 + p("Kurutun tuzu yüksektir. Yemeğe tuzu en son, tadına baktıktan sonra ekleyin.")
 + h2("Kurut nereden alınır?")
 + p(f"Dükkanımızda Doğu Karadeniz yaylalarından gelen {a('kurut','1 kiloluk kurut (keş) peyniri')} var. Kapalı kapta, kuru yerde uzun süre dayanır. Yörenin öteki peynirlerini merak ediyorsanız {a('b_peynir','aho, kolot ve minciyi anlattığımız rehbere')} bakın.")))
B.append(dict(u="trabzon-tereyagi-nasil-anlasilir", t="Gerçek Trabzon Tereyağı Nasıl Anlaşılır?", k="Gerçek Trabzon Tereyağı Nasıl Anlaşılır?",
 d="Bıçak, tava ve buzdolabı testleri işe yarıyor mu? KTÜ’lü uzmanın cevabı, tereyağında bakılacak işaretler ve satıcıya sorulacak sorular.", c="6", h=
 p("<strong>Tereyağının gerçek olup olmadığı evde kesin olarak anlaşılamaz.</strong> Koku, renk ve erime size ipucu verir, kesin sonucu laboratuvar verir. Yine de alırken bakacağınız işaretler ve soracağınız birkaç soru, kötü bir alışverişin önüne geçer.")
 + h2("Evde yapılan testler ne kadar güvenilir?")
 + p(f"Karadeniz Teknik Üniversitesi Maçka Meslek Yüksekokulu'ndan Öğr. Gör. Dr. Mehtap Er Kemal, {d('https://www.caytvhaber.com/karadeniz/sahte-tereyagi-nasil-anlasilir-uzmanindan-cevap-60414h','Çay TV’deki açıklamasında')} bıçak ve sürülebilirlik denemeleriyle sahte tereyağını ayırt etmenin mümkün olmadığını söylüyor. Hilenin çoğu bitkisel yağ katılarak yapılıyor.")
 + p("İnternette dolaşan asitli deneyleri evde yapmayın. Hem tehlikelidir hem de sonucu yorumlamak uzmanlık ister.")
 + h2("Bakılacak işaretler")
 + ul("<strong>Koku</strong> – hafif süt kokusu olur. Hiç kokmaması ya da ağır, bayat yağ kokusu iyi işaret değildir.",
      "<strong>Renk</strong> – mevsime göre değişir. Hayvan yazın taze otla beslendiğinde koyu sarı, kışın açık sarı olur. On iki ay aynı parlak sarı renk soru sormanız için yeterli sebep.",
      "<strong>Erime</strong> – vücut sıcaklığında erir. Avucunuza aldığınız küçük parça yavaşça yumuşar.",
      "<strong>Tava</strong> – önce köpürür, sonra dibinde az miktarda tortu kalır. Tortu sütün yağ dışındaki kısmıdır.")
 + p("Bu işaretlerin hiçbiri tek başına kanıt değildir. Birkaçı birden tutmuyorsa o yağı almayın.")
 + h2("Tereyağında yağ oranı kaç olmalı?")
 + p(f"{d('https://www.lexpera.com.tr/mevzuat/tebligler/turk-gida-kodeksi-tereyagi-ve-sadeyag-tebligi-2025-9','2025 tarihli Tereyağı ve Sadeyağ Tebliği')} tuzsuz tereyağında en az %82 süt yağı istiyor, su oranı en fazla %16 olabiliyor. Tuzlu tereyağında alt sınır %80. Etikette bitkisel yağ yazıyorsa o ürün tereyağı değildir.")
 + h2("Satıcıya sorulacak dört soru")
 + ol("Hangi hayvanın sütünden, sütten mi kremadan mı kaymaktan mı yapılıyor?", "Nerede ve ne zaman yapıldı?", "Tuzlu mu, içine başka bir şey katılıyor mu?", "Yolda nasıl soğuk tutuluyor?")
 + p("Şüphelendiğiniz bir ürünü Tarım ve Orman Bakanlığı'nın Alo 174 Gıda Hattı'na bildirebilirsiniz.")
 + h2("Bizim tereyağımız")
 + p(f"Bu soruları kendimize sorarsak cevabımız şöyle. {a('tereyagi','Tereyağımız')} Trabzon ve çevre illerin yayla ve köylerindeki ineklerin sütünden alınan kaymakla yapılır. Boya, koruyucu ve katkı eklenmez. Araklı'daki dükkanımızdan ısı muhafazalı paketle kargoya verilir, 1-3 günde ulaşır.")
 + p(f"Yüksek ısıda yemek yapıyorsanız tortusu alınmış {a('sadeyag','sade yağ')} daha rahattır. İkisini ve büyük paketleri {a('yaglar','Trabzon tereyağı sayfamızda')} bulursunuz. İlk denemeyi kuymakla yapmak isterseniz {a('b_kuymak','tarifi burada')}.")))
B.append(dict(u="ispir-fasulyesi-nasil-pisirilir", t="İspir Fasulyesi Nasıl Pişirilir? Islatma ve Süre", k="İspir Fasulyesi Nasıl Pişirilir? Islatma ve Süre",
 d="İspir fasulyesi kaç saat ıslatılır, tencerede ve düdüklüde kaç dakikada pişer? Tereyağlı kuru fasulye tarifi ve dağılmaması için ipuçları.", c="6", h=
 p("<strong>İspir fasulyesini 8-12 saat ıslatın.</strong> Tencerede ön haşlamayla birlikte yaklaşık 1 saat, düdüklüde basınç oluştuktan sonra 25-35 dakika pişirin. Süre fasulyenin ne kadar beklediğine göre değişir, eski mahsul daha geç yumuşar.")
 + h2("İspir fasulyesi neden farklı?")
 + p(f"Erzurum'un İspir ilçesinde yetişir ve 2008'den beri {d('https://kureansiklopedi.com/tr/detay/ispir-kuru-fasulyesi-9a30d','coğrafi işaretlidir')}. Tanesi yuvarlağa yakındır, kabuğu incedir. Bu yüzden pişerken içi krema gibi olur ama kabuğu tabakta ayrılmaz.")
 + h2("Tereyağlı İspir fasulyesi tarifi (4 kişilik)")
 + p(f"Ölçüler {d('https://www.lezzet.com.tr/yemek-tarifleri/diger-tarifler/baklagil-ve-tahilli-yemekler/ispir-fasulye-tarifi','lezzet.com.tr’deki tariften')} alındı.")
 + ul(f"2 su bardağı {a('ispir','İspir fasulyesi')}", "1 büyük kuru soğan", f"1 yemek kaşığı {a('tereyagi','tereyağı')} ve 2 yemek kaşığı sıvı yağ", f"1,5 yemek kaşığı {a('salca','domates salçası')}", "1 çay kaşığı tuz, 1 çay kaşığı pul biber, yarım çay kaşığı karabiber", "4-5 su bardağı sıcak su")
 + ol("Fasulyeyi yıkayın, üzerini birkaç parmak geçen suda, buzdolabında 8-12 saat bekletin.", "Suyunu dökün. Taze suyla 15-20 dakika ön haşlama yapın, köpüğünü alıp süzün.", "Soğanı yağda rengi dönmeden yumuşatın, salçayı ekleyip 1-2 dakika kavurun.", "Fasulyeyi ve baharatı ekleyin, üzerini bir parmak geçecek kadar sıcak su koyun.", "Kaynayınca ateşi kısın, kapağı aralık bırakıp yaklaşık 30 dakika pişirin.", "Tuzunu son aşamada atın, altını kapatıp 10-15 dakika dinlendirin.")
 + h2("Düdüklüde kaç dakikada pişer?")
 + p(f"Islatılmış İspir fasulyesi için {d('https://atabari.com/blog/ispir-fasulyesi-duduklude-kac-dakikada-piser','Atabari’nin verdiği süre')} 25-35 dakika, ıslatılmamışı 40-50 dakika. Süreyi düdük basınca ulaşınca başlatın. İlk denemede alt sınırdan başlayın, sert kalırsa birkaç dakika daha verin.")
 + h2("Dağılmaması için")
 + ul("Soğuk su eklemeyin, pişerken su gerekirse sıcak olsun.", "Kaşıkla karıştırmak yerine tencereyi sallayın.", "Fokur fokur kaynatmayın, kısık ateşte tıkırdasın.", "Ocaktan alınca hemen servis yapmayın, dinlenince suyu koyulaşır.")
 + h2("Yanına ne yapılır?")
 + p(f"Pilav ve turşu bilinen eşleşme. {a('misirunu','Taş değirmen mısır unuyla')} yapılan mısır ekmeği Karadeniz usulü olur. Etli isterseniz ocağa almadan önce {a('kavurma','dana kavurma')} ekleyin. Benzer bir çeşit arıyorsanız {a('seker','şeker fasulyesi')} aynı tarifle pişer.")))
B.append(dict(u="trabzondan-ne-alinir", t="Trabzon’dan Ne Alınır? Yöresel ve Hediyelik 12 Lezzet", k="Trabzon’dan Ne Alınır? Hediyelik 12 Yöresel Lezzet",
 d="Trabzon’dan hediyelik ne alınır? Valizde bozulmayanlar, soğuk zincir isteyenler ve dönünce de sipariş edebileceğiniz 12 yöresel lezzet.", c="6", h=
 p("<strong>Trabzon'dan tereyağı, kuymak peyniri, fındık, çay ve sarı kurabiye alabilirsiniz.</strong> Hangisini seçeceğiniz yolun uzunluğuna bağlı. Listeyi bu yüzden valizde bozulmayanlar ve soğuk kalması gerekenler diye ikiye ayırdık.")
 + h2("Valizde bozulmadan gidenler")
 + ul(f"<strong>Sarı kurabiye</strong> – mısır unlu, sert ve dayanıklı. Çaya batırılarak yenir. {a('kurabiye','1 kiloluk Trabzon kurabiyesi')} iki üç eve yeter.",
      f"<strong>Kavrulmuş ya da kabuklu fındık</strong> – hemen yemelik için {a('findik5','çifte kavrulmuş')}, uzun süre saklamak için {a('kabuklu','kabuklu')} alın.",
      f"<strong>Mayıs çayı</strong> – sezonun ilk hasadı. {a('cay5','500 gramlık paket')} hediye için uygun boy.",
      f"<strong>Köme ve pestil</strong> – {a('kome','cevizli köme')}, {a('pestil','cevizli dut pestili')} ve {a('muska','fındık dolgulu muska pestil')}. Şekerleme yerine geçer, ezilmez.",
      f"<strong>Tahin helvası</strong> – Trabzon'da yapılan {a('helva5','beton helva')} serttir, yolda dağılmaz. Yumuşak dokulu sevenlere {a('irmik5','kakaolu irmik helvası')}.",
      f"<strong>Mısır unu</strong> – kuymak ve mısır ekmeği için {a('misirunu','taş değirmen mısır unu')}.",
      f"<strong>Köy eriştesi ve tarhana</strong> – {a('eriste','erişte')} ve {a('tarhana1','tarhana')} hafiftir, mutfakta aylarca durur.",
      f"<strong>Kestane balı</strong> – koyu renkli, hafif acı. Hediye edecekseniz tadını önceden söyleyin. {a('b_kestane','Kestane balı nasıl anlaşılır')} yazısı seçerken işinize yarar.")
 + h2("Soğuk kalması gerekenler")
 + ul(f"<strong>Tereyağı</strong> – {a('tereyagi','Trabzon tereyağını')} uçağa binecekseniz son gün alın, dondurup gazeteye sarın.",
      f"<strong>Kuymak peyniri</strong> – {a('kolot','kolot')} ya da {a('telli','telli peynir')}. Evde kuymak yapacaklar için en doğru hediye.",
      f"<strong>Tulum ve aho</strong> – {a('tulum','kahvaltılık tulumu')} herkes sever, {a('aho','ahonun')} kokusu keskindir, bilene götürün.",
      f"<strong>Kavurma</strong> – {a('kavurma','Trabzon kasap kavurması')} buzdolabında saklanır, kahvaltıda yumurtayla yenir.")
 + p("Yurt dışına uçuyorsanız bal ve sürülebilir ürünler el bagajında sıvı kuralına takılabilir, kayıtlı bagaja koyun. Süt ve et ürünlerinde gideceğiniz ülkenin gümrük kuralına da bakın.")
 + h2("Kuymak kolisi nasıl hazırlanır?")
 + p(f"Tek hediye alacaksanız bir kuymak takımı yapın. Tereyağı, mısır unu ve peynir yan yana gelince hediye doğrudan sofraya dönüşür. İçine {a('b_kuymak','kuymak tarifinin')} adresini yazmayı unutmayın.")
 + h2("Trabzon'a gitmeden almak")
 + p(f"Listedeki ürünlerin hepsi {a('yoresel','yöresel ürünler')} ve {a('peynirler','peynir')} sayfalarımızda var. Siparişler Araklı'dan Aras Kargo'yla çıkar, 1-3 günde ulaşır. Tereyağı ve peynir ısı muhafazalı paketlenir. 4.000 TL üzerinde kargo ücretsizdir.")))
kelime = lambda s: len(__import__("re").sub(r"<[^>]+>", " ", s).split())
if __name__ == "__main__":
    for b in B: b.pop("img", None); assert len(b["k"])<=60 and len(b["d"])<=155,(b["u"],len(b["k"]),len(b["d"]))
    out = pathlib.Path(__file__).with_name("metin.json")
    # Panel ": " ve "; " sonrasındaki boşluğu siliyor
    fix = lambda s: s.replace(": ", ":&nbsp;").replace("; ", ";&nbsp;") if "style=" not in s else s
    out.write_text(json.dumps({"urun":{str(k):fix(v) for k,v in U.items()}, "blog":[{**b,"h":fix(b["h"])} for b in B]}, ensure_ascii=False, indent=1))
    for k,v in U.items(): print(k, kelime(v), end=" | ")
    for b in B: print("\n", b["u"], kelime(b["h"]), len(b["k"]), len(b["d"]))
