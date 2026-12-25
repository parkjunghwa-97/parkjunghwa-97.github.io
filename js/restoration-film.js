(()=>{
'use strict';
const video=document.getElementById('restorationFilm');
const toggle=document.getElementById('restorationFilmToggle');
if(!video||!toggle)return;
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
const saveData=Boolean(navigator.connection?.saveData);
let manual=false,userPaused=false,visible=false,loaded=false;
video.muted=true;video.defaultMuted=true;video.playsInline=true;
const show=()=>{
 const playing=!video.paused&&!video.ended;
 toggle.dataset.playing=String(playing);
 const label=playing?'브랜드 영상 정지':'브랜드 영상 재생';
 toggle.setAttribute('aria-label',label);
 toggle.title=label;
};
const play=()=>{
 if(!loaded||video.error){video.src=video.dataset.src;loaded=true;video.load();}
 video.play().then(show).catch(show);
};
const update=()=>{
 if(!visible||document.hidden||userPaused||(!manual&&(reduced.matches||saveData))){video.pause();show();return;}
 play();
};
toggle.hidden=false;
toggle.addEventListener('click',()=>{manual=true;if(video.paused){userPaused=false;play();}else{userPaused=true;video.pause();}show();});
for(const event of ['play','playing','pause','ended','error'])video.addEventListener(event,show);
if('IntersectionObserver' in window){new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;update();},{threshold:0.15}).observe(video);}else{visible=true;update();}
document.addEventListener('visibilitychange',update);
reduced.addEventListener?.('change',update);
show();
})();
