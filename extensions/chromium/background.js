chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg.type !== 'JB_DOWNLOAD') return;
  fetch('http://127.0.0.1:8765/download', {
    method: 'POST', headers: {'Content-Type':'application/json'},
    body: JSON.stringify({url: msg.url, quality: msg.quality || '1080p', kind: msg.kind || 'video'})
  }).then(r => r.json()).then(data => sendResponse(data)).catch(e => sendResponse({ok:false,error:'Open JB Download Manager first.'}));
  return true;
});
chrome.action.onClicked.addListener(tab => {
  if (tab && tab.id) chrome.tabs.sendMessage(tab.id, {type:'JB_SHOW_MENU'});
});
