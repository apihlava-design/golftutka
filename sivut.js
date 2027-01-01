// node sivut.js : tekee mallien omat sivut (mailat/), sivukartan ja robots.txt:n index.html:n hinnoista.
// Hinnat ja kortit tulevat etusivun omasta koodista, joten ne ovat aina samat kuin etusivulla.
const fs=require('fs'),H=fs.readFileSync('index.html','utf8'),OS='https://golftutka.fi/';
const s=[...H.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(x=>x[1]).find(x=>x.includes('const STOCK='));
const {ALL,CT,BR,SH,S,list,cmp,card,eur,val,frt,slug,chk,meta}=new Function(s.slice(s.indexOf('{')+1,s.indexOf('function draw(){'))+';return{ALL,CT,BR,SH,S,list,cmp,card,eur,val,frt,slug,chk,meta}')();
const YKS={dr:'draiveri',fw:'väyläpuu',hy:'hybridi',di:'driving iron',ir:'rautasetti',we:'wedge',pu:'putteri',em:'etäisyysmittari',lm:'lyöntitutka'},LA=['em','gp','lm'];
const yks=m=>m.c=='gp'?/^(Approach (S\d|J)|iON|G[56]$|[VX]5$|Playmaker|Eclipse)/.test(m.n)?'golfkello':'GPS-laite':YKS[m.c];
// Tietosuojaseloste julkaistaan vasta, kun rekisterinpitäjän nimi on tässä (tai esikatseluna: node sivut.js --esikatselu)
const NIMI='Anssi Pihlava',ESI=process.argv.includes('--esikatselu'),TS=NIMI||ESI;
const e=x=>String(x).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;');
const lue=f=>{try{return fs.readFileSync(f,'utf8')}catch{return''}};
fs.mkdirSync('mailat',{recursive:true});
// Yhteiset tiedostot etusivulta: tyyli, fontti ja logo
const font=H.match(/url\(data:font\/woff2;base64,([^)]+)\)/)[1],logo=H.match(/class="logo"[^>]*src="data:image\/webp;base64,([^"]+)"/)[1],ikoni=H.match(/rel="icon"[^>]*base64,([^"]+)"/)[1];
fs.writeFileSync('mailat/archivo.woff2',Buffer.from(font,'base64'));fs.writeFileSync('mailat/logo.webp',Buffer.from(logo,'base64'));fs.writeFileSync('mailat/ikoni.png',Buffer.from(ikoni,'base64'));
const css=[...H.matchAll(/<style>([\s\S]*?)<\/style>/g)].map(x=>x[1]).join('\n').replace(/data:font\/woff2;base64,[^)]+/,'archivo.woff2');
fs.writeFileSync('mailat/tyyli.css',css+`
.top{padding-bottom:22px}.top .logo{height:84px}.top a{color:#fff}.top h1{margin-top:14px;font-size:clamp(28px,5vw,42px)}
.polku{font-size:15px;margin-top:14px}.polku a{display:inline-block;padding:8px 0}
.s{padding-block:22px 48px}.s p{max-width:65ch}.s h2{font-size:22px;margin:32px 0 10px}.s .card{max-width:640px}
.lst{list-style:none;margin:0;padding:0}.lst li{display:flex;justify-content:space-between;gap:16px;border-top:1px solid var(--line);padding:4px 0;align-items:center}
.lst a,.s p a{color:var(--link);font-weight:650;text-underline-offset:3px}.lst a{padding:9px 0}.lst span{flex:none;white-space:nowrap;text-align:right}.lst small{color:var(--mut);font-weight:400}
.cta{display:inline-flex;align-items:center;min-height:48px;padding:0 20px;border-radius:12px;background:var(--turf);color:#fff!important;text-decoration:none;font-weight:650}
footer a{color:var(--link)}
`);
// v = polku juureen
const sivu=({v,title,desc,url,h1,polku,body,ld,idx=true})=>`<!DOCTYPE html>
<html lang="fi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>${e(title)}</title>
<meta name="description" content="${e(desc)}">
${idx?'':'<meta name="robots" content="noindex,follow">\n'}<link rel="canonical" href="${OS+url}">
<link rel="icon" type="image/png" href="${v}mailat/ikoni.png">
<link rel="stylesheet" href="${v}mailat/tyyli.css">
${ld?`<script type="application/ld+json">${JSON.stringify(ld).replace(/</g,'\\u003c')}</script>\n`:''}</head>
<body>
<header class="top"><div class="wrap"><a href="${v}"><img class="logo" width="403" height="480" alt="golftutka.fi, etusivulle" src="${v}mailat/logo.webp"></a>
<nav class="polku" aria-label="Murupolku">${polku.map(([n,u])=>u==null?`<span aria-current="page">${e(n)}</span>`:`<a href="${v+u}">${e(n)}</a>`).join(' › ')}</nav>
<h1>${e(h1)}</h1></div></header>
<main class="wrap s">
${body}
</main>
<footer><div class="wrap"><div><h2>Mistä hinnat tulevat</h2><p>Golftutka vertaa uusien golfmailojen, etäisyysmittareiden, golfkellojen ja lyöntitutkien hintoja ${Object.keys(SH).length} verkkokaupassa. Päivä hinnan alla kertoo, milloin se on viimeksi tarkistettu. Hinnat saattavat päivittyä viiveellä, joten tarkista lopullinen hinta aina kaupasta.</p></div><div><h2>Palaute</h2><p>Huomasitko virheen? Kirjoita osoitteeseen <a href="mailto:info@golftutka.fi">info@golftutka.fi</a>.${TS?` <a href="${v}mailat/tietosuoja.html">Tietosuojaseloste</a>`:''}</p></div></div></footer>
</body>
</html>
`;
const murut=p=>({'@type':'BreadcrumbList',itemListElement:p.map(([n,u],i)=>({'@type':'ListItem',position:i+1,name:n,item:OS+u}))});
// Sivukartan päiväys vaihtuu vain, kun sivulla muuttuu muutakin kuin tarkistuspäivä
const vanha=Object.fromEntries([...lue('sitemap.xml').matchAll(/<loc>([^<]+)<\/loc><lastmod>([^<]+)/g)].map(x=>[x[1],x[2]]));
const pv=new Date().toLocaleDateString('sv-SE',{timeZone:'Europe/Helsinki'}),kartta=[[OS,pv]],uudet=new Set();
const kirjoita=(f,url,t,idx)=>{uudet.add(f);const w=lue(f),p=x=>x.replace(/Tarkistettu [\d.]+/g,'');if(w!=t)fs.writeFileSync(f,t);if(idx)kartta.push([OS+url,p(w)==p(t)&&vanha[OS+url]||pv])};
const LK=Object.fromEntries(Object.entries(CT).map(([k,n])=>[k,n.toLowerCase().replace(/ /g,'-').replace(/ä/g,'a').replace(/ö/g,'o')]));
S.reg='uk';S.sort='p';let yht=0,ind=0;const hub=[];
// Oikeakätisten hinta ensin: pelkkä vasenkätinen erikoishinta ei saa näyttää koko mailan hinnalta
const paa=r=>{const x=r.o.filter(o=>o.h!='L');return x.length?x:r.o},alin=r=>Math.min(...paa(r).map(o=>o.p));
const rivi=(r,v)=>`<li><a href="${v}mailat/${slug(r.m)}">${BR[r.m.b]} ${e(r.m.n)}</a><span>alk. ${eur(alin(r))}<br><small>${kpl(r)}</small></span></li>`;
const kauppoja=r=>new Set(r.o.map(o=>o.s)).size,kpl=r=>(n=>n==1?'1 kauppa':n+' kauppaa')(kauppoja(r));
for(const c of Object.keys(CT)){
 S.cat=c;const L=list().sort(cmp.n),dir='mailat/'+LK[c];fs.mkdirSync(dir,{recursive:true});
 const ry=`mailat/${LK[c]}/`;hub.push([c,ry,L.length]);
 for(const r of L){
  const{m,o}=r,nimi=BR[m.b]+' '+m.n,url='mailat/'+slug(m),P=paa(r),hinnat=P.map(x=>x.p),lo=Math.min(...hinnat),hi=Math.max(...hinnat),hv=P.find(x=>x.p==lo&&x.vs)||P.find(x=>x.p==lo),vl=P.length<o.length?o.filter(x=>x.h=='L').sort((a,b)=>a.p-b.p)[0]:0,n=kauppoja(r),idx=n>1;
  const tila=P.map(x=>[x,frt(x)]).filter(x=>x[1]!=null).sort((a,b)=>a[0].p+a[1]-b[0].p-b[1])[0];
  const polku=[['Golftutka',''],[CT[c],ry],[nimi,url]];
  const k=L.filter(x=>x!=r&&x.m.b==m.b).sort((a,b)=>Math.abs((a.m.y||0)-(m.y||0))-Math.abs((b.m.y||0)-(m.y||0))||kauppoja(b)-kauppoja(a)).slice(0,6);
  const muut=L.filter(x=>x.m.b!=m.b&&!x.m.w==!m.w).sort((a,b)=>Math.abs(alin(a)-lo)-Math.abs(alin(b)-lo)).slice(0,6);
  const intro=`${nimi} ${yks(m)} maksaa halvimmillaan ${eur(lo)} (${SH[hv.s][0]}${hv.h=='L'?', vasenkätinen':''}${hv.vs?'':', varastotilanne tarkistettava'}).${n>1?` Vertailussa on ${n} kauppaa${hi>lo?`, ja kallein hinta on ${eur(hi)}`:''}.`:' Löysimme tuotteen yhdestä seuratusta kaupasta.'}${tila?` Halvin hinta Suomeen toimitettuna on ${eur(tila[0].p+tila[1])} (${SH[tila[0].s][0]}).`:''}${vl?` Vasenkätinen versio maksaa halvimmillaan ${eur(vl.p)} (${SH[vl.s][0]}).`:''}`;
  kirjoita(url,url,sivu({v:'../../',idx,url,title:`${nimi} ${yks(m)} – hinta alk. ${eur(lo)} | Golftutka`,desc:`${nimi} ${yks(m)}: vertaa hintoja, toimituskuluja ja varastotilannetta. ${n>1?n+' kauppaa, h':'H'}alvin hinta ${eur(lo)}.`,h1:`${nimi} ${yks(m)}: hintavertailu`,polku:[...polku.slice(0,2),[nimi,null]],
   ld:{'@context':'https://schema.org','@graph':[murut(polku),{'@type':'Product',name:`${nimi} ${yks(m)}`,brand:{'@type':'Brand',name:BR[m.b]},category:CT[c],url:OS+url,offers:{'@type':'AggregateOffer',priceCurrency:'EUR',lowPrice:lo.toFixed(2),highPrice:hi.toFixed(2),offerCount:P.length}}]},
   body:`<p>${e(intro)}</p>\n${card(r,false).replace(/<h3>.*?<\/h3>/,'<h2 style="margin:0">Hinnat kaupoittain</h2>')}\n<p style="margin-top:24px"><a class="cta" href="../../">${LA.includes(c)?'Avaa koko vertailu':'Vertaa kaikkia mailoja'}</a></p>${k.length?`\n<h2>Muut mallit: ${BR[m.b]}</h2><ul class="lst">${k.map(x=>rivi(x,'../../')).join('')}</ul>`:''}${muut.length?`\n<h2>Samanhintaiset ${CT[c].toLowerCase()}</h2><ul class="lst">${muut.map(x=>rivi(x,'../../')).join('')}</ul>`:''}`}),idx);
  yht++;ind+=idx}
 const mk=Object.keys(BR).filter(b=>L.some(r=>r.m.b==b)),p=[['Golftutka',''],[CT[c],ry]];
 kirjoita(dir+'/index.html',ry,sivu({v:'../../',url:ry,title:`${CT[c]}: hintavertailu, ${L.length} mallia | Golftutka`,desc:`Vertaa hintoja: ${L.length} mallia, ${mk.map(b=>BR[b]).join(', ')}. Halvin hinta ja toimituskulut suomalaisista ja eurooppalaisista verkkokaupoista.`,h1:`${CT[c]}: hintavertailu`,polku:[p[0],[CT[c],null]],ld:{'@context':'https://schema.org',...murut(p)},
  body:`<p>${L.length} mallia ${mk.length} valmistajalta. Valitse malli, niin näet hinnat kaupoittain.</p>`+mk.map(b=>`\n<h2>${BR[b]}</h2><ul class="lst">${L.filter(r=>r.m.b==b).map(r=>rivi(r,'../../')).join('')}</ul>`).join('')}),true)}
