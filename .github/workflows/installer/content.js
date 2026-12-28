(() => {
  if (window.__jbDmInstalled) return; window.__jbDmInstalled = true;
  function addButton(){
    if(document.getElementById('jb-dm-float') || !document.querySelector('video')) return;
    const b=document.createElement('button'); b.id='jb-dm-float'; b.textContent='⬇ Download';
    Object.assign(b.style,{position:'fixed',zIndex:2147483647,right:'18px',top:'18px',background:'#0879d1',color:'#fff',border:'0',borderRadius:'8px',padding:'11px 16px',font:'600 13px Arial',boxShadow:'0 3px 16px #0006',cursor:'pointer'});
    b.onclick=()=>{const quality=prompt('Choose quality: 360p, 480p, 720p, 1080p, Best Available','1080p')||'1080p';browser.runtime.sendMessage({type:'JB_DOWNLOAD',url:location.href,quality,kind:'video'}).then(r=>alert(r&&r.ok?'Added to JB Download Manager':(r&&r.error||'Could not connect.')));};
    document.documentElement.appendChild(b);
  }
  new MutationObserver(addButton).observe(document.documentElement,{childList:true,subtree:true}); addButton();
  browser.runtime.onMessage.addListener(msg=>{if(msg.type==='JB_SHOW_MENU')addButton();});
})();
