/* GiftClean GA4 review-only event adapter. No network, cookies, storage, SDK or GA ID.
   This module is deliberately not wired into production. */
(function(root){
'use strict';
const HOSTS={
 'chatgpt.com':'chatgpt','chat.openai.com':'chatgpt',
 'gemini.google.com':'gemini','perplexity.ai':'perplexity',
 'claude.ai':'claude','copilot.microsoft.com':'copilot','poe.com':'poe','grok.com':'grok',
 'naver.com':'naver','instagram.com':'instagram','daangn.com':'daangn',
 'karrot.com':'daangn','kakao.com':'kakao','google.com':'google','google.co.kr':'google',
 'youtube.com':'youtube','youtu.be':'youtube','facebook.com':'facebook',
 'threads.com':'threads','threads.net':'threads','tiktok.com':'tiktok'
};
const ALLOWED_TOKENS=new Set(Object.values(HOSTS));
const AI=new Set(['chatgpt','gemini','perplexity','claude','copilot','poe','grok']);
const EVENTS=new Set(['page_view','contact_phone_click','contact_kakao_click','quote_success']);
const SAFE_PATHS=new Set(['/','/guide/','/services/','/services/residential/','/services/residential/move-in-cleaning/','/services/residential/moving-cleaning/','/services/commercial/','/services/commercial/post-construction-cleaning/','/services/commercial/office-cleaning/','/services/professional/','/services/professional/window-cleaning/','/services/professional/air-conditioner-cleaning/','/terms/','/regions/']);
function source(raw){
 try{const u=new URL(raw);if(u.protocol!=='https:')return 'unknown';let h=u.hostname.toLowerCase().replace(/^www\./,'');return HOSTS[h]||Object.entries(HOSTS).sort((a,b)=>b[0].length-a[0].length).find(([d])=>h.endsWith('.'+d))?.[1]||'unknown';}catch{return 'unknown'}
}
function channel(s){return AI.has(s)?'AI Assistants':s==='unknown'?'Unknown':'Other'}
function clickKind(raw){
 try{const u=new URL(raw);if(u.protocol==='tel:'&&u.pathname.replace(/-/g,'')==='01041229207')return 'contact_phone_click';if(u.protocol==='https:'&&u.hostname==='pf.kakao.com'&&u.pathname.replace(/\/$/,'')==='/_lxhwGX'&&!u.username&&!u.password)return 'contact_kakao_click'}catch{}return null;
}
function event(name,ctx={}){
 if(!EVENTS.has(name)||ctx.consent!==true||ctx.gpc===true||ctx.dnt===true||ctx.frame===true)return null;
 if(!SAFE_PATHS.has(ctx.path))return null;
 if(name==='quote_success'&&(ctx.confirmed!==true||ctx.duplicate!==false))return null;
 if(name==='page_view'&&ctx.hasFields===true)return null;
 if(name==='contact_phone_click'||name==='contact_kakao_click'){if(ctx.trusted!==true||clickKind(ctx.href)!==name)return null}
 const src=source(ctx.referrer);
 return Object.freeze({event:name,source:ALLOWED_TOKENS.has(src)?src:'unknown',source_group:channel(src),page_group:ctx.path==='/'?'home':ctx.path==='/guide/'?'guide':'public_service'});
}
const api=Object.freeze({source,channel,clickKind,event});
if(typeof module!=='undefined')module.exports=api;else root.GiftGA4Review=api;
})(typeof window==='undefined'?null:window);
