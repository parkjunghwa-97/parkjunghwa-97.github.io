(()=>{
'use strict';
const origin='https://xn--vk1by2k4ygtjy88bcjm.kr';
const path=document.querySelector('link[rel="canonical"]')?.href;
if(!path || location.origin!==origin || location.origin+location.pathname!==path || window.top!==window || location.pathname!=='/' && document.querySelector('form,input,textarea,[contenteditable]') || navigator.globalPrivacyControl || navigator.doNotTrack==='1')return;
const existingExternal=['https://blog.naver.com/','https://m.blog.naver.com/','https://giftclean.blogspot.com/','https://www.blogger.com/','https://www.naver.com/','https://m.naver.com/','https://www.google.co.kr/','https://www.google.com/','https://search.naver.com/','https://m.search.naver.com/','https://www.bing.com/','https://chatgpt.com/','https://www.chatgpt.com/','https://chat.openai.com/','https://gemini.google.com/','https://perplexity.ai/','https://www.perplexity.ai/','https://copilot.microsoft.com/','https://claude.ai/','https://www.claude.ai/'];
const reviewedInternal=[origin+"/","https://xn--vk1by2k4ygtjy88bcjm.kr/cases/", "https://xn--vk1by2k4ygtjy88bcjm.kr/cases/bucheon-estate/", "https://xn--vk1by2k4ygtjy88bcjm.kr/cases/bupyeong-duplex/", "https://xn--vk1by2k4ygtjy88bcjm.kr/cases/namdong-restaurant/", "https://xn--vk1by2k4ygtjy88bcjm.kr/cases/new-apartment-checklist.html", "https://xn--vk1by2k4ygtjy88bcjm.kr/guide/", "https://xn--vk1by2k4ygtjy88bcjm.kr/incheon-trash-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/regions/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/commercial/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/commercial/building-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/commercial/clinic-academy-retail-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/commercial/office-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/commercial/post-construction-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/commercial/post-renovation-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/commercial/restaurant-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/commercial/store-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/professional/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/professional/air-conditioner-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/professional/facade-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/professional/hood-duct-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/professional/mold-removal/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/professional/painting/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/professional/pigeon-control/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/professional/waterproofing/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/professional/window-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/residential/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/residential/move-in-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/residential/move-out-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/residential/moving-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/residential/partial-home-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/residential/residential-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/restoration/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/restoration/contamination-cleanup/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/restoration/deodorizing-and-drying/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/restoration/fire-restoration/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/restoration/flood-restoration/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/restoration/leak-cleanup/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/special/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/special/estate-clearing/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/special/odor-removal/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/special/trash-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/special/vacant-property-clearing/", "https://xn--vk1by2k4ygtjy88bcjm.kr/services/special/waste-removal/", "https://xn--vk1by2k4ygtjy88bcjm.kr/terms/", "https://xn--vk1by2k4ygtjy88bcjm.kr/cases/wonmi-trash-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/cases/parking-garage-soot/", "https://xn--vk1by2k4ygtjy88bcjm.kr/areas/bupyeong/trash-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/areas/bupyeong/lonely-death-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/areas/incheon/fire-restoration/", "https://xn--vk1by2k4ygtjy88bcjm.kr/areas/bupyeong/estate-clearing/", "https://xn--vk1by2k4ygtjy88bcjm.kr/areas/bupyeong/post-construction/", "https://xn--vk1by2k4ygtjy88bcjm.kr/cases/busan-seogu-officetel-trash-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/guide/inheritance-estate-clearing/", "https://xn--vk1by2k4ygtjy88bcjm.kr/guide/fire-insurance-cleanup/", "https://xn--vk1by2k4ygtjy88bcjm.kr/guide/bupyeong-bulky-waste/", "https://xn--vk1by2k4ygtjy88bcjm.kr/cases/bupyeong-restaurant-hood-duct-cleaning/", "https://xn--vk1by2k4ygtjy88bcjm.kr/guide/winter-leak-drying/", "https://xn--vk1by2k4ygtjy88bcjm.kr/guide/bupyeong-moveout-checklist/"];
const profileOrigins={
 naverplace:['profile','https://place.naver.com/','https://m.place.naver.com/','https://pcmap.place.naver.com/','https://map.naver.com/','https://m.map.naver.com/'],
 kakao:['profile','https://pf.kakao.com/','https://talk.kakao.com/','https://kakao.com/','https://www.kakao.com/','https://www.kakaotalk.com/'],
 tiktok:['bio','https://www.tiktok.com/','https://m.tiktok.com/','https://tiktok.com/'],
 instagram:['bio','https://www.instagram.com/','https://l.instagram.com/','https://instagram.com/'],
 youtube:['bio','https://www.youtube.com/','https://m.youtube.com/','https://youtube.com/','https://youtu.be/'],
 threads:['bio','https://www.threads.com/','https://threads.com/','https://www.threads.net/','https://threads.net/']
};
function approvedPair(search){
 const p=new URLSearchParams(search);
 if([...p].length!==2||p.getAll('utm_source').length!==1||p.getAll('utm_medium').length!==1)return '';
 const source=p.get('utm_source');
 if(!Object.prototype.hasOwnProperty.call(profileOrigins,source)||p.get('utm_medium')!==profileOrigins[source][0])return '';
 return source;
}
function allowedReferrer(raw){
 if(!raw||existingExternal.includes(raw)||reviewedInternal.includes(raw))return true;
 try{
  const ref=new URL(raw);
  if(ref.origin===origin&&!ref.username&&!ref.password&&!ref.hash&&reviewedInternal.includes(ref.origin+ref.pathname)&&approvedPair(ref.search))return true;
  const source=approvedPair(location.search);
  return Boolean(source&&profileOrigins[source].slice(1).includes(raw));
 }catch{return false;}
}
if(!allowedReferrer(document.referrer))return;
const s=document.createElement('script');
s.type='module';
s.crossOrigin='anonymous';
s.integrity='sha384-DSBfgE0somecFTMgit0M4sNXN8O0JQ/LGM3DGGPVvgXIPZvW+H1zSYjc6O83LLBv';
s.referrerPolicy='no-referrer';
s.dataset.cfBeacon=JSON.stringify({token:'98999bd20ce9498e8c43d197c2a8ed0f',spa:false});
s.src='https://static.cloudflareinsights.com/beacon.min.js';
document.head.append(s);
})();
