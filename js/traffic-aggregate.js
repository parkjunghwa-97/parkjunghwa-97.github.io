/* GiftClean aggregate source classification. No analytics SDK, identifiers, cookies or storage. */
(function(root){
'use strict';
const groups={
 '네이버':{tokens:['naver','naverblog','blognaver','nblog','nv'],domains:['naver.com','naver.me','naver.net']},
 '인스타그램':{tokens:['instagram','insta','ig','igram'],domains:['instagram.com','instagr.am']},
 '당근':{tokens:['daangn','karrot','karrotmarket','danggn'],domains:['daangn.com','karrotmarket.com','karrot.com']},
 '카카오':{tokens:['kakao','kakaotalk','kakaoch','kakaochan','pfkakao'],domains:['kakao.com','kakaocorp.com','kakaotalk.com']},
 '구글':{tokens:['google','googleads','googlesearch','adwords'],domains:['google.com','google.co.kr','googleadservices.com']},
 '유튜브':{tokens:['youtube','yt','youtu'],domains:['youtube.com','youtu.be']},
 '페이스북':{tokens:['facebook','fb','meta'],domains:['facebook.com','fb.com','fb.me']},
 '스레드':{tokens:['threads','threadsnet'],domains:['threads.net','threads.com']},
 '틱톡':{tokens:['tiktok','tt','tiktokads'],domains:['tiktok.com']}
};
const approvedProfilePairs={naverplace:['profile','네이버'],kakao:['profile','카카오'],tiktok:['bio','틱톡'],instagram:['bio','인스타그램'],youtube:['bio','유튜브'],threads:['bio','스레드']};
function detectProfile(search){
 try{const p=new URLSearchParams(search),s=p.getAll('utm_source'),m=p.getAll('utm_medium');
  if(s.length!==1||m.length!==1||!Object.prototype.hasOwnProperty.call(approvedProfilePairs,s[0])||m[0]!==approvedProfilePairs[s[0]][0])return '';
  return s[0];
 }catch{return '';}
}
function detect(search,referrer,origin){
 try {
   const params=new URLSearchParams(search);
   const sources=params.getAll('utm_source'),medium=params.getAll('utm_medium');
   if(sources.length>1||medium.length>1)return '';
   const raw=sources[0]||'';
   const pair=detectProfile(search);
   if(pair)return approvedProfilePairs[pair][1];
   const tokens=raw.length<=64?raw.toLowerCase().split(/[^a-z0-9]+/):[];
   const hits=Object.keys(groups).filter(k=>tokens.some(t=>groups[k].tokens.includes(t)));
   if(hits.length===1)return hits[0];
   if(hits.length>1)return '';
   const ref=new URL(referrer);
   if(ref.origin===origin||!['https:','http:'].includes(ref.protocol))return '';
   const h=ref.hostname.toLowerCase().replace(/\.$/,'');
   for(const k in groups)if(groups[k].domains.some(d=>h===d||h.endsWith('.'+d)))return k;
 }catch{}
 return '';
}
// Only known AI names and exact public provider hosts. No raw URL is transmitted.
const aiGroups={
 ChatGPT:['chatgpt','chatgpt.com','chat.openai.com'],
 Gemini:['gemini','gemini.google.com'],
 Perplexity:['perplexity','perplexity.ai','www.perplexity.ai'],
 Copilot:['copilot','copilot.microsoft.com'],
 Claude:['claude','claude.ai']
};
const aiHosts={
 ChatGPT:['chatgpt.com','www.chatgpt.com','chat.openai.com'],
 Gemini:['gemini.google.com'],
 Perplexity:['perplexity.ai','www.perplexity.ai'],
 Copilot:['copilot.microsoft.com'],
 Claude:['claude.ai','www.claude.ai']
};
function detectAI(search,referrer,origin){
 try{
  const params=new URLSearchParams(search);
  const vals=params.getAll('utm_source');
  if(vals.length>1)return '';
  let seen='';
  if(referrer){
   const ref=new URL(referrer);
   if(ref.origin===origin||ref.protocol!=='https:')return '';
   const host=ref.hostname.toLowerCase().replace(/\.$/,'');
   seen=Object.keys(aiHosts).find(k=>aiHosts[k].includes(host))||'';
  }
  if(vals.length){
   const token=vals[0].trim().toLowerCase();
   const explicit=Object.keys(aiGroups).find(k=>aiGroups[k].includes(token))||'';
   if(!explicit||seen&&seen!==explicit||referrer&&!seen&&detect('',referrer,origin))return '';
   return explicit;
  }
  return seen;
 }catch{return '';}
}
function clickKind(raw){
 try{const u=new URL(raw);if(u.protocol==='tel:'&&u.pathname.replace(/-/g,'')==='01041229207')return 'phone';
 if(u.protocol==='https:'&&u.hostname==='pf.kakao.com'&&u.pathname.replace(/\/$/,'')==='/_lxhwGX')return 'kakao';}catch{}
 return '';
}
function clickBody(raw){const e=clickKind(raw);return e?new URLSearchParams({event:e}):null;}
// A guide navigation click is not a page load or calculator/contract conversion.
function guideClickBody(raw,origin,path,profile){
 try{
  const u=new URL(raw);
  if(path==='/guide/'||u.origin!==origin||u.protocol!=='https:'||u.username||u.password||u.pathname!=='/guide/'||u.search||u.hash)return null;
  const source=Object.prototype.hasOwnProperty.call(approvedProfilePairs,profile)?profile:'unknown';
  return new URLSearchParams({event:'guide_click',profile:source});
 }catch{return null;}
}
const api={detect,detectAI,detectProfile,clickKind,clickBody,guideClickBody};
if(typeof module!=='undefined')module.exports=api;
else root.GiftTrafficAggregate=api;
})(typeof window==='undefined'?null:window);

