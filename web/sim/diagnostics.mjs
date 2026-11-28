// Keep the original stack, including errors forwarded by the module worker.
const seen=new Set();
export function reportError(error){
  const detail=(error instanceof Error ? error : new Error(String(error))).stack;
  if(seen.has(detail))return;
  seen.add(detail);
  console.error(detail);
  const log=document.getElementById('visualErrors');
  log.append(document.createTextNode((log.textContent?'\n\n':'')+detail));
  log.parentElement.hidden=false;
  document.getElementById('visualNote').hidden=false;
}
