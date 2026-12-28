'use strict';
const byId=id=>document.getElementById(id);
function demandChart(){
  const data=JSON.parse(byId('values').textContent), curve=byId('curve');
  const years=[...document.querySelectorAll('.years button')];
  let year,peak,values;
  const x=i=>42+444*i/91, y=v=>166-155*(v-24000)/30000;
  function highlight(i){
    const v=values[i], colour=i===peak?'#ffb575':'#fcf8e4';
    const date=new Date(year,6,i+1).toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'});
    byId('peak').innerHTML='<strong>'+v.toLocaleString('en-US')+'</strong> MW <small>'+date.toUpperCase()+'</small>';
    byId('marker').innerHTML='<line x1="'+x(i)+'" y1="'+y(v)+'" x2="'+x(i)+'" y2="166" stroke="'+colour+'" stroke-dasharray="4 4"/><circle cx="'+x(i)+'" cy="'+y(v)+'" r="11" fill="'+colour+'" opacity=".17"/><circle cx="'+x(i)+'" cy="'+y(v)+'" r="5" fill="'+colour+'" stroke="#0c3536" stroke-width="2"/>';
  }
  function draw(btn){
    years.forEach(el=>el.setAttribute('aria-pressed',String(el===btn)));
    year=Number(btn.textContent);values=data[year];peak=values.indexOf(Math.max(...values));
    const d=values.map((v,i)=>(i?'L':'M')+x(i).toFixed(1)+','+y(v).toFixed(1)).join(' ');
    const ticks=[30000,40000,50000].map(v=>'<path d="M42 '+y(v)+'H486" stroke="#416260" stroke-dasharray="3,4"/><text x="0" y="'+(y(v)+5)+'">'+v/1000+'k</text>').join('');
    curve.innerHTML='<svg viewBox="0 0 488 196" font-size="14" font-family="Plex, Arial" fill="#c0d9d5"><defs><linearGradient id="fill" x2="0" y2="1"><stop stop-color="#77efd0" stop-opacity=".42"/><stop offset="1" stop-color="#77efd0" stop-opacity=".01"/></linearGradient></defs>'+ticks+'<path d="'+d+' L486 166H42Z" fill="url(#fill)"/><path d="'+d+'" stroke="#8eefd1" stroke-linejoin="round" stroke-width="2.6" fill="none"/><path d="M42 166H486" stroke="#577571"/><text x="42" y="189">Jul 1</text><text x="193" y="189">Aug 1</text><text x="345" y="189">Sep 1</text><text x="486" text-anchor="end" y="189">Sep 30</text><g id="marker"></g></svg>';
    curve.setAttribute('aria-label','Daily demand for summer '+year+'. Peak '+values[peak].toLocaleString('en-US')+' megawatts.');
    highlight(peak);
  }
  years.forEach(btn=>btn.addEventListener('click',()=>draw(btn)));
  draw(years[0]);
  function inspect(ev){
    const r=curve.getBoundingClientRect();
    const i=Math.round(((ev.clientX-r.left)/r.width*488-42)/444*91);
    highlight(Math.min(91,Math.max(i,0)));
  }
  curve.addEventListener('pointermove',inspect);
  curve.addEventListener('pointerdown',inspect);
  curve.addEventListener('pointerleave',()=>highlight(peak));
}
function directory(){
  const tabs=[...document.querySelectorAll('.paths button')];
  const rows=[...document.querySelectorAll('.row')];
  const inputs=['search','industry','tool'].map(byId);
  let focus='';
  function update(){
    const [query,sector,tool]=inputs.map(el=>el.value.trim());
    let n=0;
    rows.forEach(r=>{
      const d=r.dataset,terms=(r.textContent+' '+d.tools+' '+d.sector).toLowerCase();
      r.hidden=!!((focus&&focus!==d.focus)||(sector&&sector!==d.sector)||(tool&&!d.tools.split(',').includes(tool))||!query.toLowerCase().split(/\s+/).every(q=>terms.includes(q)));
      if(!r.hidden)n++;
    });
    byId('count').textContent=n+(n===1?' project':' projects');
    byId('empty').hidden=n!==0;
  }
  tabs.forEach((b,i)=>b.addEventListener('click',()=>{
    focus=i?b.textContent:'';
    tabs.forEach(t=>t.setAttribute('aria-pressed',String(t===b)));
    update();
  }));
  inputs.forEach(el=>el.addEventListener('input',update));
  byId('clear').addEventListener('click',()=>{inputs.forEach(el=>el.value='');tabs[0].click()});
  update();
}
if(byId('curve')) demandChart();
if(byId('list')) directory();
if(byId('scope')){
  const measures=[[10.8584,10.7887,9.4274,360387],[10.9709,10.9289,9.3827,209939],[10.895,10.8398,9.3532,153831],[10.6941,10.8263,9.1813,90254]];
  function compare(){
    const fields=['Row average','Weighted by sales','Profit ÷ sales','Unexplained gap'];
    byId('comparison').innerHTML=measures[byId('scope').selectedIndex].map((n,i)=>'<div>'+fields[i]+'<b>'+(i===3?'$'+n.toLocaleString('en-US'):n.toFixed(2)+'%')+'</b></div>').join('');
  }
  byId('scope').addEventListener('change',compare);compare();
}
if (byId('family')) {
  const select = byId('family');
  function filterRoles() {
    const all = select.value === 'All roles';
    document.querySelectorAll('.signals').forEach((section,i) => {
      section.hidden = i !== select.selectedIndex;
    });
    let shown = 0;
    document.querySelectorAll('.sample li').forEach(row => {
      row.hidden = !all && row.dataset.group !== select.value;
      if (!row.hidden) shown++;
    });
    byId('role-total').textContent = String(shown);
  }
  select.addEventListener('change', filterRoles);
  filterRoles();
}
