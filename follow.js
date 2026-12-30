/* Opens the skill named in the address, and asks new visitors to follow. */
{const o=()=>{const t=location.hash&&document.getElementById(location.hash.slice(1)),d=t&&t.querySelector('details');if(d){d.open=true;t.scrollIntoView()}};o();addEventListener('hashchange',o)}
{const d=document.getElementById('fol'),k='lubo-x-follow';
const done=()=>{if(window.lx)return true;try{return localStorage.getItem(k)}catch(e){return false}};
const show=()=>{if(!done()&&!d.open)d.showModal()};
const save=()=>{window.lx=1;try{localStorage.setItem(k,'1')}catch(e){}if(d&&d.open)d.close()};
/* On a computer X opens in a small window, so this page stays where it is. */
document.querySelectorAll('a[href*="intent/follow"]').forEach(a=>a.addEventListener('click',e=>{
if(!matchMedia('(pointer:coarse)').matches){const w=window.open(a.href,'followlubo','popup,width=600,height=720,left='+Math.max(0,(screen.availWidth-600)/2)+',top='+Math.max(0,(screen.availHeight-720)/2));if(w){e.preventDefault();try{w.opener=null}catch(x){}w.focus()}}
save()}));
if(d&&d.showModal){show();addEventListener('pageshow',show);d.addEventListener('cancel',e=>e.preventDefault());d.addEventListener('close',show)}}
