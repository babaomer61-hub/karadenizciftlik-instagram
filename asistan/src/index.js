// Instagram mesajlarını yapay zekâyla cevaplar. Her dakika çalışır, o dakika içinde 10 saniyede bir bakar. Mesaj içeriğini hiçbir yere kaydetmez.
import { yonerge, DEVIR, TANITIM, SITE, KARGO, UCRETSIZ_KARGO, EN_AZ } from "./bilgi.js";
import { feedOku, liste, ayrinti } from "./urun.js";

const GRAPH = "https://graph.facebook.com/v26.0";
const FEED = `${SITE}/xmlexport/export.php?id=1&source=softtr`;
const SN = 1000, DK = 60 * SN, SAAT = 60 * DK;
export const AYAR = {
  aralik: 10 * SN,      // iki bakış arası
  bekle: 7 * SN,        // müşteri yazmayı bitirsin
  enEski: 60 * DK,      // daha eski mesaja karışma
  insan: 3 * SAAT,      // sohbette biri bizden elle yazdıysa bu kadar sus
  otomatik: 15 * SN,    // Meta'nın hazır cevabı bu kadar çabuk gelir, elle yazılmış sayılmaz
  devir: 12 * SAAT,     // ekibe bırakılan sohbette sus
  gunluk: 15,           // kişi başı günlük cevap
  deneme: 3,
};

async function graph(env, yol, { sorgu, govde } = {}) {
  const r = await fetch(`${GRAPH}/${yol}${sorgu ? "?" + new URLSearchParams(sorgu) : ""}`, {
    method: govde ? "POST" : "GET", body: govde && JSON.stringify(govde),
    headers: { Authorization: `Bearer ${env.IG_TOKEN}`, "Content-Type": "application/json" },
  });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(`Instagram ${r.status} kod ${j.error?.code ?? "?"}/${j.error?.error_subcode ?? "-"}`);
  return j;
}

export async function urunler(env, simdi) {
  const k = await env.DURUM.get("urunler", "json");
  if (k && simdi - k.zaman < SAAT) return k.liste;
  try {
    const r = await fetch(FEED);
    const l = r.ok ? feedOku(await r.text()) : [];
    if (l.length < 20) throw new Error("ürün listesi eksik");
    await env.DURUM.put("urunler", JSON.stringify({ zaman: simdi, liste: l }));
    return l;
  } catch (e) {
    if (k && simdi - k.zaman < 24 * SAAT) return k.liste; // site kısa süre kapalıysa son bilinen liste
    throw e;
  }
}

// Sohbete cevap verilecek mi? Verilecekse müşterinin cevapsız mesajlarını döndürür.
export function karar(mesajlar, ig, durum, simdi) {
  const m = [...mesajlar].sort((a, b) => Date.parse(a.created_time) - Date.parse(b.created_time)), biz = x => x.from?.id === ig;
  // Business Suite'in hazır cevapları "otomatik gider" diye biter; cevap da elle yazılmış da sayılmaz, soru yine cevaplanır.
  const cabuk = i => { const o = m.slice(0, i).findLast(y => !biz(y)); return Boolean(o) && Date.parse(m[i].created_time) - Date.parse(o.created_time) <= AYAR.otomatik; };
  const hazir = (x, i) => biz(x) && !durum.bot?.includes(x.id) && (/otomatik gider/i.test(x.message ?? "") || (!x.message?.trim() && cabuk(i)));
  const cevabimiz = m.findLastIndex((x, i) => biz(x) && !hazir(x, i)), sonSoru = m.findLastIndex(x => !biz(x)), son = m[sonSoru];
  if (!son?.from?.id || cevabimiz > sonSoru || durum.son === son.id) return null;
  const yas = simdi - Date.parse(son.created_time);
  if (yas < AYAR.bekle || yas > AYAR.enEski || simdi < (durum.sus ?? 0)) return null;
  if (m.some((x, i) => biz(x) && !hazir(x, i) && !cabuk(i) && !durum.bot?.includes(x.id) && simdi - Date.parse(x.created_time) <= AYAR.insan)) return null; // elle yazılmış
  if (!m.slice(cevabimiz + 1).some(x => !biz(x) && x.message?.trim())) return null; // fotoğraf, beğeni, hikâye paylaşımı: insana kalır
  return { son, kisi: son.from.id, gecmis: m.slice(0, sonSoru + 1).filter(x => x.message?.trim()).map(x => ({ role: biz(x) ? "assistant" : "user", content: x.message.slice(0, 600) })) };
}

