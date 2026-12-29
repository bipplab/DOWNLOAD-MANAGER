(() => {
  if (window.__jbDmInstalled) return; window.__jbDmInstalled = true;
  const style = document.createElement('style');
  style.textContent = '#jb-dm-float{position:fixed;z-index:2147483647;right:18px;top:18px;background:#0879d1;color:#fff;border:0;border-radius:8px;padding:11px 16px;font:600 13px Arial;box-shadow:0 3px 16px #0006;cursor:pointer}#jb-dm-float:hover{background:#075fa5}';
  document.documentElement.appendChild(style);
  function addButton(){
    if(document.getElementById('jb-dm-float')) return;
    const video=document.querySelector('video'); if(!video) return;
    const b=document.createElement('button'); b.id='jb-dm-float'; b.textContent='⬇ Download';
    b.title='Send this page to JB Download Manager';
    b.addEventListener('click',()=>{
      const quality=prompt('Choose quality: 360p, 480p, 720p, 1080p, Best Available','1080p')||'1080p';
      chrome.runtime.sendMessage({type:'JB_DOWNLOAD',url:location.href,quality,kind:'video'},r=>alert(r&&r.ok?'Added to JB Download Manager':(r&&r.error||'Could not connect. Open JB Download Manager first.')));
    });
    document.documentElement.appendChild(b);
  }
  const obs=new MutationObserver(addButton); obs.observe(document.documentElement,{childList:true,subtree:true}); addButton();
  chrome.runtime.onMessage.addListener(msg=>{if(msg.type==='JB_SHOW_MENU')addButton();});
})();