/* GiftClean separate aggregate statistics. No customer identifiers. */
(function(){
'use strict';
const endpoint='https://script.google.com/macros/s/AKfycbxZ44SKxYPgG_Tj5-OkaVZdkal8jehTdDGzPusYZRipjQfzo6K7hRTsAFEMpl7fvw7jlQ/exec';
const origin='https://xn--vk1by2k4ygtjy88bcjm.kr';
const path=document.querySelector('link[rel="canonical"]')?.href;
if(!path||location.origin!==origin||location.origin+location.pathname!==path||window.top!==window||location.pathname!=='/'&&document.querySelector('form,input,textarea,[contenteditable]')||navigator.globalPrivacyControl||navigator.doNotTrack==='1')return;
const api=window.GiftTrafficAggregate;
if(!api)return;
const send=body=>{
 try{fetch(endpoint,{method:'POST',body,mode:'no-cors',credentials:'omit',referrerPolicy:'no-referrer',keepalive:true}).catch(()=>{});}catch{}
};
const ai=api.detectAI(location.search,document.referrer,location.origin);
const profile=(()=>{
 const source=api.detectProfile(location.search);
 if(!source)return '';
 try{if(document.referrer){const ref=new URL(document.referrer);if(ref.origin===location.origin||!['https:','http:'].includes(ref.protocol))return '';}}catch{return '';}
 return source;
})();
if(profile){
 let counted=false;
 const countProfile=()=>{
  if(!counted&&document.visibilityState==='visible'){
   counted=true;
   send(new URLSearchParams({event:'profile_entry',profile}));
   document.removeEventListener('visibilitychange',countProfile);
  }
 };
 document.addEventListener('visibilitychange',countProfile);
 countProfile();
}
if(ai){
 let counted=false;
 const countEntry=()=>{
  if(!counted&&document.visibilityState==='visible'){
   counted=true;
   send(new URLSearchParams({event:'ai_entry',ai}));
   document.removeEventListener('visibilitychange',countEntry);
  }
 };
 document.addEventListener('visibilitychange',countEntry);
 countEntry();
}
// Form diagnostics: once per page load, no persistent identifiers or field values.
if(location.pathname==='/'){
 const form=document.querySelector('form.contact-form');
 const anchor=form?.querySelector('#request-service');
 if(form&&anchor){
  let opened=false,started=false,visible=false,timer=null;
  const clear=()=>{if(timer!==null){clearTimeout(timer);timer=null;}};
  const open=()=>{if(!opened){opened=true;send(new URLSearchParams({event:'form_open'}));}};
  const start=e=>{
   if(!e.isTrusted||!e.target?.matches?.('select:not([disabled]),input:not([type="hidden"]):not([disabled]),textarea:not([disabled])')||!form.contains(e.target))return;
   if(!started){clear();open();started=true;send(new URLSearchParams({event:'form_start'}));}
  };
  form.addEventListener('input',start,true);
  form.addEventListener('change',start,true);
  const update=()=>{
   clear();
   if(!opened&&visible&&document.visibilityState==='visible'){
    timer=setTimeout(()=>{timer=null;if(visible&&document.visibilityState==='visible')open();},1000);
   }
  };
  if(typeof IntersectionObserver==='function'){
   const observer=new IntersectionObserver(entries=>{
    for(const e of entries)if(e.target===anchor){visible=e.isIntersecting&&e.intersectionRatio>=0.5;update();}
   },{threshold:[0,0.5]});
   observer.observe(anchor);
   document.addEventListener('visibilitychange',update);
  }
 }
}
let lastKind='',lastAt=0;
document.addEventListener('click',e=>{
 if(!e.isTrusted||e.defaultPrevented)return;
 const a=e.target?.closest?.('a[href]');if(!a)return;
 const body=api.clickBody(a.href);if(!body)return;
 const kind=body.get('event'),now=performance.now();if(lastKind===kind&&now-lastAt<650)return;
 lastKind=kind;lastAt=now;send(body);
},true);
// Separate from phone/kakao deduplication. Only trusted, uncancelled guide link activations.
// The already-approved same-page profile classification is reused; no cross-page tracking.
let lastGuideAt=-Infinity;
window.addEventListener('click',e=>{
 const blocked=v=>v===true||v===1||v==='1'||v==='yes';
 if(navigator.globalPrivacyControl||blocked(navigator.doNotTrack)||blocked(window.doNotTrack)||blocked(navigator.msDoNotTrack))return;
 if(!e.isTrusted||e.defaultPrevented||document.visibilityState!=='visible')return;
 const a=e.target?.closest?.('a[href]');if(!a)return;
 const body=api.guideClickBody(a.href,location.origin,location.pathname,profile);if(!body)return;
 const now=performance.now();if(now-lastGuideAt<650)return;
 lastGuideAt=now;send(body);
});
// Invoke once only on confirmed, nonduplicate (duplicate===false) successful quote.
// The caller passes a boolean, not contact response, reception ID, input values, exact time or URL.
window.GiftAggregateInquiry=function(freshSuccess){
 if(freshSuccess!==true)return;
 const channel=ai?'미확인':api.detect(location.search,document.referrer,location.origin)||'미확인';
 const payload=new URLSearchParams({event:'inquiry',channel});
 if(ai)payload.set('ai',ai);
 send(payload);
};
})();

