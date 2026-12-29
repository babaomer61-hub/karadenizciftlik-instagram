import test from "node:test";
import assert from "node:assert/strict";
import { karar, denetle, bol, isle, dakika } from "../src/index.js";
import { feedOku, tl, ayrinti } from "../src/urun.js";
import { TANITIM, DEVIR, bilgi } from "../src/bilgi.js";

const IG = "17841402950069228", T = Date.parse("2027-01-05T10:00:00Z");
const urun = (id, ad, f, stok = "in stock") => `<item><title>${ad}</title><link>https://www.karadenizciftlik.com/u-${id}</link><description>${ad} aciklama</description><g:id>${id}</g:id><g:price>${f} TL</g:price><g:availability>${stok}</g:availability></item>`;
const XML = "<rss>" + urun(1, "YAYIK TEREYAĞI 1 Kg", "850.00") + urun(2, "İSPİR FASULYESİ 1 Kg", "399.90") + urun(3, "BİTMİŞ ÜRÜN", "10.00", "out of stock") + Array.from({ length: 25 }, (_, i) => urun(100 + i, "Diger " + i, "777.00")).join("");
const U = feedOku(XML);
const msj = (id, kim, sn, message) => ({ id, from: { id: kim }, created_time: new Date(T - sn * 1000).toISOString(), message });

function ortam({ mesajlar, cevaplar = ["Yayık tereyağı 1 kg 850 TL. [U1]"], mod = "canli", kisi = "musteri", gonderHata = 0, durum = {} }) {
  const kv = new Map(Object.entries(durum).map(([k, v]) => [k, JSON.stringify(v)])), giden = [], istem = [];
  globalThis.fetch = async (url, o = {}) => {
    const j = (x, s = 200) => new Response(typeof x === "string" ? x : JSON.stringify(x), { status: s });
    url = String(url);
    if (url.includes("xmlexport")) return j(XML);
    if (url.includes("/conversations")) return j({ data: [{ id: "c1", updated_time: mesajlar.at(-1)?.created_time ?? new Date(T).toISOString(), participants: { data: [{ id: IG, username: "biz" }, { id: "m", username: kisi }] } }] });
    if (o.method === "POST") {
      if (gonderHata-- > 0) return j({ error: { code: 2 } }, 500);
      const b = JSON.parse(o.body); giden.push(b.message.text);
      mesajlar.push({ id: "b" + giden.length, from: { id: IG }, created_time: new Date(T).toISOString(), message: b.message.text });
      return j({ message_id: "b" + giden.length });
    }
    return j({ messages: { data: mesajlar } });
  };
  return { giden, istem, kv, env: { MOD: mod, IG_USER_ID: IG, IG_TOKEN: "x", MODEL: "m", DENEME_HESAPLARI: "deneme_hesap",
    DURUM: { get: async k => kv.has(k) ? JSON.parse(kv.get(k)) : null, put: async (k, v) => void kv.set(k, v) },
    AI: { run: async (_, i) => { istem.push(i); return { choices: [{ message: { content: cevaplar.length > 1 ? cevaplar.shift() : cevaplar[0] } }] }; } } } };
}

