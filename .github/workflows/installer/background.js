browser.runtime.onMessage.addListener(async msg => {
  if (msg.type !== 'JB_DOWNLOAD') return;
  try {
    const r = await fetch('http://127.0.0.1:8765/download', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url:msg.url,quality:msg.quality||'1080p',kind:msg.kind||'video'})});
    return await r.json();
  } catch(e) { return {ok:false,error:'Open JB Download Manager first.'}; }
});
browser.browserAction.onClicked.addListener(async tab => { if(tab.id) await browser.tabs.sendMessage(tab.id,{type:'JB_SHOW_MENU'}); });
