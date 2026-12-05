const form = document.getElementById('quiz-form');
const timer = document.getElementById('timer');
const deadline = Date.now() + Number(timer.dataset.seconds)*1000;
const status = document.createElement('p'); form.append(status);
let queue = Promise.resolve();
form.addEventListener('change', e => {
 if (!e.target.matches('input[type=radio]')) return;
 const data = {question_id: Number(e.target.name.slice(2)), option_id: Number(e.target.value)};
 queue = queue.then(async () => {
  try { const r = await fetch(form.dataset.saveUrl,{method:'POST',headers:{'Content-Type':'application/json','X-CSRF-Token':form.elements.csrf_token.value},body:JSON.stringify(data)}); if(!r.ok) throw Error(); status.textContent='Answer saved'; }
  catch { status.textContent='Save failed; submit before the deadline or select again.'; }
 });
});
function tick(){const s=Math.max(0,Math.ceil((deadline-Date.now())/1000)); timer.textContent=`${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`; if(!s){clearInterval(interval); form.submit();}}
const interval=setInterval(tick,250); tick();
