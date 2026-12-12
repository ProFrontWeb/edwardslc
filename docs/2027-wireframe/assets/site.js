// All preview interactions are local. No analytics, storage or form requests.
for (const group of document.querySelectorAll('.filters')) {
  group.hidden=false;
  group.addEventListener('click',e=>{
    const button=e.target.closest('[data-filter]');
    if(!button)return;
    for(const item of group.querySelectorAll('button'))item.setAttribute('aria-pressed',String(item===button));
    for(const card of group.parentElement.querySelectorAll('[data-topic]'))card.hidden=button.dataset.filter!=='All'&&card.dataset.topic!==button.dataset.filter;
  });
}
const menu=document.querySelector('.menu');
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&menu.open){menu.open=false;menu.querySelector('summary').focus();}});
document.addEventListener('click',e=>{if(menu.open&&(!menu.contains(e.target)||e.target.closest('a')))menu.open=false;});
const form=document.querySelector('#quote-form');
if(form){
  const btn=form.querySelector('#review'),status=form.querySelector('#status');
  btn.hidden=false;
  function check(input){
    const label=input.labels[0].textContent.replace(' *','');
    const invalid=!input.value.trim()||!input.validity.valid;
    input.setAttribute('aria-invalid',String(invalid));
    document.getElementById(input.id+'-error').textContent=invalid?(input.validity.typeMismatch?'Enter a valid email address.':'Complete this field: '+label+'.'):'';
    return !invalid;
  }
  function review(){
    const errors=Array.from(form.querySelectorAll('[required]')).filter(x=>!check(x));
    status.textContent=errors.length?'Please review '+errors.length+' highlighted field'+(errors.length===1?'':'s')+'.':'All required fields are complete. This is a wireframe; no request was sent.';
    if(errors.length)errors[0].focus();
  }
  btn.addEventListener('click',review);
  form.addEventListener('submit',e=>{e.preventDefault();review()});
  form.addEventListener('input',e=>{status.textContent='';if(e.target.getAttribute('aria-invalid')==='true')check(e.target)});
}
