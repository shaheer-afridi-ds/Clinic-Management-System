'use strict';
(() => {
  const root=document.querySelector('#report-document');if(!root)return;
  const button=document.querySelector('[data-download-pdf]');
  const text=el=>el?.textContent.trim()||'';
  let assets;
  async function loadAssets(){
    if(assets)return assets;
    assets=(async()=>{
      const base64=buffer=>{const bytes=new Uint8Array(buffer);let value='';for(let i=0;i<bytes.length;i+=8192)value+=String.fromCharCode(...bytes.subarray(i,i+8192));return btoa(value);};
      const fonts=await Promise.all(['DejaVuSans.ttf','DejaVuSans-Bold.ttf'].map(async file=>{const r=await fetch('/static/fonts/'+file);if(!r.ok)throw new Error('The local report font could not be loaded.');return base64(await r.arrayBuffer());}));
      const logo=root.querySelector('.report-logo');await logo.decode();const canvas=document.createElement('canvas');canvas.width=400;canvas.height=400;const ctx=canvas.getContext('2d');ctx.fillStyle='#ffffff';ctx.fillRect(0,0,400,400);ctx.drawImage(logo,0,0,400,400);
      return {fonts,logo:canvas.toDataURL('image/jpeg',.95)};
    })().catch(error=>{assets=null;throw error;});
    return assets;
  }
  async function createPDF(){
    if(!window.jspdf?.jsPDF)throw new Error('The PDF exporter could not load. Use Print / save PDF instead.');
    const loaded=await loadAssets(),doc=new window.jspdf.jsPDF({unit:'mm',format:'a4',compress:true});
    doc.addFileToVFS('Aura-Regular.ttf',loaded.fonts[0]);doc.addFont('Aura-Regular.ttf','Aura','normal');doc.addFileToVFS('Aura-Bold.ttf',loaded.fonts[1]);doc.addFont('Aura-Bold.ttf','Aura','bold');
    doc.setProperties({title:root.dataset.reportTitle+' - '+root.dataset.reportNumber,subject:'Ar Raheem Healthcare report',author:'Ar Raheem Healthcare',creator:'AURA'});
    const ink=[24,57,70],muted=[95,121,131],green=[14,94,73],width=174,bottom=263;let y=0,page=0;
    const font=(size=9,bold=false,color=ink)=>{doc.setFont('Aura',bold?'bold':'normal');doc.setFontSize(size);doc.setTextColor(...color);};
    const wrap=(value,w)=>doc.splitTextToSize(String(value??'').replace(/\r\n/g,'\n').replace(/\t/g,'    '),w);
    function header(){page++;doc.addImage(loaded.logo,'JPEG',17,14,20,20,undefined,'FAST');font(15,true,[7,60,77]);doc.text('AR RAHEEM HEALTHCARE',42,21);font(8,false,muted);doc.text('Compassionate care. Clear results.',42,27);font(6,false,muted);doc.text('NEAR JAME MASJID NOOR, KOHAT ROAD, PAKISTAN',42,32);doc.setDrawColor(...green);doc.setLineWidth(.7);doc.line(18,40,192,40);y=49;if(page>1){font(8,true,green);doc.text(root.dataset.reportTitle+' · '+root.dataset.reportNumber+' · continued',18,y);y+=10;}}
    function nextPage(){doc.addPage();header();}
    function ensure(h){if(y+h>bottom)nextPage();}
    function lines(value,options={}){const {size=9,bold=false,color=ink,x=18,w=width,gap=4.8}=options;font(size,bold,color);for(const line of wrap(value,w)){ensure(gap);font(size,bold,color);doc.text(line,x,y);y+=gap;}}
    header();font(7,false,muted);doc.text(text(root.querySelector('.report-kicker')),18,y);y+=9;lines(root.dataset.reportTitle,{size:20,bold:true,gap:9});font(8,true,ink);lines(root.dataset.reportNumber+' · '+text(root.querySelector('.report-id span')),{size:8,color:muted,gap:5});y+=6;
    const meta=[...root.querySelectorAll('[data-pdf-meta]')];
    for(let i=0;i<meta.length;i+=2){const pair=meta.slice(i,i+2);font(8,true);const valueLines=pair.map(el=>wrap(text(el.querySelector('strong')),77));const height=11+Math.max(...valueLines.map(x=>x.length))*4.2;ensure(height+3);doc.setFillColor(244,248,248);doc.roundedRect(18,y-4,width,height,1.5,1.5,'F');pair.forEach((el,j)=>{const x=22+j*87;font(6,false,muted);doc.text(text(el.querySelector('small')).toUpperCase(),x,y);font(8,true);doc.text(valueLines[j],x,y+5,{lineHeightFactor:1.45});});y+=height+1;}
    y+=7;const draft=root.querySelector('[data-pdf-draft]');if(draft){lines(text(draft),{size:9,bold:true,color:[142,101,31]});y+=6;}
    const testTitle=root.querySelector('.report-test-title');if(testTitle){lines(text(testTitle),{size:11,bold:true,color:green,gap:6});y+=3;}
    const table=root.querySelector('[data-pdf-table]');
    if(table){const headings=[...table.querySelectorAll('thead th')].map(text);const columns=headings.length===5?[52,30,23,45,24]:[112,62];
      function tableHead(){ensure(13);doc.setFillColor(14,76,72);doc.rect(18,y-4,width,10,'F');let x=18;headings.forEach((heading,i)=>{font(6.5,true,[255,255,255]);doc.text(wrap(heading,columns[i]-5),x+2.5,y+1);x+=columns[i];});y+=11;}
      tableHead();
      [...table.querySelectorAll('tbody tr')].forEach((tr,rowIndex)=>{const cells=[...tr.querySelectorAll('td')].map(text);font(8);const wrapped=cells.map((cell,i)=>wrap(cell,columns[i]-5));let offset=0,remaining=Math.max(...wrapped.map(c=>c.length));
        while(remaining>0){if(y+10>bottom){nextPage();tableHead();}const capacity=Math.max(1,Math.floor((bottom-y-5)/4.5)),count=Math.min(remaining,capacity),height=count*4.5+6;if(rowIndex%2===1){doc.setFillColor(246,249,249);doc.rect(18,y-3,width,height,'F');}let x=18;wrapped.forEach((cell,i)=>{font(8,i===1);doc.text(cell.slice(offset,offset+count),x+2.5,y+1,{lineHeightFactor:1.5});x+=columns[i];});doc.setDrawColor(224,234,235);doc.setLineWidth(.2);doc.line(18,y+height-3,192,y+height-3);y+=height;offset+=count;remaining-=count;if(remaining>0){nextPage();tableHead();}}
      });y+=8;
    }
    for(const note of root.querySelectorAll('[data-pdf-note]')){ensure(18);lines(text(note.querySelector('h3')),{size:9,bold:true,color:green,gap:5});y+=1;lines(text(note.querySelector('p')),{size:8.5,gap:5});y+=7;}
    const signatures=[...root.querySelectorAll('[data-pdf-signature]')];if(signatures.length){ensure(32);y+=8;doc.setDrawColor(220,232,232);doc.line(18,y-5,192,y-5);const startY=y;let maxY=y;signatures.forEach((el,i)=>{y=startY;lines(text(el.querySelector('small')).toUpperCase(),{size:6.5,color:muted,x:18+i*87,w:78,gap:5});lines(text(el.querySelector('strong')),{size:8,x:18+i*87,w:78,gap:5});if(el.querySelector('span'))lines(text(el.querySelector('span')),{size:6.5,color:muted,x:18+i*87,w:78,gap:4});maxY=Math.max(maxY,y);});y=maxY;}
    const total=doc.getNumberOfPages();for(let i=1;i<=total;i++){doc.setPage(i);doc.setDrawColor(...green);doc.setLineWidth(.5);doc.line(18,273,192,273);font(7,true,green);doc.text('AR RAHEEM HEALTHCARE',105,279,{align:'center'});font(6,false,muted);doc.text('NEAR JAME MASJID NOOR, KOHAT ROAD, PAKISTAN',105,284,{align:'center'});if(root.dataset.demo==='true'){font(5.5,false,muted);doc.text('Academic demonstration · Synthetic records · Not for clinical use',105,288,{align:'center'});}font(5.5,false,muted);doc.text(root.dataset.reportNumber,18,292);doc.text('Page '+i+' of '+total,192,292,{align:'right'});}
    return doc;
  }
  window.AuraPDF={create:createPDF};
  const next=document.querySelector('#next-diagnostic-report');if(next){const q=new URLSearchParams();for(const key of ['patient','doctor','visit'])if(root.dataset[key+'Id'])q.set(key+'_id',root.dataset[key+'Id']);next.href+='?'+q;}
  if(new URLSearchParams(location.search).get('download')==='1')setTimeout(()=>button?.click(),200);

  button?.addEventListener('click',async()=>{const original=button.innerHTML,status=document.querySelector('#pdf-export-status');button.disabled=true;button.textContent='Preparing PDF…';if(status)status.textContent='Preparing your PDF…';try{const doc=await createPDF();doc.save('Ar-Raheem-'+root.dataset.reportNumber.replace(/[^a-z0-9_-]/gi,'-')+'.pdf');if(status)status.textContent='PDF created. Check your downloads, or use Print / save PDF.';}catch(error){if(status)status.textContent=error.message+' Use Print / save PDF, or retry the download.';console.error('AURA PDF export:',error);window.Aura?.toast(error.message+' You can also use Print / save PDF.');}finally{button.disabled=false;button.innerHTML=original;}});
})();
