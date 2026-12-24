'use strict';
(() => {
  const root=document.querySelector('#report-compose');
  if(!root)return;
  const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
  const A=window.Aura,E=A.escape;
  let data=JSON.parse($('#diagnostic-data').textContent);
  const lab=data.kind==='lab',orderEntity=lab?'lab_order':'ultrasound_order',reportEntity=lab?'lab_report':'ultrasound_report';
  const dialog=$('#compose-result-dialog'),resultForm=$('#compose-results-form');
  let patientMode=data.canRegister?'new':'existing',busy=false,context=null,currentProfile=null;
  const drafts=new Map();
  const presets={RBS:{code:'ARH-RBS',name:'Blood sugar (random)',specimen:'Blood',parameters:[{key:'rbs',name:'Blood glucose (random)',type:'numeric',unit:'mg/dL'}]},FBS:{code:'ARH-FBS',name:'Blood sugar (fasting)',specimen:'Blood',parameters:[{key:'fbs',name:'Blood glucose (fasting)',type:'numeric',unit:'mg/dL'}]},A1C:{code:'ARH-A1C',name:'HbA1c',specimen:'Blood',parameters:[{key:'a1c',name:'HbA1c',type:'numeric',unit:'%'}]}};
  const testSelect=$('#compose-test'),patientSelect=$('#compose-patient-id'),doctorSelect=$('#compose-doctor'),visitSelect=$('#compose-visit');
  const nowKarachi=()=>new Intl.DateTimeFormat('sv-SE',{timeZone:'Asia/Karachi',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hour12:false}).format(new Date()).replace(' ','T');
  const uid=()=>crypto.randomUUID?crypto.randomUUID().replaceAll('-','').slice(0,12).toUpperCase():Date.now().toString(36).toUpperCase()+Math.random().toString(36).slice(2,7).toUpperCase();
  function feedback(message,error=false){const target=dialog.open?$('#compose-save-feedback'):$('#compose-feedback');target.textContent=message;target.classList.toggle('error',error);}
  function option(value,text){return new Option(text,String(value));}
  function patient(){return data.patients.find(p=>p.id===Number(patientSelect.value));}
  function doctor(){return data.doctors.find(d=>d.id===Number(doctorSelect.value));}
  function normalizeUnit(test,p){if(p.unit&&!/demo|synthetic/i.test(p.unit))return p.unit;const name=(test.name+' '+p.name).toLowerCase();if(/hba1c|h[ae]emoglobin a1c/.test(name))return '%';if(/blood (glucose|sugar)|plasma glucose/.test(name))return 'mg/dL';return '';}
  function readProfile(){
    const value=testSelect.value;
    if(value.startsWith('test:')){
      const test=data.tests.find(t=>t.id===Number(value.slice(5)));if(!test)return null;
      const parameters=lab?test.parameters.filter(p=>p.active).map(p=>({...p,key:'p'+p.id,unit:normalizeUnit(test,p),type:p.type==='numeric'?'numeric':'text'})):[];
      if(lab&&!parameters.length)return {...test,kind:'existing-empty',parameters:readDefinitions()};
      return {...test,kind:'existing',parameters};
    }
    if(value.startsWith('preset:')){const p=presets[value.slice(7)];return {...p,kind:'preset',parameters:p.parameters.map(x=>({...x}))};}
    if(value==='custom')return {kind:'custom',name:$('#compose-custom-name').value.trim(),specimen:$('#compose-custom-specimen').value.trim(),parameters:lab?readDefinitions():[]};
    return null;
  }
  function readDefinitions(){return $$('.parameter-definition').map(row=>({key:row.dataset.key,name:$('[data-param-name]',row).value.trim(),type:$('[data-param-type]',row).value,unit:$('[data-param-unit]',row).value.trim()}));}
  function addDefinition(){const row=document.createElement('div');row.className='parameter-definition';row.dataset.key=uid();row.innerHTML='<label>Parameter name <span class="required">*</span><input data-param-name maxlength="255" placeholder="e.g. Result" required></label><label>Result type<select data-param-type><option value="numeric">Number</option><option value="text">Text</option></select></label><label>Unit <span class="required">*</span><input data-param-unit maxlength="255" placeholder="e.g. mg/dL" required></label><button type="button" data-remove-parameter aria-label="Remove result field">×</button>';$('#compose-parameter-definitions').append(row);}
  function updateDefinitions(){for(const row of $$('.parameter-definition')){const numeric=$('[data-param-type]',row).value==='numeric';$('[data-param-unit]',row).required=numeric;$('[data-param-unit]',row).placeholder=numeric?'Enter unit':'If applicable';}}
  function setPatientMode(mode){if(context)return;patientMode=mode;$('#compose-existing').hidden=mode!=='existing';$('#compose-new-patient').hidden=mode!=='new';$$('[data-patient-mode]').forEach(b=>{const selected=b.dataset.patientMode===mode;b.classList.toggle('selected',selected);b.setAttribute('aria-pressed',String(selected));});$$('input,select',$('#compose-new-patient')).forEach(i=>i.disabled=mode!=='new');patientSelect.disabled=mode!=='existing';patientSelect.required=mode==='existing';updateVisits();}
  function updateVisits(){const previous=visitSelect.value;visitSelect.replaceChildren(option('new','Create a diagnostics visit'));if(patientMode==='existing'){const p=patient(),d=doctor();for(const v of data.visits.filter(v=>v.status==='active'&&v.patientId===p?.id&&v.doctorId===d?.id))visitSelect.add(option(v.id,'Visit #'+v.id+' · '+v.date));}if([...visitSelect.options].some(o=>o.value===previous))visitSelect.value=previous;$('#compose-visit-fee').disabled=visitSelect.value!=='new';$('#compose-visit-fee').required=visitSelect.value==='new';const p=patient();$('#compose-existing-details').textContent=p?[p.mrn,p.gender,p.dob,p.phone].filter(Boolean).join(' · '):'';}
  function syncDoctors(){const selected=doctorSelect.value;for(const d of data.doctors){if(![...doctorSelect.options].some(o=>o.value===String(d.id)))doctorSelect.add(option(d.id,d.name+(d.qualification?' · '+d.qualification:'')));}if(selected)doctorSelect.value=selected;}
  function syncTests(){testSelect.replaceChildren(option('','Select '+(lab?'a test…':'a scan…')));if(lab&&data.canConfigure){const quick=document.createElement('optgroup');quick.label='Quick tests';for(const [key,p] of Object.entries(presets))quick.append(option('preset:'+key,p.name+' · '+p.parameters[0].unit));testSelect.append(quick);}const group=document.createElement('optgroup');group.label='Your saved '+(lab?'test catalog':'scan catalog');for(const t of data.tests.filter(t=>t.active))group.append(option('test:'+t.id,t.name));testSelect.append(group);if(data.canConfigure)testSelect.add(option('custom','＋ Add any new '+(lab?'test':'scan')));}
  function showTestOptions(){
    const profile=readProfile();const custom=testSelect.value==='custom'||profile?.kind==='existing-empty';$('#compose-custom-profile').hidden=!custom;
    $('#compose-custom-name').disabled=!custom||profile?.kind==='existing-empty';$('#compose-custom-name').required=custom&&profile?.kind!=='existing-empty';$('#compose-custom-specimen').disabled=!custom;$('#compose-custom-specimen').required=false;
    if(profile?.kind==='existing-empty'){$('#compose-custom-name').value=profile.name;$('#compose-custom-specimen').value=profile.specimen||'';}
    if(lab){if(custom&&!$('.parameter-definition'))addDefinition();$$('input,select',$('#compose-parameter-definitions')).forEach(el=>el.disabled=!custom);}
    const fee=$('#compose-test-fee');fee.value=profile?.fee??'';
    $('#compose-test-summary').hidden=!profile||custom;if(profile&&!custom){$('#compose-test-summary').innerHTML='<div><strong>'+E(profile.name)+'</strong><p>'+E(lab?(profile.parameters.length+' result field'+(profile.parameters.length===1?'':'s')):(profile.region||'Ultrasound examination'))+'</p></div><span class="pill">'+(lab?'Measured / text results':'Findings & impression')+'</span>';}
    if(profile&&!custom&&baseValid(false))openResults();
  }
  function baseValid(show=true){
    $$('input',root).forEach(i=>i.setCustomValidity(''));
    if(patientMode==='new'&&!$('#compose-patient-name').value.trim())$('#compose-patient-name').setCustomValidity('Enter the patient’s full name.');
    const profile=readProfile();
    if(profile&&(profile.kind==='custom'||profile.kind==='existing-empty')&&lab){const rows=readDefinitions(),names=new Set();for(const row of $$('.parameter-definition')){const input=$('[data-param-name]',row),name=input.value.trim().toLowerCase();if(!name)input.setCustomValidity('Enter a parameter name.');else if(names.has(name))input.setCustomValidity('Use a different name for each parameter.');names.add(name);}if(!rows.length){if(show)feedback('Add at least one result field.',true);return false;}}
    if(!root.checkValidity()){if(show)root.reportValidity();return false;}
    if(!profile)return false;
    if(profile.kind==='existing-empty'&&!data.canConfigure){if(show)feedback('This test needs result fields configured by an administrator.',true);return false;}
    return true;
  }
  function patientName(){return patientMode==='existing'?patient()?.name:$('#compose-patient-name').value.trim();}
  function captureResults(){if(!currentProfile)return null;if(lab)return {summary:$('#compose-lab-summary')?.value.trim()||'',interpretation:$('#compose-lab-interpretation')?.value.trim()||'',results:$$('[data-compose-parameter]').map(row=>({key:row.dataset.composeParameter,type:row.dataset.resultType,value:$('[data-compose-value]',row).value.trim(),unit:$('[data-compose-unit]',row).value.trim(),range:$('[data-compose-range]',row).value.trim(),flag:$('[data-compose-flag]',row).value}))};return {findings:$('#compose-us-findings')?.value.trim()||'',measurements:$('#compose-us-measurements')?.value.trim()||'',impression:$('#compose-us-impression')?.value.trim()||'',scanDate:$('#compose-us-date')?.value||nowKarachi()};}
  function remember(){if(currentProfile&&dialog.open)drafts.set(currentProfile.selection,captureResults());}
  function openResults(){
    if(!baseValid())return;
    remember();const profile=readProfile();profile.selection=testSelect.value;currentProfile=profile;
    const previous=drafts.get(profile.selection),p=patient();$('#compose-result-title').textContent=profile.name;$('#compose-patient-summary').innerHTML='<div><strong>'+E(patientName())+'</strong><small>'+E([p?.mrn,doctor()?.name].filter(Boolean).join(' · '))+'</small></div><span class="pill">New '+(lab?'lab':'ultrasound')+' report</span>';
    $('#compose-result-fields').hidden=false;$('#compose-result-comments').hidden=false;$('#compose-saved-state').hidden=true;$('#compose-save-feedback').textContent='';
    if(lab){$('#compose-result-fields').innerHTML=profile.parameters.map(param=>{const old=previous?.results.find(r=>r.key===param.key),numeric=param.type==='numeric';return '<section class="result-parameter" data-compose-parameter="'+E(param.key)+'" data-result-type="'+param.type+'"><div class="parameter-title"><h4>'+E(param.name)+'</h4><small>'+(numeric?'Measured result':'Text / qualitative result')+'</small></div><div class="result-input-row"><label>Result <span class="required">*</span>'+(numeric?'<input data-compose-value class="result-value" type="number" step="0.00001" min="-99999999999.99999" max="99999999999.99999" placeholder="Enter value" value="'+E(old?.value||'')+'" required>':'<textarea data-compose-value class="result-value compose-result-value-text" placeholder="Enter result" required>'+E(old?.value||'')+'</textarea>')+'</label><label>Unit '+(numeric?'<span class="required">*</span>':'')+'<input data-compose-unit maxlength="255" placeholder="'+(numeric?'Enter unit':'If applicable')+'" value="'+E(old?.unit??param.unit)+'" '+(numeric?'required':'')+'></label><label>Reference range<input data-compose-range maxlength="255" placeholder="Lab-specific range" value="'+E(old?.range||'')+'"></label></div><details class="result-extra"><summary>Result flag</summary><label>Flag entered by the laboratory<select data-compose-flag>'+['','Normal','High','Low','Abnormal','Critical'].map(f=>'<option value="'+f+'" '+(f===(old?.flag||'')?'selected':'')+'>'+(f||'Not specified')+'</option>').join('')+'</select></label></details></section>';}).join('');$('#compose-result-comments').innerHTML='<div class="studio-notes-grid"><label>Summary (optional)<textarea id="compose-lab-summary" placeholder="Laboratory summary">'+E(previous?.summary||'')+'</textarea></label><label>Interpretation / comments (optional)<textarea id="compose-lab-interpretation" placeholder="Comments entered by the laboratory">'+E(previous?.interpretation||'')+'</textarea></label></div>';}
    else{$('#compose-result-fields').innerHTML='<div class="ultrasound-fields"><label>Scan performed at<input id="compose-us-date" type="datetime-local" value="'+E(previous?.scanDate||nowKarachi())+'"><small class="input-hint">Asia/Karachi</small></label><label>Findings <span class="required">*</span><textarea id="compose-us-findings" required placeholder="Enter the observed findings…">'+E(previous?.findings||'')+'</textarea></label><label>Measurements<textarea id="compose-us-measurements" placeholder="Enter measurements with units, such as mm, cm or mL">'+E(previous?.measurements||'')+'</textarea></label><label>Impression <span class="required">*</span><textarea id="compose-us-impression" required placeholder="Enter the examining clinician’s impression…">'+E(previous?.impression||'')+'</textarea></label></div>';$('#compose-result-comments').innerHTML='';}
    $('#compose-release-note').textContent=data.canVerify?'Save & Print saves these entries, confirms the report and opens its PDF. Check the patient, result values and units before saving.':'Your account can save a draft. A diagnostic verifier must approve and release it before printing.';
    $('#compose-save-print').disabled=!data.canVerify;$('#compose-save-print').hidden=false;$('#compose-save-draft').hidden=false;
    if(!dialog.open)dialog.showModal();setTimeout(()=>$('[data-compose-value],#compose-us-findings',dialog)?.focus({preventScroll:true}),80);
  }
  function lockIntake(){for(const el of $$('input,select,button',root))el.disabled=true;}
  function setBusy(value){busy=value;$$('button',dialog).forEach(b=>b.disabled=value);$('#compose-save-print').disabled=value||!data.canVerify;$('#compose-save-print').textContent=value?'Saving report…':'Save & Print';}
  function parseData(doc){const node=$('#diagnostic-data',doc);if(!node)throw new Error('Could not read the saved report. Open its record before retrying.');return JSON.parse(node.textContent);}
  async function readOrder(){const response=await fetch('/records/'+orderEntity+'/'+context.orderId,{credentials:'same-origin'});if(!response.ok||new URL(response.url).pathname==='/login')throw new Error('Could not reload the saved order. Sign in again if your session expired.');const doc=new DOMParser().parseFromString(await response.text(),'text/html'),snapshot=parseData(doc),order=snapshot.orders.find(o=>o.id===context.orderId);if(!order)throw new Error('The saved order was not found.');context.order=order;context.report=order.reports[0]||null;return order;}
  async function createRecord(entity,payload){
    try{return await A.requestForm('/records/'+entity+'/new',payload,entity);}
    catch(error){if(/server could not be reached|did not confirm/.test(error.message)&&!['lab_report','ultrasound_report','lab_result','lab_test_parameter'].includes(entity)){context.uncertain=entity;throw new Error('The '+entity.replaceAll('_',' ')+' save could not be confirmed. Check its records before creating another one. Confirmed entries are kept.');}throw error;}
  }
  async function ensureProfile(){
    if(context.testId&&(!lab||context.parameters?.every(p=>p.id)))return;
    const p=context.profile;
    if(p.kind==='existing'){context.testId=p.id;context.parameters=p.parameters;return;}
    if(p.kind==='preset'){
      const existing=data.tests.find(t=>t.code===p.code);if(existing){if(!existing.active)throw new Error('This catalog test is inactive. Activate it in the test directory first.');context.testId=existing.id;const active=existing.parameters.filter(x=>x.active);if(active.length!==p.parameters.length||active.some((x,i)=>x.parameter_name&&x.parameter_name!==p.parameters[i].name||x.name!==p.parameters[i].name))throw new Error('The saved quick-test definition differs from this form. Select it from the saved test catalog.');context.parameters=p.parameters.map((x,i)=>({...x,id:active[i].id}));return;}
    }
    if(!context.testId){if(p.kind==='existing-empty')context.testId=p.id;else{const payload=lab?{test_code:p.code||'ARH-'+context.token,test_name:p.name,specimen_requirement:p.specimen,standard_fee:context.intake.testFee,active:'1'}:{scan_code:'ARH-US-'+context.token,scan_name:p.name,body_region:p.specimen,standard_fee:context.intake.testFee,active:'1'};const saved=await createRecord(lab?'lab_test':'ultrasound_type',payload);context.testId=saved.id;}}
    if(lab){context.parameters??=p.parameters.map(x=>({...x}));const response=await fetch('/records/lab_order/new',{credentials:'same-origin'});if(!response.ok||new URL(response.url).pathname==='/login')throw new Error('Could not refresh the test catalog. Sign in again if needed.');const snapshot=parseData(new DOMParser().parseFromString(await response.text(),'text/html'));const savedDefinition=snapshot.tests.find(t=>t.id===context.testId);for(const parameter of context.parameters){if(parameter.id)continue;const found=savedDefinition?.parameters.find(x=>x.active&&x.name===parameter.name&&x.type===parameter.type);if(found)parameter.id=found.id;}for(let i=0;i<context.parameters.length;i++){const param=context.parameters[i];if(param.id)continue;const saved=await createRecord('lab_test_parameter',{lab_test_id:context.testId,parameter_name:param.name,result_type:param.type,unit:param.unit,display_order:String(i),active:'1'});param.id=saved.id;}}
  }
  function intake(){return {mode:patientMode,patientId:patientMode==='existing'?Number(patientSelect.value):null,name:$('#compose-patient-name').value.trim(),dob:$('#compose-dob').value,gender:$('#compose-gender').value,phone:$('#compose-phone').value.trim(),address:$('#compose-address').value.trim(),doctorId:Number(doctorSelect.value),visitId:visitSelect.value==='new'?null:Number(visitSelect.value),visitFee:$('#compose-visit-fee').value||'0',testFee:$('#compose-test-fee').value};}
  function printUrl(){return '/print/'+reportEntity+'/'+context.report.id+'?download=1';}
  function savedView(draft=false){$('#compose-result-fields').hidden=true;$('#compose-result-comments').hidden=true;$('#compose-save-draft').hidden=true;$('#compose-save-print').hidden=true;const box=$('#compose-saved-state');box.className='compose-saved-state';box.hidden=false;box.innerHTML='<div class="success-orbit">✓</div><h3>'+(draft?'Report saved.':'Your report is ready.')+'</h3><p>'+E(context.report.number||'Report #'+context.report.id)+(draft?' · Draft saved to the database.':' · Your PDF contains the patient and results just entered.')+'</p><div class="actions"><a class="button" href="/records/'+reportEntity+'/'+context.report.id+'">Open saved report</a>'+(draft?'':'<a class="button primary" href="'+printUrl()+'">Open PDF / print</a>')+'<a class="button" href="/records/'+orderEntity+'/new?patient_id='+context.patientId+'&doctor_id='+context.intake.doctorId+'&visit_id='+context.visitId+'">New '+(lab?'test':'scan')+'</a></div>';root.dataset.savedReportId=context.report.id;root.dataset.savedOrderId=context.orderId;}
  async function save(print){
    if(busy||!resultForm.reportValidity()||context?.uncertain)return;
    if(!context){context={token:uid(),intake:intake(),profile:currentProfile,patientId:null,visitId:null,orderId:null,report:null,testId:null,parameters:null,resultsSaved:false};lockIntake();}
    if(!context.resultsSaved)context.values=captureResults();
    setBusy(true);feedback('Saving your report…');
    try{
      await ensureProfile();
      const i=context.intake;
      if(!context.patientId){if(i.patientId)context.patientId=i.patientId;else{feedback('Saving patient details…');const saved=await createRecord('patient',{full_name:i.name,date_of_birth:i.dob,gender:i.gender,phone:i.phone,address:i.address,active:'1'});context.patientId=saved.id;}}
      if(!context.visitId){if(i.visitId)context.visitId=i.visitId;else{feedback('Connecting the patient and doctor…');const saved=await createRecord('visit',{patient_id:context.patientId,doctor_id:i.doctorId,consultation_fee:i.visitFee});context.visitId=saved.id;}}
      if(!context.orderId){feedback('Saving the '+(lab?'test':'scan')+' order…');const payload={visit_id:context.visitId,requesting_doctor_id:i.doctorId,charged_fee:i.testFee,priority:'routine'};payload[lab?'lab_test_id':'ultrasound_type_id']=context.testId;const saved=await createRecord(orderEntity,payload);context.orderId=saved.id;}
      await readOrder();const values=context.values;
      if(!context.resultsSaved){
        if(context.report&&context.report.status!=='draft')throw new Error('This report has already been confirmed. Open it to review the saved entries.');
        const payload=lab?{result_summary:values.summary,interpretation:values.interpretation}:{findings:values.findings,measurements_summary:values.measurements,impression:values.impression,scan_date:values.scanDate};
        if(!context.report){payload[orderEntity+'_id']=context.orderId;const saved=await createRecord(reportEntity,payload);context.report={id:saved.id,status:'draft',results:[]};}
        else await A.requestForm('/records/'+reportEntity+'/'+context.report.id+'/edit',payload,reportEntity);
        if(lab){for(let index=0;index<context.parameters.length;index++){const p=context.parameters[index],v=values.results.find(v=>v.key===p.key);if(!v)throw new Error('A result field changed. Reopen the result entry screen.');feedback('Saving result '+(index+1)+' of '+context.parameters.length+'…');const existing=context.report.results.find(r=>r.parameterId===p.id);const payload={report_id:context.report.id,parameter_id:p.id,numeric_result:v.type==='numeric'?v.value:'',text_result:v.type==='text'?v.value:'',unit:v.unit||(existing?'—':''),reference_range:v.range||(existing?'—':''),abnormal_flag:v.flag||(existing?'—':''),critical_flag:v.flag==='Critical'?'1':'0'};const saved=await A.requestForm('/records/lab_result/'+(existing?existing.id+'/edit':'new'),payload,'lab_result');if(!existing)context.report.results.push({id:saved.id,parameterId:p.id});}}
        context.resultsSaved=true;$$('input,select,textarea',$('#compose-result-fields')).forEach(e=>e.disabled=true);$$('input,select,textarea',$('#compose-result-comments')).forEach(e=>e.disabled=true);
      }
      if(print){
        if(!data.canVerify)throw new Error('Your report is saved as a draft. A diagnostic verifier must release it before printing.');
        await readOrder();if(context.report.status==='draft'){feedback('Confirming the completed report…');await A.requestForm('/records/'+reportEntity+'/'+context.report.id+'/action',{action:'verify'},reportEntity);await readOrder();}
        if(context.report.status==='verified'){feedback('Preparing your printable report…');await A.requestForm('/records/'+reportEntity+'/'+context.report.id+'/action',{action:'release'},reportEntity);}
        await readOrder();if(!['released','amended'].includes(context.report.status))throw new Error('This report is not ready for printing. Open the saved record to check its status.');
        feedback('Saved. Opening your new PDF…');savedView(false);A.navigate(printUrl());
      }else{await readOrder();feedback('');savedView(true);}
    }catch(error){feedback(error.message,true);const target=$('#compose-save-feedback');const links=document.createElement('div');links.className='actions';links.style.marginTop='12px';if(context.report){const a=document.createElement('a');a.className='button';a.href='/records/'+reportEntity+'/'+context.report.id;a.textContent='Open saved report';links.append(a);}else if(context.orderId){const a=document.createElement('a');a.className='button';a.href='/records/'+orderEntity+'/'+context.orderId;a.textContent='Open saved order';links.append(a);}if(context.uncertain){const a=document.createElement('a');a.className='button';a.href='/records/'+context.uncertain;a.textContent='Check saved records';links.append(a);}target.append(links);}
    finally{setBusy(false);if(context.uncertain){$('#compose-save-print').disabled=true;$('#compose-save-draft').disabled=true;}}
  }
  function close(){if(busy)return;remember();dialog.close();}
  for(const p of data.patients)patientSelect.add(option(p.id,p.name+' · '+p.mrn));syncDoctors();syncTests();
  $('#compose-dob').max=nowKarachi().slice(0,10);setPatientMode(patientMode);if(!data.canRegister)$('[data-patient-mode="new"]').disabled=true;
  $$('[data-patient-mode]').forEach(b=>b.addEventListener('click',()=>setPatientMode(b.dataset.patientMode)));
  patientSelect.addEventListener('change',updateVisits);doctorSelect.addEventListener('change',updateVisits);visitSelect.addEventListener('change',updateVisits);
  testSelect.addEventListener('change',showTestOptions);$('#compose-enter-results').addEventListener('click',openResults);
  $('#compose-add-parameter')?.addEventListener('click',()=>{addDefinition();updateDefinitions();});
  $('#compose-parameter-definitions')?.addEventListener('click',e=>{const b=e.target.closest('[data-remove-parameter]');if(b){b.closest('.parameter-definition').remove();if(!$('.parameter-definition'))addDefinition();}});
  $('#compose-parameter-definitions')?.addEventListener('change',updateDefinitions);
  root.addEventListener('submit',e=>{e.preventDefault();openResults();});root.addEventListener('input',e=>e.target.setCustomValidity?.(''));
  resultForm.addEventListener('submit',e=>{e.preventDefault();save(true);});$('#compose-save-draft').addEventListener('click',()=>save(false));$('#compose-result-close').addEventListener('click',close);dialog.addEventListener('cancel',e=>{e.preventDefault();close();});
  document.addEventListener('aura:doctor-added',e=>{if(!data.doctors.some(d=>d.id===e.detail.id))data.doctors.push(e.detail);syncDoctors();doctorSelect.value=e.detail.id;updateVisits();});
  const query=new URLSearchParams(location.search);if(query.get('patient_id')&&data.patients.some(p=>p.id===Number(query.get('patient_id')))){setPatientMode('existing');patientSelect.value=query.get('patient_id');}if(query.get('doctor_id'))doctorSelect.value=query.get('doctor_id');updateVisits();if(query.get('visit_id')&&[...visitSelect.options].some(o=>o.value===query.get('visit_id'))){visitSelect.value=query.get('visit_id');updateVisits();}
})();
