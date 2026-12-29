const cdata = s => s.replace(/^<!\[CDATA\[|\]\]>$/g, "").replace(/&#39;/g, "'").replace(/&quot;/g, '"').replace(/&amp;/g, "&").replace(/\s+/g, " ").trim();

export function feedOku(xml) {
  const l = [];
  for (const p of xml.split("<item>").slice(1)) {
    const al = e => { const a = p.indexOf(`<${e}>`), b = p.indexOf(`</${e}>`, a); return a < 0 || b < 0 ? "" : cdata(p.slice(a + e.length + 2, b).trim()); };
    const fiyat = parseFloat(al("g:sale_price") || al("g:price"));
    if (!(fiyat > 0) || al("g:availability") !== "in stock") continue;
    l.push({ id: al("g:id"), ad: al("title"), fiyat, link: al("link"), aciklama: al("description") });
  }
  return l;
}

export const tl = n => { const [a, b] = n.toFixed(2).split("."); return a.replace(/\B(?=(\d{3})+$)/g, ".") + (b === "00" ? "" : "," + b); };

export const sade = s => s.toLocaleLowerCase("tr").replace(/[ıİ]/g, "i").replace(/ğ/g, "g").replace(/ü/g, "u").replace(/ş/g, "s").replace(/ö/g, "o").replace(/ç/g, "c").replace(/â/g, "a");
const kokler = s => sade(s).split(/[^a-z0-9]+/).filter(k => k.length > 3).map(k => k.slice(0, 5));

export const liste = u => u.map(x => `U${x.id} | ${x.ad} | ${tl(x.fiyat)}`).join("\n");

export function ayrinti(u, metin, enCok = 8) {
  const ara = new Set(kokler(metin));
  return u.map(x => [kokler(x.ad).filter(k => ara.has(k)).length, x]).filter(([n]) => n)
    .sort((a, b) => b[0] - a[0]).slice(0, enCok).map(([, x]) => `U${x.id}: ${x.aciklama}`).join("\n");
}
