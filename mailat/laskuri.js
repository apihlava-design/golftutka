// Golftutkan kävijälaskuri: vain yhteismäärät omalle palvelimelle, ei evästeitä eikä tunnisteita
(()=>{if(!/^(www\.)?golftutka\.fi$/.test(location.hostname))return;
const u=new URL('laskuri.php',document.currentScript?.src||location.origin+'/mailat/'),l=(t,n,r)=>{const d=new URLSearchParams({t,n});if(r)d.set('r','1');navigator.sendBeacon?.(u,d)};
let ulkoa=true;try{ulkoa=!document.referrer||new URL(document.referrer).hostname!=location.hostname}catch{}
l('v',location.pathname.replace(/index\.html$/,''),ulkoa);
for(const e of['click','auxclick'])addEventListener(e,x=>{if(e=='auxclick'&&x.button!=1)return;const a=x.target.closest?.('a[href]');if(!a)return;if(a.dataset.mainos)l('m',a.dataset.mainos);else if(/^https?:$/.test(a.protocol)&&a.hostname!=location.hostname)l('k',a.hostname.replace(/^www\./,''))},true)})();