const sayi = s => parseFloat(s.replace(/\.(?=\d{3}(\D|$))/g, "").replace(",", "."));
const TUTAR = /(\d[\d.]*(?:,\d{1,2})?)\s*(?:TL\b|₺|lira)/gi;

// Yapay zekânın yazdığını denetler. Uygun değilse null döner, metin müşteriye gitmez.
export function denetle(metin, u, soru) {
  let t = (metin || "").replace(/<think>[\s\S]*?<\/think>/g, "").trim();
  const devret = /\[DEVRET\]/i.test(t);
  t = t.replace(/\[DEVRET\]/gi, "");
  if (/https?:|www\./i.test(t.replaceAll(SITE, "")) || /\bTR\s?\d{2}[\d\s]{10,}/.test(t)) return null;
  t = t.replace(/\S+/g, k => /whatsapp|www|\.com|@/i.test(k) ? k : k.replace(/q/g, "k").replace(/Q/g, "K").replace(/w/g, "v").replace(/W/g, "V")); // model bazen "Kuymaqlık" yazıyor
  const serbest = [KARGO, UCRETSIZ_KARGO, EN_AZ, ...[...soru.matchAll(TUTAR)].map(x => sayi(x[1]))];
  const uygun = n => serbest.some(s => Math.abs(s - n) < 0.011) || u.some(x => {
    for (let a = 1; a <= 20; a++) if (Math.abs(x.fiyat * a - n) < 0.011 || Math.abs(x.fiyat * a + KARGO - n) < 0.011) return true;
    return false;
  });
  for (const x of t.matchAll(TUTAR)) if (!uygun(sayi(x[1]))) return null;
  const kod = new Set([...t.matchAll(/U(\d+)\b/g)].map(x => x[1])); // linkler metnin içine değil sonuna yazılır
  const link = [...kod].map(id => u.find(y => y.id === id)?.link);
  t = t.replace(/\[U\d+(?:\s*,\s*U\d+)*\]/g, "");
  if (link.includes(undefined) || /\[|\]|\bU\d+/.test(t)) return null;
  t = t.replace(/(siparişinizi) (aldı[mk])/gi, "$1 not $2"); // onayı ekip verir
  t = t.replace(/\*+/g, "").replace(/[ \t]+/g, " ").replace(/ ([.,!?])/g, "$1").replace(/\n{3,}/g, "\n\n").trim();
  if (!t && !devret) return null;
  return { metin: [t, ...link.slice(0, 2)].filter(Boolean).join("\n"), devret };
}

export async function uret(env, u, gecmis, simdi) {
  const gun = new Date(simdi).toLocaleDateString("sv", { timeZone: "Europe/Istanbul" });
  const soru = gecmis.filter(x => x.role === "user").map(x => x.content).join("\n");
  const mesajlar = [{ role: "system", content: yonerge(gun, liste(u), ayrinti(u, soru)) }, ...gecmis];
  for (let i = 0; i < 2; i++) {
    const r = await env.AI.run(env.MODEL, { messages: mesajlar, max_completion_tokens: 500, temperature: 0.2, chat_template_kwargs: { enable_thinking: false } });
    const c = denetle(r?.choices?.[0]?.message?.content ?? r?.response, u, soru);
    if (c) return c;
  }
  return { metin: "", devret: true };
}

// Instagram bir mesajda 1000 bayt kabul eder, Türkçe harfler iki bayttır.
export function bol(metin, sinir = 950) {
  const boy = s => new TextEncoder().encode(s).length, p = [];
  for (const s of metin.split(/(?<=[\s])/)) {
    if (p.length && boy(p.at(-1) + s) <= sinir) p[p.length - 1] += s; else p.push(s);
  }
  return p.map(s => s.trim()).filter(Boolean);
}