test("feed: stokta olmayan alinmaz, fiyat Turkce yazilir", () => {
  assert.equal(U.find(x => x.id === "3"), undefined);
  assert.equal(tl(3499.9), "3.499,90"); assert.equal(tl(7500), "7.500");
  assert.match(ayrinti(U, "ispir fasulye var mı"), /^U2:/);
});
test("fiyat sorusu: tanitim, listedeki fiyat ve urun linki gider", async () => {
  const o = ortam({ mesajlar: [msj("1", "m", 30, "tereyağı kaç tl")] });
  assert.equal((await isle(o.env, T)).cevap, 1);
  assert.equal(o.giden[0], `${TANITIM}\n\nYayık tereyağı 1 kg 850 TL.\nhttps://www.karadenizciftlik.com/u-1`);
  assert.match(o.istem[0].messages[0].content, /U1 \| YAYIK TEREYAĞI 1 Kg \| 850/);
  await isle(o.env, T + 60000); assert.equal(o.giden.length, 1); // ikinci kez yazmaz
});
test("ikinci cevapta tanitim tekrarlanmaz, bot mesaji insan sayilmaz", async () => {
  const m = [msj("1", "m", 30, "tereyağı kaç tl")], o = ortam({ mesajlar: m });
  await isle(o.env, T);
  m.push(msj("2", "m", -100, "tamam peki fasulye")); // +100 sn
  await isle(o.env, T + 130000);
  assert.equal(o.giden.length, 2); assert.ok(!o.giden[1].includes(TANITIM));
});
test("elle yazilmissa susar, Meta'nin hazir cevabindan sonra susmaz", () => {
  const soru = msj("3", "m", 30, "peki");
  assert.equal(karar([msj("1", "m", 900, "a"), msj("2", IG, 600, "elle"), soru], IG, {}, T), null);
  assert.ok(karar([msj("1", "m", 600, "a"), msj("2", IG, 596, "hazır"), soru], IG, {}, T));
});
test("hazir cevap soruyu cevaplanmis saymaz, yorumdan giden hazir mesaj susturmaz", () => {
  const h = "Merhaba, fiyatlar ... Bu cevap otomatik gider.";
  const k = karar([msj("1", "m", 100, "merhaba"), msj("2", "m", 60, "3 kilo tereyağı"), msj("3", IG, 59, h), msj("4", IG, 59, "")], IG, {}, T);
  assert.equal(k.son.id, "2"); assert.equal(k.gecmis.at(-1).content, "3 kilo tereyağı");
  assert.ok(karar([msj("1", IG, 900, h), msj("2", "m", 60, "peki kargo")], IG, {}, T)); // yorumdan başlayan sohbet
  assert.equal(karar([msj("1", "m", 60, "merhaba"), msj("2", IG, 59, h), msj("3", IG, 30, "elle yazdım")], IG, {}, T), null);
  assert.equal(karar([msj("1", "m", 60, "a"), msj("2", IG, 59, h)], IG, { son: "1" }, T), null);
});
test("taze, eski, fotograf ve bizden gelen son mesajda susar", () => {
  for (const m of [[msj("1", "m", 5, "a")], [msj("1", "m", 7200, "a")], [msj("1", "m", 60, "")], [msj("1", "m", 60, "a"), msj("2", IG, 50, "b")]])
    assert.equal(karar(m, IG, {}, T), null);
});
test("denetim: uydurma fiyat, yabanci link, IBAN ve olmayan urun gecmez", () => {
  for (const t of ["Tereyağı 700 TL.", "Bakın https://kotu.com", "TR12 0001 0002 0003 0004 0005 00", "[U999]", ""]) assert.equal(denetle(t, U, ""), null, t);
  assert.equal(denetle("İki ürün var [U1], [U2].", U, "").metin, "İki ürün var,.\nhttps://www.karadenizciftlik.com/u-1\nhttps://www.karadenizciftlik.com/u-2");
  assert.equal(denetle("Kuymaqlık peynir, WhatsApp hattımız 0505 497 61 58.", U, "").metin, "Kuymaklık peynir, WhatsApp hattımız 0505 497 61 58.");
  assert.equal(denetle("Siparişinizi aldım. [DEVRET]", U, "").metin, "Siparişinizi not aldım.");
  assert.ok(denetle("3 kg 2.550 TL, kargo 250 TL.", U, "")); // 3 x 850
  assert.ok(denetle("700 TL'ye veremeyiz.", U, "700 tl olur mu"));
});
test("uydurma fiyatta iki deneme sonra ekibe birakir ve 12 saat susar", async () => {
  const m = [msj("1", "m", 30, "indirim")], o = ortam({ mesajlar: m, cevaplar: ["Size 600 TL olur."] });
  assert.equal((await isle(o.env, T)).devir, 1);
  assert.equal(o.istem.length, 2); assert.equal(o.giden[0], `${TANITIM}\n\n${DEVIR}`);
  m.push(msj("2", "m", -100, "alo")); await isle(o.env, T + 3600000); assert.equal(o.giden.length, 1);
});
test("deneme modunda yalniz izinli hesap, kapalida kimse", async () => {
  for (const [mod, kisi, n] of [["deneme", "musteri", 0], ["deneme", "deneme_hesap", 1], ["kapali", "deneme_hesap", 0]]) {
    const o = ortam({ mesajlar: [msj("1", "m", 30, "fiyat")], mod, kisi }); await isle(o.env, T); assert.equal(o.giden.length, n);
  }
});
test("gonderim hatasinda yeniden dener, 3 denemede birakir", async () => {
  const o = ortam({ mesajlar: [msj("1", "m", 30, "fiyat")], gonderHata: 1 });
  assert.equal((await isle(o.env, T)).hata, 1); assert.equal((await isle(o.env, T + 60000)).cevap, 1);
  const p = ortam({ mesajlar: [msj("1", "m", 30, "fiyat")], gonderHata: 99 });
  for (let i = 0; i < 6; i++) await isle(p.env, T + i * 60000);
  assert.equal(p.istem.length, 3);
});
test("gunluk sinir dolunca yapay zeka cagrilmaz", async () => {
  const o = ortam({ mesajlar: [msj("1", "m", 30, "fiyat")], durum: { "s:c1": { gun: "2027-01-05", adet: 15 } } });
  await isle(o.env, T); assert.equal(o.istem.length, 0); assert.match(o.giden[0], /ekibimize/);
});
test("uzun cevap 1000 bayti gecmeden bolunur; paket kurali yalniz Ocak'ta", () => {
  for (const p of bol("çok uzun şey ".repeat(150))) assert.ok(new TextEncoder().encode(p).length <= 1000);
  assert.match(bilgi("2027-01-15"), /OCAK PAKET/); assert.doesNotMatch(bilgi("2027-02-01"), /OCAK PAKET/);
});
test("dakikada 6 kez bakar, mesaji 10-20 saniyede bir kez cevaplar, degismeyen sohbeti yeniden okumaz", async () => {
  let t = T; const m = [], o = ortam({ mesajlar: m }), asil = globalThis.fetch; let liste = 0, sohbet = 0, an;
  globalThis.fetch = (u, x) => { if (String(u).includes("/conversations")) liste++; else if (String(u).includes("/c1")) sohbet++; if (x?.method === "POST") an = t; return asil(u, x); };
  await dakika(o.env, () => t, async ms => { t += ms; if (!m.length) m.push(msj("1", "m", -5, "tereyağı kaç tl")); }); // 5. saniyede yazdı
  assert.equal(liste, 6); assert.equal(o.giden.length, 1); assert.equal(an - T, 20000); assert.ok(sohbet <= 5, String(sohbet));
});
test("cevap hazirlanirken musteri yazmaya devam ederse eski cevap gitmez", async () => {
  const m = [msj("1", "m", 30, "tereyağı")], o = ortam({ mesajlar: m }), ai = o.env.AI.run;
  o.env.AI.run = async (...a) => { if (m.length === 1) m.push(msj("2", "m", 1, "3 kilo")); return ai(...a); };
  await isle(o.env, T); assert.equal(o.giden.length, 0);
  await isle(o.env, T + 10000); assert.equal(o.giden.length, 1); assert.equal(o.istem[1].messages.at(-1).content, "3 kilo");
});
