/* tarif yazilari: malzeme ve adimlari sayfadaki listelerden okuyup Recipe semasi yazar */
function tarif(){
if(d.getElementById('kc-tarif-ld'))return;
var c=g('.kc-kz-post'),b=g('.blog-detay-title h1');if(!c||!b)return;
var bas=null,ul=null,ol=null,kisi='';
c.querySelectorAll('h2,h3,ul,ol').forEach(function(e){if(ol)return;var t=e.tagName;
if(t==='UL'){ul=e;return}
if(t==='OL'){if(bas&&ul)ol=e;return}
var y=e.textContent.trim(),k=y.match(/([0-9]+)[^0-9]*(?:[0-9]+ )?kişilik/);
if(k)kisi=k[0];
if(/tarifi/i.test(y))bas=y});
if(!ol)return;
var L=function(x){return Array.prototype.map.call(x.querySelectorAll('li'),function(l){return l.textContent.trim().split('  ').join(' ')}).filter(Boolean)},
ad=bas.split('(')[0].trim().replace(/^(Adım adım|Evde) /i,''),u=location.origin+P,o=g('meta[property="og:image"]'),a=g('meta[name="description"]'),
r={'@context':'https://schema.org','@type':'Recipe','@id':u+'#tarif','name':ad.charAt(0).toLocaleUpperCase('tr')+ad.slice(1),'url':u,'inLanguage':'tr-TR','recipeCuisine':'Karadeniz mutfağı','author':{'@type':'Organization','name':'Karadeniz Çiftlik','url':location.origin+'/'},'recipeIngredient':L(ul),'recipeInstructions':L(ol).map(function(x){return{'@type':'HowToStep','text':x}})};
if(o&&o.content)r.image=[o.content];if(a)r.description=a.content;if(kisi)r.recipeYield=kisi;
var s=d.createElement('script');s.type='application/ld+json';s.id='kc-tarif-ld';s.textContent=JSON.stringify(r);d.head.appendChild(s);
}
