/* Reel-motor. seek(t) ritar exakt tidpunkten t, så filmen kan renderas bildruta för bildruta.
   <section class="sc" data-s="0" data-e="3">      scen som syns mellan s och e sekunder
   data-a="1.2" data-fx="pop|up|slam|left|show"    element som kommer in vid 1.2 s   data-o="4" går ut
   data-type="0.5,14"                              skrivs fram från 0.5 s med 14 tecken/s
   data-bar="2,7"                                  krymper från full till noll (nedräkning)
   data-count="2,7"                                visar sekunder kvar                                  */
const $=q=>[...document.querySelectorAll(q)],cl=x=>Math.max(0,Math.min(1,x));
const back=x=>{x=cl(x);const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)},out=x=>1-Math.pow(1-cl(x),3);
$('[data-type]').forEach(e=>e._t=e.textContent);
window.seek=t=>{
  $('.sc').forEach(e=>{const s=+e.dataset.s,on=t>=s-1e-6&&t<+e.dataset.e;e.style.visibility=on?'visible':'hidden';
    // liten punch vid varje klipp, utom i första rutan
    if(on)e.style.transform=s?`scale(${1.06-.06*out((t-s)/.25)})`:'none'});
  $('[data-a]').forEach(e=>{const a=+e.dataset.a,p=(t-a)/.32,fx=e.dataset.fx||'pop',r=e.dataset.r||0;let o=p<0?0:1,tr='';
    if(e.dataset.o&&t>=+e.dataset.o)o=0;
    if(fx=='pop')tr=`scale(${Math.max(0,back(p))})`;
    if(fx=='up'){tr=`translateY(${(1-out(p))*90}px)`;o*=cl(p*3)}
    if(fx=='slam'){tr=`scale(${1+(1-out(p*1.3))*1.2})`;o*=cl(p*5)}
    if(fx=='left')tr=`translateX(${(1-back(p))*-1100}px)`;
    e.style.opacity=o;e.style.transform=tr+` rotate(${r}deg)`});
  $('[data-type]').forEach(e=>{const[a,c]=e.dataset.type.split(',').map(Number);const n=Math.max(0,Math.floor((t-a)*c));e.textContent=e._t.slice(0,n)+(n<e._t.length&&Math.floor(t*3)%2==0?'|':'')});
  $('[data-bar]').forEach(e=>{const[a,b]=e.dataset.bar.split(',').map(Number);e.style.transform=`scaleX(${1-cl((t-a)/(b-a))})`});
  $('[data-count]').forEach(e=>{const[a,b]=e.dataset.count.split(',').map(Number);e.textContent=Math.max(1,Math.ceil(b-Math.max(a,t)))});
  if(window.onSeek)window.onSeek(t)};