kirjoita('mailat/index.html','mailat/',sivu({v:'../',url:'mailat/',title:'Kaikki golfmailat ja mittarit tuoteryhmittäin | Golftutka',desc:'Hintavertailu tuoteryhmittäin: draiverit, puumailat, hybridit, rautasetit, wedget, putterit, etäisyysmittarit, golfkellot ja lyöntitutkat.',h1:'Kaikki golfmailat ja mittarit',polku:[['Golftutka',''],['Kaikki tuotteet',null]],
 body:`<ul class="lst">${hub.map(([c,u,n])=>`<li><a href="../${u}">${CT[c]}</a><span>${n} mallia</span></li>`).join('')}</ul><p style="margin-top:24px"><a class="cta" href="../">Avaa hintavertailu</a></p>`}),true);
if(TS){const u='mailat/tietosuoja.html',s=sivu({v:'../',url:u,idx:true,title:'Tietosuojaseloste | Golftutka',desc:'Mitä tietoja Golftutka käsittelee, miksi ja kuinka kauan.',h1:'Tietosuojaseloste',polku:[['Golftutka',''],['Tietosuojaseloste',null]],body:`<p>Päivitetty 1.1.2027</p>
<p>Golftutkaa voi käyttää ilman kirjautumista ja nimeä. Emme käytä mainosseurantaa emmekä kävijäanalytiikkaa, emmekä myy tietoja. Henkilötietoja käsittelemme lähinnä silloin, kun lähetät meille sähköpostia.</p>
<h2>Rekisterinpitäjä</h2><p>${e(NIMI||'[NIMI PUUTTUU]')}, Golftutka (golftutka.fi)<br>Sähköposti: <a href="mailto:info@golftutka.fi">info@golftutka.fi</a></p>
<h2>Mitä tietoja käsittelemme ja miksi</h2>
<p><b>Palaute ja muut viestit.</b> Kun lähetät sähköpostia, saamme osoitteesi, mahdollisen nimesi ja viestin sisällön. Palautelomake avaa oman sähköpostisi ja lisää viestiin sivun version, kielen, näytön leveyden ja valitun mailatyypin. Näet nämä tiedot ennen lähettämistä. Käytämme viestejä vastaamiseen, virheiden korjaamiseen ja sivuston kehittämiseen.</p>
<p><b>Kauppojen yhteydenotot.</b> Jos ilmoitat kaupan puolesta tuotteesta, käsittelemme yhteystietojasi ja viestiäsi tuotteen tarkistamiseen ja yhteydenpitoon.</p>
<p><b>Tekniset lokitiedot.</b> Sivuston palvelin voi tallentaa vierailusta esimerkiksi IP-osoitteen, ajan, pyydetyn sivun ja selaimen tiedot. Niitä tarvitaan sivuston toimintaan ja väärinkäytösten estoon.</p>
<p>Käsittelyn oikeusperuste on oikeutettu etu: vastaamme saamiimme viesteihin, kehitämme sivustoa ja pidämme sen turvallisena. Viestin lähettäminen on vapaaehtoista.</p>
<h2>Selaimen muisti ja evästeet</h2><p>Sivusto tallentaa valitsemasi kielen ja hakuehdot oman selaimesi muistiin, jotta ne säilyvät seuraavaan käyntiin. Tietoja ei lähetetä meille, ja voit poistaa ne selaimen asetuksista. Palveluntarjoajan suojaus voi käyttää teknisiä evästeitä, joilla se erottaa kävijät haittaohjelmista.</p>
<h2>Kuka tietoja käsittelee</h2><p>Sivuston palvelimen ja sähköpostin tarjoaa Polar55. Viestit voidaan ohjata Googlen Gmail-postilaatikkoon, ja niiden lukemisessa ja koosteiden tekemisessä voidaan käyttää Anthropicin Claude-tekoälypalvelua. Emme luovuta viestejä vertailun kaupoille tai muille ulkopuolisille, ellei laki velvoita siihen.</p>
<p>Google ja Anthropic voivat käsitellä tietoja myös EU- ja ETA-alueen ulkopuolella, kuten Yhdysvalloissa. Siirrossa käytetään tietosuoja-asetuksen mukaista siirtoperustetta, esimerkiksi komission hyväksymiä vakiosopimuslausekkeita. Saat lisätietoja kysymällä meiltä.</p>
<h2>Kuinka kauan tietoja säilytetään</h2><p>Poistamme viestit viimeistään 12 kuukauden kuluttua siitä, kun asia on käsitelty. Palautteista tehdyt koosteet voivat säilyä pidempään, mutta niissä ei ole nimiä eikä yhteystietoja. Palvelimen lokit säilyvät palveluntarjoajan säilytysajan mukaan.</p>
<h2>Linkit kauppoihin</h2><p>Kun siirryt linkistä verkkokauppaan, kauppa vastaa itse tietojesi käsittelystä oman tietosuojaselosteensa mukaan.</p>
<h2>Oikeutesi</h2><p>Voit pyytää nähtäväksi, korjattavaksi tai poistettavaksi tietosi. Voit myös vastustaa käsittelyä tai pyytää sen rajoittamista. Kirjoita osoitteeseen <a href="mailto:info@golftutka.fi">info@golftutka.fi</a>. Vastaamme viimeistään kuukauden kuluessa. Emme tee sinusta automaattisia päätöksiä.</p>
<p>Jos tietojasi on mielestäsi käsitelty väärin, voit tehdä valituksen <a href="https://tietosuoja.fi/">tietosuojavaltuutetun toimistolle</a>.</p>
<h2>Muutokset</h2><p>Päivitämme tätä selostetta, jos käsittely muuttuu. Päiväys on sivun alussa.</p>`});
 if(ESI){const b=(f,m)=>`data:${m};base64,`+fs.readFileSync('mailat/'+f,'base64');fs.writeFileSync('/home/claude/Tietosuojaseloste.html',s.replace('<link rel="stylesheet" href="../mailat/tyyli.css">','<style>'+lue('mailat/tyyli.css').replace('archivo.woff2',b('archivo.woff2','font/woff2'))+'</style>').replace('../mailat/logo.webp',b('logo.webp','image/webp')).replace('../mailat/ikoni.png',b('ikoni.png','image/png')));process.exit()}
 kirjoita(u,u,s,true)}