// bellek: aynı dakikadaki bakışlar arasında tutulur. KV yeni yazılanı 60 saniyeye kadar geç gösterebilir.
export async function isle(env, simdi = Date.now(), bellek = { durum: new Map(), bakildi: new Map() }) {
  if (!["deneme", "canli"].includes(env.MOD)) return { mod: "kapali" };
  const say = { bakilan: 0, cevap: 0, devir: 0, hata: 0 };
  const s = await graph(env, `${env.IG_USER_ID}/conversations`, { sorgu: { platform: "instagram", fields: "id,updated_time,participants", limit: 12 } });
  const izinli = (env.DENEME_HESAPLARI || "").split(",").map(x => x.trim()).filter(Boolean);
  for (const c of s.data ?? []) {
    if (simdi - Date.parse(c.updated_time) > AYAR.enEski) continue;
    if (env.MOD === "deneme" && !c.participants?.data?.some(p => p.id !== env.IG_USER_ID && izinli.includes(p.username))) continue;
    if (bellek.bakildi.get(c.id) === c.updated_time) continue;
    say.bakilan++;
    const ad = `s:${c.id}`;
    try {
      const d = bellek.durum.get(ad) ?? (await env.DURUM.get(ad, "json")) ?? {};
      const bak = async () => karar((await graph(env, c.id, { sorgu: { fields: "messages.limit(12){id,created_time,from,message}" } })).messages?.data ?? [], env.IG_USER_ID, d, simdi);
      const k = await bak();
      if (!k) {
        if (simdi - Date.parse(c.updated_time) > AYAR.bekle) bellek.bakildi.set(c.id, c.updated_time);
        continue;
      }
      const gun = new Date(simdi).toISOString().slice(0, 10);
      const adet = d.gun === gun ? d.adet : 0;
      const dolu = adet >= AYAR.gunluk;
      const yaz = x => { bellek.durum.set(ad, x); return env.DURUM.put(ad, JSON.stringify(x), { expirationTtl: 7 * 86400 }); };
      const kaydet = x => yaz({ ...d, gun, adet: adet + 1, son: k.son.id, ...x });
      const cevap = dolu ? { metin: "", devret: true } : await uret(env, await urunler(env, simdi), k.gecmis, simdi);
      if ((await bak())?.son.id !== k.son.id) continue; // cevap hazırlanırken müşteri devam etti ya da biri cevapladı
      let metin = cevap.metin || DEVIR;
      if (cevap.devret && cevap.metin) metin += `\n\n${DEVIR}`;
      if (simdi - (d.tanitim ?? 0) > 24 * SAAT) metin = `${TANITIM}\n\n${metin}`;
      const yeni = { tanitim: d.tanitim ?? 0, sus: cevap.devret ? simdi + AYAR.devir : 0 };
      if (metin.startsWith(TANITIM)) yeni.tanitim = simdi;
      const ilk = d.deneme?.id === k.son.id ? d.deneme.adet : 0;
      await kaydet(yeni); // önce yaz, sonra gönder: yarıda kesilirse ikinci kez gitmez
      const bot = [...(d.bot ?? [])];
      try {
        for (const p of bol(metin)) {
          const g = await graph(env, `${env.IG_USER_ID}/messages`, { govde: { recipient: { id: k.kisi }, message: { text: p } } });
          if (g.message_id) bot.push(g.message_id);
        }
      } catch (e) {
        if (bot.length === (d.bot ?? []).length && ilk + 1 < AYAR.deneme)
          await yaz({ ...d, deneme: { id: k.son.id, adet: ilk + 1 } });
        throw e;
      }
      await kaydet({ ...yeni, bot: bot.slice(-20) });
      say.cevap++; if (cevap.devret) say.devir++;
    } catch (e) {
      say.hata++;
      console.error("sohbet işlenemedi:", e.message);
    }
  }
  return say;
}

export async function dakika(env, saat = Date.now, uyu = ms => new Promise(r => setTimeout(r, ms))) {
  const bas = saat(), bellek = { durum: new Map(), bakildi: new Map() };
  for (let tur = 0; tur < DK / AYAR.aralik; tur++) {
    const kalan = bas + tur * AYAR.aralik - saat();
    if (kalan > 0) await uyu(kalan);
    if (saat() - bas > DK - AYAR.aralik + SN) break; // sonraki dakikanın çalışması devralır
    const s = await isle(env, saat(), bellek).catch(e => { console.error("bakılamadı:", e.message); return {}; });
    if (s.cevap || s.hata) console.log(JSON.stringify(s));
  }
}

export default {
  async scheduled(_, env, ctx) { ctx.waitUntil(dakika(env)); },
  async fetch() { return new Response("ok"); },
};
