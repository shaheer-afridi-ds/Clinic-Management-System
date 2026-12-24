'use strict';
(() => {
  const body=document.body, $=(s,root=document)=>root.querySelector(s), $$=(s,root=document)=>[...root.querySelectorAll(s)];
  const preferences={get(k){try{return localStorage.getItem(k);}catch{return null;}},set(k,v){try{localStorage.setItem(k,v);}catch{}}};
  body.classList.toggle('light',preferences.get('aura-theme')==='light');
  body.classList.toggle('compact',preferences.get('aura-compact')==='1');
  body.classList.toggle('motion-reduced',preferences.get('aura-motion')==='reduced'||matchMedia('(prefers-reduced-motion: reduce)').matches);
  if(location.pathname.startsWith('/print/'))body.classList.add('is-print-page');
  let toastTimer;
  function toast(message){const el=$('#toast');el.textContent=message;el.classList.add('visible');clearTimeout(toastTimer);toastTimer=setTimeout(()=>el.classList.remove('visible'),4500);}
  function escape(value){return String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
  function csrf(){return $('meta[name=csrf-token]')?.content||'';}
  async function requestForm(url,values,expectedEntity){
    const data=values instanceof FormData?values:new URLSearchParams(Object.entries(values).filter(([,v])=>v!==null&&v!==undefined));
    if(!data.has('csrf_token'))data.set('csrf_token',csrf());
    let response;
    try{response=await fetch(url,{method:'POST',body:data,credentials:'same-origin',headers:{'Accept':'text/html'}});}catch{throw new Error('The server could not be reached. Your entries are still here. Reconnect and try again.');}
    const doc=new DOMParser().parseFromString(await response.text(),'text/html');
    if(new URL(response.url).pathname==='/login')throw new Error('Your session expired. Open the sign-in page in another tab, sign in, then retry.');
    const errors=$$('.notice.error,.field-error',doc).map(x=>x.textContent.trim()).filter(Boolean);
    const path=new URL(response.url).pathname;
    const match=path.match(/^\/records\/([a-z_]+)\/(\d+)$/);
    if(!response.ok||errors.length||!match||(expectedEntity&&match[1]!==expectedEntity))throw new Error(errors.join('\n')||(response.status===403?'Your staff role cannot perform this action.':'The server did not confirm this save. Check the record before retrying.'));
    return {id:Number(match[2]),doc,url:response.url};
  }
  window.Aura={toast,escape,csrf,requestForm,navigate:url=>location.assign(url)};
  $('#theme')?.addEventListener('click',()=>{body.classList.toggle('light');preferences.set('aura-theme',body.classList.contains('light')?'light':'dark');});
  const motion=$('#motion');
  function updateMotion(){motion?.setAttribute('aria-pressed',String(body.classList.contains('motion-reduced')));motion?.setAttribute('aria-label',body.classList.contains('motion-reduced')?'Enable animations':'Reduce animations');}
  updateMotion();motion?.addEventListener('click',()=>{body.classList.toggle('motion-reduced');preferences.set('aura-motion',body.classList.contains('motion-reduced')?'reduced':'full');updateMotion();});
  const pin=$('#pin');pin?.setAttribute('aria-pressed',String(!body.classList.contains('compact')));pin?.addEventListener('click',()=>{body.classList.toggle('compact');pin.setAttribute('aria-pressed',String(!body.classList.contains('compact')));preferences.set('aura-compact',body.classList.contains('compact')?'1':'0');});
  function closeNavigation(){$('.sidebar')?.classList.remove('mobile-open');$('#menu')?.setAttribute('aria-expanded','false');}
  $('#menu')?.addEventListener('click',e=>{const open=$('.sidebar').classList.toggle('mobile-open');e.currentTarget.setAttribute('aria-expanded',String(open));});
  $('.mobile-scrim')?.addEventListener('click',closeNavigation);
  $$('[data-dismiss]').forEach(b=>b.addEventListener('click',()=>b.closest('.notice').remove()));
  $$('[data-close-dialog]').forEach(b=>b.addEventListener('click',()=>b.closest('dialog').close()));
  $$('dialog').forEach(d=>d.addEventListener('click',e=>{if(e.target!==d||d.id==='result-studio')return;const r=d.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)d.close();}));
  $('#show-password')?.addEventListener('click',e=>{const input=$('[name=password]');input.type=input.type==='password'?'text':'password';e.currentTarget.textContent=input.type==='password'?'Show':'Hide';e.currentTarget.setAttribute('aria-label',input.type==='password'?'Show password':'Hide password');});
  document.addEventListener('submit',e=>{
    if(e.defaultPrevented||e.target.dataset.ajax!==undefined)return;
    const form=e.target;
    if(form.dataset.confirm&&!confirm(form.dataset.confirm)){e.preventDefault();return;}
    const b=e.submitter;if(b){b.dataset.original=b.innerHTML;setTimeout(()=>{b.disabled=true;b.textContent='Working…';},0);}
  });
  window.addEventListener('pageshow',()=>{body.classList.remove('is-navigating');$$('button[data-original]').forEach(b=>{b.disabled=false;b.innerHTML=b.dataset.original;});});
  document.addEventListener('click',e=>{const a=e.target.closest('a');if(!a||a.target==='_blank'||a.hasAttribute('download')||e.ctrlKey||e.metaKey||e.shiftKey||e.button!==0)return;const url=new URL(a.href,location.href);if(url.origin===location.origin&&!url.hash)body.classList.add('is-navigating');});
  $$('.reveal').forEach((e,i)=>e.style.setProperty('--delay',Math.min(i*45,260)+'ms'));
  if(!body.classList.contains('motion-reduced')){
    const observer=new IntersectionObserver(entries=>entries.forEach(({isIntersecting,target})=>{if(!isIntersecting)return;observer.unobserve(target);const total=Number(target.dataset.count);const start=performance.now();function tick(now){if(body.classList.contains('motion-reduced')){target.textContent=total;return;}const t=Math.min((now-start)/850,1);target.textContent=Math.round(total*(1-Math.pow(1-t,3)));if(t<1)requestAnimationFrame(tick);}requestAnimationFrame(tick);}),{threshold:.3});
    $$('[data-count]').forEach(el=>observer.observe(el));
    $$('.spotlight').forEach(el=>el.addEventListener('pointermove',e=>{if(body.classList.contains('motion-reduced')||e.pointerType==='touch')return;const r=el.getBoundingClientRect();el.style.setProperty('--mx',e.clientX-r.left+'px');el.style.setProperty('--my',e.clientY-r.top+'px');}));
  }
  $$('[data-normalize-number]').forEach(el=>{el.textContent=el.textContent.replace(/(\.\d*?[1-9])0+$|\.0+$/,'$1');});
  const command=$('#command-palette'),commandInput=$('#command-input');let selected=0;
  const commandLinks=()=>$$('.command-links a:not([hidden])');
  function selectCommand(index){const links=commandLinks();selected=Math.max(0,Math.min(index,links.length-1));links.forEach((a,i)=>a.classList.toggle('selected',i===selected));links[selected]?.scrollIntoView({block:'nearest'});}
  function openCommand(){if(!command)return;command.showModal();commandInput.value='';$$('.command-links a').forEach(a=>a.hidden=false);selectCommand(0);commandInput.focus();}
  $('#command-open')?.addEventListener('click',openCommand);
  commandInput?.addEventListener('input',()=>{$$('.command-links a').forEach(a=>a.hidden=!a.textContent.toLowerCase().includes(commandInput.value.toLowerCase()));selectCommand(0);});
  document.addEventListener('keydown',e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();if(command?.open)command.close();else openCommand();}if(e.key==='Escape')closeNavigation();if(command?.open&&['ArrowDown','ArrowUp','Enter'].includes(e.key)){e.preventDefault();if(e.key==='Enter')commandLinks()[selected]?.click();else selectCommand(selected+(e.key==='ArrowDown'?1:-1));}});
  const sale=$('#sale-lines');
  function totals(){let total=0;$$('tbody tr',sale).forEach(row=>{const price=Number($('select',row).selectedOptions[0]?.dataset.price||0),qty=Number($('[name=quantity]',row).value),discount=Number($('[name=discount]',row).value),tax=Number($('[name=tax]',row).value);const cents=Math.round(price*100)*qty-Math.round(discount*100)+Math.round(tax*100);$('.line-total',row).textContent=(cents/100).toFixed(2);total+=cents;});$('#sale-total').textContent=(total/100).toFixed(2);}
  if(sale){sale.addEventListener('input',totals);sale.addEventListener('click',e=>{if(e.target.closest('.remove-line')&&sale.tBodies[0].rows.length>1){e.target.closest('tr').remove();totals();}});$('#add-line').addEventListener('click',()=>{const row=sale.tBodies[0].rows[0].cloneNode(true);$('select',row).value='';$('[name=quantity]',row).value=1;$('[name=discount]',row).value=0;$('[name=tax]',row).value=0;sale.tBodies[0].append(row);totals();});totals();}
  const careData=$('#care-team-data');
  if(careData){
    const care=JSON.parse(careData.textContent),dialog=$('#care-team-dialog'),cards=$('#care-team-cards');
    const presets=[{name:'Dr Muhammad Masab',qualification:'MBBS',specialty:'General medicine'},{name:'Dr Sakib Afridi',qualification:'MBBS',specialty:'General medicine'},{name:'Dr Nazish',qualification:'',specialty:'Gynecologist + Ultrasound'}];
    const norm=s=>s.toLowerCase().replace(/[^a-z]/g,'');
    const existing=p=>care.doctors.find(d=>d.active&&norm(d.name)===norm(p.name));
    let wanted=null;
    function choose(d){const select=$('[name=doctor_id]')||$('#compose-doctor');if(select){if(![...select.options].some(o=>Number(o.value)===d.id))select.add(new Option(d.name+' · #'+d.id,d.id));select.value=d.id;select.dispatchEvent(new Event('change',{bubbles:true}));toast(d.name+' selected.');}}
    function renderCare(){cards.innerHTML=presets.map((p,i)=>{const d=existing(p);return `<div class="doctor-setup-card"><div><h3>${escape(p.name)}</h3><p>${escape([p.qualification,p.specialty].filter(Boolean).join(' · '))}</p></div>${d?`<span class="pill state-active">In your directory</span><button type="button" data-select-care="${i}">${($('[name=doctor_id]')||$('#compose-doctor'))?'Select doctor':'View doctor'}</button>`:care.write?`<label>Fee · PKR<input type="number" data-care-fee="${i}" min="0" step="0.01" placeholder="Enter fee" required></label><button type="button" class="primary" data-add-care="${i}">Add doctor</button>`:'<span class="pill">Ask an administrator to add</span>'}</div>`;}).join('');}
    function openCare(){renderCare();dialog.showModal();}
    $$('[data-care-team]').forEach(b=>b.addEventListener('click',openCare));
    $$('[data-doctor-preset]').forEach(b=>b.addEventListener('click',()=>{wanted=Number(b.dataset.doctorPreset);const d=existing(presets[wanted]);if(d)choose(d);else openCare();}));
    cards.addEventListener('click',async e=>{const select=e.target.closest('[data-select-care]');if(select){const d=existing(presets[Number(select.dataset.selectCare)]);if($('[name=doctor_id]')||$('#compose-doctor')){choose(d);dialog.close();}else location.href='/records/doctor/'+d.id;return;}
      const button=e.target.closest('[data-add-care]');if(!button)return;const index=Number(button.dataset.addCare),fee=$(`[data-care-fee="${index}"]`);if(!fee.reportValidity())return;
      button.disabled=true;button.textContent='Adding…';$('#care-team-feedback').textContent='';
      try{const p=presets[index],result=await requestForm('/records/doctor/new',{full_name:p.name,qualification:p.qualification,specialty:p.specialty,consultation_fee:fee.value,active:'1'},'doctor');const d={id:result.id,name:p.name,qualification:p.qualification,specialty:p.specialty,active:true};care.doctors.push(d);document.dispatchEvent(new CustomEvent('aura:doctor-added',{detail:d}));renderCare();$('#care-team-feedback').textContent=p.name+' saved to the doctor directory.';if(wanted===index){choose(d);dialog.close();}}
      catch(error){$('#care-team-feedback').textContent=error.message;button.disabled=false;button.textContent='Add doctor';}
    });
  }
})();