// Malli, jota ei enää ole myynnissä: sivu jää, mutta vanhat hinnat poistuvat
let pois=0;for(const d of Object.values(LK))for(const f of fs.readdirSync('mailat/'+d)){const p=`mailat/${d}/${f}`;if(uudet.has(p))continue;pois++;const n=(lue(p).match(/aria-current="page">([^<]*)/)||[,'Tuote'])[1].replace(/&amp;/g,'&'),c=Object.keys(LK).find(k=>LK[k]==d);
 fs.writeFileSync(p,sivu({v:'../../',url:p,idx:false,title:n+' | Golftutka',desc:n+' ei ole nyt myynnissä seuratuissa kaupoissa.',h1:n,polku:[['Golftutka',''],[CT[c],`mailat/${d}/`],[n,null]],body:`<p>Tätä tuotetta ei ole nyt myynnissä seuratuissa kaupoissa.</p><p><a class="cta" href="./">Katso muut: ${CT[c].toLowerCase()}</a></p>`}))}
fs.writeFileSync('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+kartta.map(([u,d])=>`<url><loc>${u}</loc><lastmod>${d}</lastmod></url>`).join('\n')+'\n</urlset>\n');
fs.writeFileSync('robots.txt','User-agent: *\nAllow: /\n\nSitemap: '+OS+'sitemap.xml\n');
console.log(`Mallisivuja ${yht}, joista Googlelle ${ind}; poistuneita ${pois}; sivukartassa ${kartta.length}`);
