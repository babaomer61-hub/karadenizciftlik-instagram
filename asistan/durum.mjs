// Asistan neden cevap verdi ya da vermedi? Yalnız okur; mesaj içeriği ve müşteri adı yazmaz (kayıtlar herkese açık).
import { readFileSync } from "node:fs";
import { karar } from "./src/index.js";

const v = JSON.parse(readFileSync(new URL("wrangler.jsonc", import.meta.url), "utf8").replace(/^\s*\/\/.*$/gm, ""));
const { IG_USER_ID: ig, MOD, DENEME_HESAPLARI } = v.vars, simdi = Date.now();
const once = t => t ? `${Math.round((simdi - (typeof t === "number" ? t : Date.parse(t))) / 6000) / 10} dk önce` : "-";
async function al(url, anahtar, ham) {
  const r = await fetch(url, { headers: { Authorization: `Bearer ${anahtar}` } });
  if (ham) return r.ok ? r.text() : null;
  const j = await r.json().catch(() => ({}));
  if (!r.ok) console.log("HATA", r.status, j.error?.code ?? "", j.error?.message ?? JSON.stringify(j.errors ?? ""));
  return j;
}
const cf = `https://api.cloudflare.com/client/v4/accounts/${process.env.CLOUDFLARE_ACCOUNT_ID}`, ca = process.env.CLOUDFLARE_API_TOKEN;
const g = "https://graph.facebook.com/v26.0", ia = process.env.IG_TOKEN;

const [z, sir, ns, s] = await Promise.all([
  al(`${cf}/workers/scripts/${v.name}/schedules`, ca), al(`${cf}/workers/scripts/${v.name}/secrets`, ca),
  al(`${cf}/storage/kv/namespaces?per_page=100`, ca),
  al(`${g}/${ig}/conversations?platform=instagram&limit=15&fields=id,updated_time,participants`, ia),
]);
console.log("mod:", MOD, "| zamanlayıcı:", z.result?.schedules?.map(x => `${x.cron} (${x.created_on})`).join() || "YOK", "| sırlar:", sir.result?.map(x => x.name).join() || "YOK");
const kv = ns.result?.find(x => x.title === `${v.name}-durum`)?.id;
const oku = async ad => { const t = kv && await al(`${cf}/storage/kv/namespaces/${kv}/values/${encodeURIComponent(ad)}`, ca, true); return t ? JSON.parse(t) : null; };
const an = await fetch("https://api.cloudflare.com/client/v4/graphql", { method: "POST", headers: { Authorization: `Bearer ${ca}` }, body: JSON.stringify({ query: `{viewer{accounts(filter:{accountTag:"${process.env.CLOUDFLARE_ACCOUNT_ID}"}){workersInvocationsAdaptive(limit:20,filter:{scriptName:"${v.name}",datetime_geq:"${new Date(simdi - 15 * 60000).toISOString()}"}){sum{requests errors subrequests} quantiles{cpuTimeP50 cpuTimeP99} dimensions{status}}}}}` }) }).then(r => r.json()).catch(() => ({}));
console.log("son 15 dk çalışma:", JSON.stringify(an.data?.viewer?.accounts?.[0]?.workersInvocationsAdaptive ?? an.errors?.[0]?.message ?? "bilgi yok"));
console.log("ürün listesi:", once((await oku("urunler"))?.zaman));
const izinli = DENEME_HESAPLARI.split(",");
const sohbet = (s.data ?? []).map(c => ({ ...c, deneme: c.participants?.data?.some(p => izinli.includes(p.username)) }));
console.log("son sohbetler:", sohbet.map(c => `${c.deneme ? "DENEME " : ""}${once(c.updated_time)}`).join(" | "));
for (const c of sohbet.filter(c => MOD === "canli" || c.deneme).slice(0, 5)) {
  const [m, d] = await Promise.all([al(`${g}/${c.id}?fields=messages.limit(12){id,created_time,from,message}`, ia), oku(`s:${c.id}`)]);
  const l = m.messages?.data ?? [];
  console.log("\nsohbet:", once(c.updated_time));
  for (const x of l) console.log(`  ${x.created_time} ${x.from?.id === ig ? (d?.bot?.includes(x.id) ? "ASİSTAN" : "BİZ") : "MÜŞTERİ"} ${x.message?.length ?? 0} harf`);
  console.log("  kayıt:", d ? JSON.stringify({ adet: d.adet, sus: d.sus ? once(d.sus) : 0, bot: d.bot?.length ?? 0, deneme: d.deneme?.adet, sonGoruldu: d.son === l[0]?.id }) : "yok", "| şimdi cevap verir mi:", Boolean(karar(l, ig, d ?? {}, simdi)));
}
