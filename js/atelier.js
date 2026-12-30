(()=>{
 const mast=document.querySelector('.mast'),button=mast.querySelector('button'),menu=mast.querySelector('nav');
 const quick=document.querySelector('.reach');
 const anchor=document.createComment('상담 메뉴');
 if(quick)quick.before(anchor);
 const mobile=matchMedia('(max-width:800px)');
 mobile.addEventListener('change',()=>expand(false));
 function expand(on){
   if(quick && on)menu.append(quick);
   else if(quick && quick.parentNode===menu)anchor.after(quick);
   menu.classList.toggle('open',on);
   button.setAttribute('aria-expanded',String(on));
   button.setAttribute("aria-label",on?"메뉴 닫기":"메뉴 열기");
   if(on)menu.querySelector('a').focus();
 }
 button.onclick=()=>expand(!menu.classList.contains('open'));
 menu.onclick=()=>expand(false);
 button.addEventListener('keydown',e=>{if(e.key==='Tab'&&menu.classList.contains('open')){e.preventDefault();(e.shiftKey?(quick?.lastElementChild||menu.lastElementChild):menu.firstElementChild).focus()}});
 menu.addEventListener('keydown',e=>{
   if(e.key==='Tab'&&((e.shiftKey&&e.target===menu.firstElementChild)||(!e.shiftKey&&e.target===(quick?.lastElementChild||menu.lastElementChild)))){e.preventDefault();button.focus()}
 });
 mast.addEventListener('focusout',e=>{if(e.relatedTarget&&!mast.contains(e.relatedTarget))expand(false)});
 document.addEventListener('pointerdown',e=>{if(!mast.contains(e.target))expand(false)});
 const screen=document.querySelector('#opening');
 function dismiss(){if(screen)screen.hidden=true}
 document.addEventListener('keydown',e=>{
   if(screen&&!screen.hidden&&e.key==='Tab'){e.preventDefault();screen.querySelector('button').focus();return}
   if(e.key==='Escape'&&menu.classList.contains('open')){expand(false);button.focus()}
 });
 if(!screen)return;
 let legacy,legacyCss,legacyJs;
 const PANEL_LOAD_TIMEOUT_MS=10000;
 let pendingPanelFiles=0,routeTicket=0,panelTimedOut=false;
 function loadPanelFile(el,insert){
   return new Promise((ok,fail)=>{
     let settled=false;
     pendingPanelFiles++;
     const finish=(success,error)=>{
       if(settled)return;
       settled=true;
       pendingPanelFiles--;
       el.onload=null;
       el.onerror=null;
       if(success){ok();return;}
       el.remove();
       fail(error||new Error('online panel resource unavailable'));
     };
     el.onload=()=>finish(true);
     el.onerror=()=>finish(false);
     try{insert(el)}catch(error){finish(false,error)}
   });
 }
 function waitForPanels(promise){
   let timer;
   const deadline=new Promise((_,reject)=>{
     timer=setTimeout(()=>{
       const error=new Error('online panel resource timeout');
       error.code='PANEL_LOAD_TIMEOUT';
       reject(error);
     },PANEL_LOAD_TIMEOUT_MS);
   });
   // The route may stop waiting, but the original resource is not loaded twice.
   return Promise.race([promise,deadline]).finally(()=>clearTimeout(timer));
 }
 function loadPanels(){
   if(legacy)return legacy;
   if(!legacyCss){
     const css=document.createElement('link');
     css.rel='stylesheet';css.href='/css/style.css';
     legacyCss=loadPanelFile(css,el=>document.getElementById('brand-layout').before(el)).catch(error=>{legacyCss=undefined;throw error});
   }
   if(!legacyJs){
     const js=document.createElement('script');js.src='/js/script.js?v=contact-spam-01';
     legacyJs=loadPanelFile(js,el=>document.body.append(el)).catch(error=>{legacyJs=undefined;throw error});
   }
   legacy=Promise.all([legacyCss,legacyJs]).catch(error=>{legacy=undefined;throw error});
   return legacy;
 }
 async function route(){
   const ticket=++routeTicket;
   dismiss();
   const name=location.hash.slice(1)||'home';
   if(!document.getElementById(name)?.classList.contains('page'))return;
   if(name==='home'&&!legacy)return;
   try{
     await waitForPanels(loadPanels());
     if(ticket!==routeTicket)return;
     if(typeof window.showPage!=='function'||typeof window.handleContactSubmit!=='function')throw new Error('online panels unavailable');
     panelTimedOut=false;
     if((location.hash.slice(1)||'home')===name)window.showPage(name,true);
     document.documentElement.classList.add('gift-panels-ready');
     document.getElementById('panel-retry')?.remove();
     const send=document.querySelector('.contact-form .submit-btn');
     if(send&&!document.querySelector('.contact-form')?.matches('[aria-busy="true"]')&&send.textContent.trim()==='견적 문의 남기기')send.disabled=false;
   }catch(error){
     if(ticket!==routeTicket)return;
     panelTimedOut=error?.code==='PANEL_LOAD_TIMEOUT';
     document.documentElement.classList.remove('gift-panels-ready');
     if(!document.getElementById('panel-retry')){
       const retry=document.createElement('p');
       retry.id='panel-retry';retry.setAttribute('role','alert');
       retry.textContent='온라인 화면을 불러오지 못했습니다. 아래 전화 또는 카카오톡으로 직접 문의하실 수 있습니다.';
       const again=document.createElement('button');
       again.type='button';again.textContent='다시 불러오기';
       again.addEventListener('click',async()=>{
         again.disabled=true;
         try{
           // A resource still pending after the deadline could execute late.
           // Reload the same document instead of inserting a second script.
           if(panelTimedOut&&pendingPanelFiles>0){++routeTicket;location.reload();return;}
           await route();
         }finally{again.disabled=false}
       });
       retry.append(' ',again);
       mast.after(retry);
     }
   }
 }
 window.addEventListener('hashchange',route);
 document.addEventListener('click',e=>{
   if(!document.getElementById('panel-retry'))return;
   const link=e.target.closest?.('a[href]');
   if(link&&link.origin===location.origin&&link.pathname===location.pathname&&link.search===location.search&&link.hash===location.hash)route();
 });
 if(location.hash)route();
 document.querySelector('.contact-form')?.addEventListener('submit',e=>{
   if(typeof window.handleContactSubmit!=='function'){e.preventDefault();e.stopImmediatePropagation()}
 },true);
 document.addEventListener('focusin',e=>{if(e.target.matches('a[href*="#contact"]'))loadPanels().catch(()=>{})});
 const raw=new URLSearchParams(location.search).get('service'); const item=new Map([['쓰레기집 청소','쓰레기집청소'],['고독사 특수청소','고독사청소'],['폐기물 처리','폐기물처리']]).get(raw)||raw;
 const field=document.querySelector('.contact-form select[name=service]');
 if(item&&field&&[...field.options].some(o=>o.value===item))field.value=item;
 try{
   if(!location.hash&&!matchMedia('(prefers-reduced-motion:reduce)').matches&&!sessionStorage.getItem('giftOpening')){
     sessionStorage.setItem('giftOpening','once');
     screen.hidden=false;
     screen.querySelector('button').onclick=dismiss;
     screen.addEventListener('wheel',e=>e.preventDefault(),{passive:false});
     setTimeout(dismiss,3000);
   }
 }catch{}
 const photos=document.querySelectorAll('[data-field-src]');
 const loadPhoto=img=>{img.src=img.dataset.fieldSrc;img.removeAttribute('data-field-src')};
 if('IntersectionObserver' in window){
   const warmer=new IntersectionObserver(entries=>{
     for(const {target,isIntersecting} of entries)if(isIntersecting){loadPhoto(target);warmer.unobserve(target)}
   },{rootMargin:'100px'});
   photos.forEach(img=>warmer.observe(img));
   const observer=new IntersectionObserver(entries=>entries.forEach(e=>{
     if(e.isIntersecting){e.target.classList.add('in');observer.unobserve(e.target)}
   }));
   document.querySelectorAll('.departments,.records').forEach(e=>observer.observe(e));
 }else photos.forEach(loadPhoto);
})();
