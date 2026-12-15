  $("#segTarget").onclick=e=>{const b=e.target.closest("button");if(!b)return;UI.portalTarget=b.dataset.v;renderExport(c)};
  if($("#segKind"))$("#segKind").onclick=e=>{const b=e.target.closest("button");if(!b)return;UI.smsKind=b.dataset.v;renderExport(c)};
  if($("#segPreset"))$("#segPreset").onclick=e=>{const b=e.target.closest("button");if(!b)return;UI.portalPreset=b.dataset.v;setPreset(c,b.dataset.v);renderExport(c)};
  if($("#colPick"))$("#colPick").onchange=()=>{UI.portalCols.keys=[...document.querySelectorAll("#colPick input:checked")].map(i=>i.value);$("#payloadPre").textContent=JSON.stringify(payload(c))};
