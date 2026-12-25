(()=>{'use strict';
  const frame=document.getElementById('gift-estimate-frame');
  if(frame){
    // Only frame dimensions are exchanged, never service, area, price, identity, or form data.
    window.addEventListener('message',event=>{
      if(event.source!==frame.contentWindow||event.origin!=='null')return;
      const m=event.data;
      if(!m||m.type!=='gift-estimate-height'||!Number.isSafeInteger(m.height)||m.height<200||m.height>10000)return;
      frame.style.height=m.height+'px';
    });
    return;
  }
  const content=document.getElementById('estimate-widget-content');
  if(!content||window.parent===window||!('ResizeObserver' in window))return;
  let last=0;
  const publish=()=>{const height=Math.ceil(content.getBoundingClientRect().height)+2;if(height!==last){last=height;window.parent.postMessage({type:'gift-estimate-height',height},'*')}};
  new ResizeObserver(publish).observe(content);
  window.addEventListener('load',publish);publish();
})();
