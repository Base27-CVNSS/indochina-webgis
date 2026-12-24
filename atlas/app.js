'use strict';
const $=id=>document.getElementById(id);
const icons={
 map:'M3 5l6-2 6 2 6-2v16l-6 2-6-2-6 2z M9 3v16M15 5v16',
 list:'M4 6h1m4 0h11M4 12h1m4 0h11M4 18h1m4 0h11',
 book:'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14',
 info:'M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0M12 11v5m0-9v.2',
 download:'M12 3v12m-5-5 5 5 5-5M4 14v5a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-5',
 close:'M6 6l12 12M6 18 18 6', search:'M17 10.5a6.5 6.5 0 1 1-13 0 6.5 6.5 0 1 1 13 0M15.5 15.5l5 5',
 reset:'M4 4v5h5M4 9a8.5 8.5 0 1 1 .1 6', layers:'M2 7l10-5 10 5-10 5z M2 12l10 5 10-5M2 17l10 5 10-5',
 chart:'M4 20V10m5 10V4m5 16v-6m5 6V7', filter:'M3 7h4m4 0h10M3 17h10m4 0h4M11 7a2 2 0 1 0-4 0 2 2 0 1 0 4 0M17 17a2 2 0 1 0-4 0 2 2 0 1 0 4 0',
 grid:'M3 3h18v18H3z M3 12h18M12 3v18',
 pin:'M19 10c0 5-7 12-7 12S5 15 5 10a7 7 0 1 1 14 0M14.5 10a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0',
 wave:'M2 6q2 2.5 5 0t5 0 5 0 5 0 M2 12q2 2.5 5 0t5 0 5 0 5 0 M2 18q2 2.5 5 0t5 0 5 0 5 0',
 target:'M20 12a8 8 0 1 1-16 0 8 8 0 1 1 16 0M12 1v5m0 12v5M1 12h5m12 0h5M12 12h.1',
 expand:'M4 9V4h5m6 0h5v5M4 15v5h5m6 0h5v-5', split:'M3 4h18v16H3zM12 4v16',
 plus:'M5 12h14m-7-7v14',minus:'M5 12h14',
 fit:'M4 11V5h6m4 0h6v6M4 14v5h6m4 0h6v-5M9 12h6M12 9v6',
 link:'M9 15l6-6M10 6l2-2a5.65 5.65 0 0 1 8 8l-2 2M14 18l-2 2a5.65 5.65 0 0 1-8-8l2-2',
 unlink:'M9 6 8 2m-2 7-4-1m16 7 4 1m-7 2 1 4M13 5l1-1a4.25 4.25 0 0 1 6 6l-2.5 2.5M11 19l-1 1a4.25 4.25 0 0 1-6-6l2.5-2.5'
};
const icon=k=>'<svg aria-hidden="true" viewBox="0 0 24 24"><path d="'+icons[k]+'"/></svg>';
document.querySelectorAll('[data-icon]').forEach(b=>b.insertAdjacentHTML('afterbegin',icon(b.dataset.icon)));
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const number=(n,d=1)=>n.toLocaleString('vi-VN',{maximumFractionDigits:d});
const meters=m=>m==null?'Chưa xác định':number(m,2)+' m';
const edition=r=>r.ed===1?'I · 1900–1947':'II · 1947–1959';
const edge={single:'Mép đơn',double:'Mép đôi',odd:'Khác thường'};
const methods={auto:'Đo tự động',hand:'Đo bằng tay',unsettled:'Điểm bất nhất',none:'Thiếu điểm đo'};
const sources={survey:'Đo thực địa','survey, updated':'Đo và cập nhật',sketch:'Phác họa',mosaic:'Ảnh ghép',photo:'Ảnh chụp','none read':'Chưa đọc được'};
const evidence={'the margin':'tọa độ lề',"the sheet's name":'tên tờ','the diagram':'sơ đồ ghép','the map at its edges':'mép tờ liền kề'};
const legend={scan:{auto:'Đặt tự động',manual:'Có người hỗ trợ'},error:{near:'Đến 200 m',mid:'Trên 200–400 m',high:'Trên 400–600 m',far:'Trên 600 m',unknown:'Chưa xác định'}};
const origin='https://github.com/Base27-CVNSS/indochina-webgis';
const annotation=r=>origin+'/blob/main/results/annotations/'+r.id+'.json';
const cases={
 kh:['Khong (W)','Ô mục lục lệch 75 km','5923ac6c'],
 hp:['Hải Phòng','Kiểm tra gốc tọa độ','59b7ab12'],
 dn:['Haut-Donnaï','Sông Đồng Nai qua hai ấn bản','a5e4cf58'],
 kt:['Kon Tum','Thủy hệ đối chiếu',null]
};
const mobile=matchMedia('(max-width:680px)'),drawer=matchMedia('(max-width:860px)');
const defaults=()=>({mode:'scan',by:'edition',opacity:1,shift:true,water:false,labels:true,grid:true,excluded:new Set(),filters:{},pin:null,selected:null,sync:true});
let all=[],state={...defaults(),rows:[]},hovered=null,syncing=false,timer,wasHome=true,scanViewer=null;
const maps=Atlas.views;
const byPrefix=id=>all.find(r=>r.id.startsWith(id));
function toast(s,ms=3000){$('status').hidden=false;$('status').textContent=s;clearTimeout(timer);timer=setTimeout(()=>$('status').hidden=true,ms)}
function panel(show){
  document.body.classList.toggle('panelOpen',show&&drawer.matches);$('shade').hidden=!(show&&drawer.matches);
  if(show&&document.body.classList.contains('full')){document.body.classList.remove('full');resize()}
}
const byEdge=()=>state.mode==='error'&&state.by==='edge';
function controls(){
  $('grouping').hidden=state.mode!=='error';
  $('grouping').querySelectorAll('button').forEach(b=>{b.classList.toggle('active',state.by===b.dataset.by);b.setAttribute('aria-pressed',b.dataset.by===state.by)});
  ['grid','shift','labels','water'].forEach(k=>$(k).checked=state[k]);
  $('opacity').value=state.opacity*100;$('opacity').style.setProperty('--pct',state.opacity*100+'%');$('pct').textContent=state.opacity*100+'%';
  $('shiftStatus').textContent=state.shift?'505 m về đông · 13 m về nam':'Đang hiển thị theo gốc in ban đầu';
  $('waterHelp').hidden=!state.water;$('osm').textContent=state.water?' · © OpenStreetMap contributors':'';
  $('mode').querySelectorAll('button').forEach(b=>{const on=b.dataset.val===state.mode;b.classList.toggle('active',on);b.setAttribute('aria-pressed',on)});
  $('sync').setAttribute('aria-pressed',state.sync);$('sync').title=state.sync?'Bỏ đồng bộ hai bản đồ':'Đồng bộ hai bản đồ';$('sync').innerHTML=icon(state.sync?'link':'unlink');
  $('sync').hidden=$('maps').dataset.layout!=='both';$('split').hidden=!$('sync').hidden;
}
const group=r=>state.mode==='error'?r.band:r.manual?'manual':'auto';
function passes(r,f){
  return Object.entries(f).every(([k,v])=>!v||(k==='special'?(v==='misplaced'?r.misplaced:v==='open'?r.layout==='open':v==='early'?['both','1945-1950'].includes(r.photos):r.status==='draft'):k==='placement'?r.manual===(v==='manual'):String(r[k])===v));
}
function update(){
  const base=all.filter(r=>passes(r,state.filters));state.rows=base.filter(r=>!state.excluded.has(group(r)));
  $('legend').innerHTML=Object.entries(legend[state.mode]).map(([k,t])=>{
    const col=Atlas.colors[k];
    return '<label class="legendItem"><input type="checkbox" value="'+k+'" '+(state.excluded.has(k)?'':'checked')+' style="--key:'+col+';--fill:'+col+';--check:'+(['near','unknown','high'].includes(k)?'#164138':'#fff')+'"><span>'+t+'</span><output>'+base.filter(r=>group(r)===k).length+'</output></label>'
  }).join('')+(state.mode==='error'?'<small>Sọc trắng · đo tay. Sọc xám · điểm bất nhất. Mũi tên chỉ hướng lệch rõ trên 600 m.</small>':'');
  $('count').textContent=state.rows.length;
  for(const n of [1,2]){
    const badge=$('badge'+n), label=byEdge()?(n===1?'Mép đôi và khác':'Mép đơn'):(n===1?'1900–1947':'1947–1959');
    badge.querySelector('strong').textContent=byEdge()?(n===1?'A':'B'):(n===1?'I':'II');
    badge.querySelector('span').textContent=label;
    badge.title='Đổi kích thước khung '+label;
    $('map'+n).setAttribute('aria-label',byEdge()?label:'Ấn bản '+(n===1?'thứ nhất':'thứ hai'));
    $('mobile-switch').children[n-1].textContent=byEdge()?label:(n===1?'I · ':'II · ')+label;
    $('n'+n).textContent=state.rows.filter(r=>Atlas.side(state,r)===n).length+' tờ';
  }
  const n=Object.values(state.filters).filter(Boolean).length;$('applied').textContent=n?'('+n+')':'';
  if(state.selected&&!state.rows.includes(state.selected))closeSheet();
  controls();Atlas.draw();
}
function move(v){
  if(syncing)return;
  wasHome=false;
  if(!state.sync||maps.length!==2)return;
  const other=maps.find(x=>x!==v);
  if(!other.el.clientWidth)return;
  syncing=true;
  try{other.map.setView(v.map.getCenter(),v.map.getZoom(),{animate:false})}finally{syncing=false}
}
function locate(ll,z){
  syncing=true;
  try{for(const {map} of maps)map.setView(ll,z,{animate:false})}finally{syncing=false}
  wasHome=false;Atlas.draw();coords(ll[0],ll[1])
}
function fit(bounds=[[8.4,100.65],[23.85,110.65]],home=true){
  const m=Atlas.activeMap(),s=m.getSize(),bb=L.latLngBounds(bounds);
  const top=home?65:80, bottom=home?27:60;
  const z=Math.min(12,m.getBoundsZoom(bb,false,[home?16:70,Math.min(s.y*.38,top+bottom)]));
  const p=m.project(bb.getNorthWest(),z),q=m.project(bb.getSouthEast(),z);
  const a=m.unproject([(p.x+q.x)/2,(p.y+q.y)/2-(top-bottom)/2],z);
  locate([a.lat,a.lng],z);wasHome=home
}
function resize(){
  const old=wasHome,m0=maps.length?Atlas.activeMap():null,center=m0?.getCenter(),zoom=m0?.getZoom();
  syncing=true;
  for(const v of maps)v.map.invalidateSize({pan:false,animate:false});
  syncing=false;
  if(!maps.length)return;
  if(old)fit();else if(state.sync)locate([center.lat,center.lng],zoom)
  Atlas.draw()
}
function layout(which){
  const m=maps.length?Atlas.activeMap():null,c=m?.getCenter(),z=m?.getZoom(),home=wasHome;
  $('maps').dataset.layout=which;
  $('mobile-switch').querySelectorAll('button').forEach(b=>b.classList.toggle('active',b.dataset.mode===which));
  for(const v of maps)v.map.invalidateSize({pan:false,animate:false});
  if(m){if(home)fit();else locate([c.lat,c.lng],z)}
  controls()
}
function coords(lat,lon){$('coords').textContent=lat.toFixed(4)+'° B  ·  '+lon.toFixed(4)+'° Đ'}
function hover(r,e){
  const box=$('pointer');if(e)coords(e.latlng.lat,e.latlng.lng);
  if(!r||mobile.matches){box.hidden=true;return}
  const a=$('maps').getBoundingClientRect(),p=e.originalEvent;
  if(hovered!==r){box.innerHTML='<b>'+esc(r.name)+'</b> · '+(r.ed===1?'I':'II')+'<small>'+edge[r.edge]+' · '+(r.error===null?methods[r.method]:meters(r.error))+'</small>';hovered=r}
  box.hidden=false;box.style.left=Math.min(a.width-box.offsetWidth-8,p.clientX-a.left+15)+'px';box.style.top=Math.min(a.height-box.offsetHeight-10,p.clientY-a.top+15)+'px';
}
function select(matches){
  hover(null);state.pin=null;
  if(!matches.length){closeSheet();panel(false);Atlas.draw();return}
  const i=matches.indexOf(state.selected);
  showSheet(matches[(i+1)%matches.length],false,matches)
}
function closeSheet(){
  state.selected=null;
  $('browse').hidden=false;$('detail').hidden=true;$('panel').scrollTop=0;
  if(location.hash.startsWith('#to='))history.replaceState(null,'',location.pathname+location.search);
  Atlas.draw()
}
function clearSearch(){$('query').value='';$('hits').hidden=true}
function reset(){
  Object.assign(state,defaults());closeSheet();clearSearch();update();layout(mobile.matches?'2':'both');fit()
}
function showSheet(r,zoom=true,overlaps=[]){
  if(!r)return;
  if(!state.rows.includes(r)){state.filters={};state.excluded.clear();update()}
  clearSearch();state.selected=r;state.pin=null;hover(null);
  $('browse').hidden=true;$('detail').hidden=false;panel(true);
  if($('maps').dataset.layout!=='both'&&$('maps').dataset.layout!==String(Atlas.side(state,r)))layout(String(Atlas.side(state,r)));
  const rows=[
    ['Kiểu mép',edge[r.edge]+(r.layout==='open'?' · hở cạnh':'')],['Đặt tờ',r.manual?'Có hỗ trợ':'Tự động'],
    ['Phép đo',methods[r.method]],['Gốc in',r.before!=null?meters(r.before):'—'],['Sau hiệu chỉnh',meters(r.error)],
    ['Điểm kiểm tra',r.check!=null?meters(r.check):'—'],['Nguồn vẽ',sources[r.kind]],
    ['Không ảnh',r.photos==='both'?'1945–50 và 1952–54':r.photos||'—'],['Hồ sơ VMA',r.status==='draft'?'Bản nháp':'Công khai']
  ];
  const msg=r.method==='unsettled'?'Các điểm kiểm tra không thống nhất. Không dùng trị số kiểm tra làm sai số của tờ.':r.method==='none'?'Không có điểm kiểm tra sử dụng được.':r.error>600?'Sai số trên 600 m. Cần đối chiếu địa vật trước khi sử dụng.':'Sai số còn lại sau khi dịch gốc tọa độ.';
  const extra=r.misplaced?'<div class="notice"><b>Mục lục lệch '+number(r.misplaced.km,2)+' km</b>Ô viền đỏ đứt nét là vị trí ghi trong mục lục. Viền xanh đậm là vị trí đã xác định.</div>':'';
  const other=all.filter(o=>o.ed!==r.ed&&Geo.contains(o.geo.ring,Geo.project(r.g[4].slice(2))));
  $('detail').innerHTML='<div class="row"><button class="text" id="back">'+icon('layers')+' Lớp bản đồ</button><button class="icon" aria-label="Đóng hồ sơ" id="dismiss">'+icon('close')+'</button></div>'+
    '<button id="scan" class="preview"><span>'+icon('expand')+' Xem bản quét</span></button>'+
    '<div class="suptitle">ẤN BẢN '+edition(r)+'</div><h2>'+esc(r.name)+'</h2><div class="desc">Tâm khung · '+r.g[4][3].toFixed(4)+'° B · '+r.g[4][2].toFixed(4)+'° Đ</div>'+
    '<div class="notice" style="--marker:'+Atlas.colors[r.band]+'"><b>'+meters(r.error)+'</b>'+msg+'</div>'+
    '<button id="center" class="primary wide">'+icon('target')+' Định vị tờ</button>'+extra+
    (r.misplaced?'<button id="misplaced" class="outline wide">So với ô mục lục</button>':'')+
    (overlaps.length>1?'<h3>Chồng lấn tại điểm chọn</h3>'+overlaps.filter(o=>o!==r).map(o=>'<button class="outline wide" data-id="'+o.id+'">'+esc(o.name)+'</button>').join(''):'')+
    (other.length?'<button class="outline wide" data-id="'+other[0].id+'">'+icon('split')+' Cùng vị trí · Ấn bản '+(r.ed===1?'II':'I')+'</button>':'')+
    '<dl class="stats">'+rows.map(([k,v])=>'<div><dt>'+k+'</dt><dd>'+v+'</dd></div>').join('')+'</dl>'+
    (r.evidence?.length&&!r.manual?'<p>Nguồn xác nhận gồm '+r.evidence.map(k=>evidence[k]).join(', ')+'.</p>':'')+
    '<p class="note">Trị số kiểm tra tay và sai số tự động được tính riêng. Khung đứt nét ở bản đồ bên cạnh giúp so cùng vị trí.</p>'+
    '<button class="outline wide" id="saveOne">'+icon('download')+' GeoJSON của tờ</button><a class="text" target="_blank" rel="noopener" href="'+annotation(r)+'">9 điểm khống chế · Allmaps</a>';
  $('scan').prepend(Atlas.imageFor(r,220,Math.round(220*r.h/r.w)));
  $('scan').onclick=()=>scanModal(r);
  $('back').onclick=closeSheet;$('dismiss').onclick=()=>{closeSheet();panel(false)};
  $('center').onclick=()=>{panel(false);fit(r.geo.polygon.map(([x,y])=>[y,x]),false)};
  if(r.misplaced)$('misplaced').onclick=()=>{panel(false);fit([...r.geo.polygon,...r.misplaced.box].map(([x,y])=>[y,x]),false)};
  $('saveOne').onclick=()=>download([r],'geojson');
  $('detail').querySelectorAll('[data-id]').forEach(b=>b.onclick=()=>showSheet(byPrefix(b.dataset.id),false));
  $('panel').scrollTop=0;history.replaceState(null,'','#to='+r.id);
  if(zoom)fit(r.geo.polygon.map(([x,y])=>[y,x]),false);
  Atlas.draw()
}
function useWater(){
  if(state.water)Atlas.loadWater().catch(()=>{state.water=false;controls();toast('Không tải được dữ liệu thủy hệ.')})
}
function story(key){
  if($('dialog').open)$('dialog').close();
  reset();state.water=key!=='kh';state.labels=false;controls();useWater();panel(false);
  if(key==='kh'){
    if(mobile.matches)layout('2');
    const r=byPrefix(cases.kh[2]);showSheet(r,false);$('misplaced').click();
    if(!drawer.matches)panel(true);toast('Nét đỏ là ô mục lục, cách vị trí đúng 75 km.',4500)
  }else if(key==='hp'){
    if(!mobile.matches)layout('2');locate([20.77116,107.05023],13.6);toast('Bật, tắt hiệu chỉnh tọa độ để so với đường hồng.',5500)
  }else if(key==='dn'){
    locate([11.8486,107.803],11.6);toast('Sông Đồng Nai · Đường hồng là thủy hệ hiện nay.',4500)
  }else locate([14.283,108.51],11);
}
function searchText(r){
  let n=Geo.norm(r.name);
  for(const [from,to] of [['tourane','danang'],['saigon','tphochiminh tphcm hcmc'],['hautdonnai','dongnai'],['haiphong','haiphong'],['capstjacques','vungtau'],['vientiane','viengchan']])if(n.includes(from))n+=' '+to;
  return n+' '+Geo.norm(r.id)
}
function search(){
  const q=Geo.norm($('query').value),box=$('hits');box.hidden=!q;
  if(!q)return;
  const p=Atlas.places.filter(v=>Geo.norm(v[0]).includes(q)).slice(0,4);
  const found=all.filter(r=>searchText(r).includes(q)).sort((a,b)=>Geo.norm(a.name).indexOf(q)-Geo.norm(b.name).indexOf(q)||a.ed-b.ed);
  box.innerHTML=p.map((v,i)=>'<button data-place="'+i+'">'+esc(v[0])+'<small>Địa danh</small></button>').join('')+
    found.slice(0,25).map(r=>'<button data-id="'+r.id+'">'+esc(r.name)+'<small>Ấn bản '+(r.ed===1?'I':'II')+'</small></button>').join('')+
    (found.length>25?'<button id="more">Xem cả '+found.length+' kết quả</button>':'');
  if(!box.innerHTML)box.innerHTML='<p>Không tìm thấy địa danh hoặc tờ phù hợp.</p>';
  box.querySelectorAll('button').forEach(b=>b.onclick=()=>{
    if(b.dataset.id)showSheet(byPrefix(b.dataset.id));
    else if(b.id==='more'){catalogue($('query').value,true);clearSearch()}
    else{const v=p[b.dataset.place];clearSearch();closeSheet();state.pin=v;panel(false);locate([v[2],v[1]],9.5)}
  });
}
function modal(title,html,large=false){
  $('modalTitle').textContent=title;$('dialog').className=large?'large':'';
  $('content').innerHTML=html;$('content').scrollTop=0;
  if(!$('dialog').open)$('dialog').showModal();
}
const options=(items,picked='')=>Object.entries(items).map(([v,t])=>'<option value="'+esc(v)+'" '+(v===picked?'selected':'')+'>'+esc(t)+'</option>').join('');
function filterDialog(){
  const choices={
    ed:['Ấn bản',{'1':'I · 1900–1947','2':'II · 1947–1959'}],
    edge:['Kiểu mép',edge],placement:['Cách đặt tờ',legend.scan],method:['Cách đo',methods],
    band:['Sai số sau hiệu chỉnh',legend.error],kind:['Nguồn vẽ',sources],
    special:['Đặc điểm',{misplaced:'Sai ô mục lục',open:'Hở một cạnh',early:'Có không ảnh 1945–1950',draft:'Hồ sơ VMA còn ở bản nháp'}]
  };
  modal('Bộ lọc chi tiết','<form id="filterForm">'+Object.entries(choices).map(([k,[t,values]])=>'<label class="select">'+t+'<select name="'+k+'"><option value="">Tất cả</option>'+options(values,state.filters[k])+'</select></label>').join('')+
    '<p class="note">Bộ lọc áp dụng cùng các nhóm đang bật trong chú giải.</p><div class="row"><button type="button" class="outline" id="wipe">Xóa bộ lọc</button><button class="primary" id="apply">Áp dụng</button></div></form>');
  const form=$('filterForm'),read=()=>Object.fromEntries(new FormData(form));
  const count=()=>$('apply').textContent='Hiện '+all.filter(r=>passes(r,read())&&!state.excluded.has(group(r))).length+' tờ';
  count();form.onchange=count;
  $('wipe').onclick=()=>{state.filters={};state.excluded.clear();update();$('dialog').close()};
  form.onsubmit=e=>{
    e.preventDefault();state.filters=read();update();$('dialog').close();panel(false);
    if(state.rows.length&&$('maps').dataset.layout!=='both'&&!state.rows.some(r=>Atlas.side(state,r)===+$('maps').dataset.layout))layout(String(Atlas.side(state,state.rows[0])));
    if(state.rows.length)fit(state.rows.flatMap(r=>r.geo.polygon.map(([x,y])=>[y,x])),false);
    else toast('Không có tờ phù hợp. Hãy xóa bớt điều kiện lọc.');
  };
}
function catalogue(q='',full=false){
  const base=full?all:state.rows;
  modal('Danh mục bản đồ','<div class="catalogtop"><input class="box" type="search" aria-label="Tìm trong danh mục" id="cq" placeholder="Tìm tên tờ, mã hồ sơ…" value="'+esc(q)+'"><select aria-label="Ấn bản" id="ce"><option value="">Cả hai ấn bản</option><option value="1">Ấn bản I</option><option value="2">Ấn bản II</option></select><select aria-label="Sắp xếp" id="sort"><option value="az">Tên từ A đến Z</option><option value="down">Sai số giảm dần</option><option value="up">Sai số tăng dần</option></select></div><div class="table"><table><thead><tr><th>Tên tờ</th><th>Ấn bản</th><th>Kiểu mép</th><th>Đặt tờ</th><th>Phép đo</th><th>Sai số</th></tr></thead><tbody id="records"></tbody></table></div><div class="row"><span id="found" class="note"></span><button class="outline" id="saveList">'+icon('download')+' CSV</button></div>',true);
  const list=()=>{
    const q=Geo.norm($('cq').value),ed=$('ce').value,order=$('sort').value;
    const filtered=base.filter(r=>(!ed||r.ed===+ed)&&searchText(r).includes(q)).sort((a,b)=>{
      if(order!=='az'&&(a.error!==null||b.error!==null)){
        if(a.error===null)return 1;if(b.error===null)return -1;
        return (a.error-b.error)*(order==='up'?1:-1)
      }
      return a.name.localeCompare(b.name,'vi')||a.ed-b.ed
    });
    $('records').innerHTML=filtered.map(r=>'<tr><td><button data-id="'+r.id+'">'+esc(r.name)+'</button></td><td>'+edition(r)+'</td><td>'+edge[r.edge]+'</td><td>'+(r.manual?'Có hỗ trợ':'Tự động')+'</td><td>'+methods[r.method]+'</td><td>'+meters(r.error)+'</td></tr>').join('')||'<tr><td colspan="6">Không có kết quả.</td></tr>';
    $('records').parentElement.parentElement.scrollTop=0;
    $('found').textContent=filtered.length+' / '+base.length+' tờ'+(base.length<579?' theo bộ lọc bản đồ':'');
    $('saveList').disabled=!filtered.length;$('saveList').onclick=()=>download(filtered,'csv')
  };
  $('records').onclick=e=>{const b=e.target.closest('[data-id]');if(b){$('dialog').close();showSheet(byPrefix(b.dataset.id))}};
  $('cq').oninput=$('ce').onchange=$('sort').onchange=list;list();$('cq').focus()
}
function download(rows,format){
  const props=rows.map(r=>({
    id:r.id,name:r.name,edition:r.ed,period:r.ed===1?'1900-1947':'1947-1959',edge:r.edge,layout:r.layout,
    placement:r.manual?'assisted':'automatic',measurement:r.method,error_m:r.error,before_m:r.before,
    check_point_error_m:r.check,error_band:r.band,mean_east_m:r.vector?.[0]??null,mean_north_m:r.vector?.[1]??null,
    misfiled_km:r.misplaced?.km??null,source_kind:r.kind,photograph_dates:r.photos,archive_status:r.status,
    center_lon:r.g[4][2],center_lat:r.g[4][3],annotation:annotation(r),credit:'Lê Quang Tuệ / Vietnam Map Archive · CC BY 4.0 · DOI 10.5281/zenodo.25566719'
  }));
  if(!props.length)return;
  let data;
  if(format==='csv'){
    const safe=v=>'"'+String(v??'').replace(/"/g,'""').replace(/^[=+@]/,"'$&")+'"';
    data='\uFEFF'+[Object.keys(props[0]).join(','),...props.map(p=>Object.values(p).map(safe).join(','))].join('\r\n')
  }else data=JSON.stringify({type:'FeatureCollection',features:rows.map((r,i)=>{
    let ring=r.geo.polygon.map(p=>p.map(v=>+v.toFixed(7)));
    if(ring.reduce((a,[x,y],j)=>{const b=ring[(j+1)%ring.length];return a+x*b[1]-y*b[0]},0)<0)ring.reverse();
    ring.push(ring[0]);
    return {type:'Feature',id:r.id,properties:props[i],geometry:{type:'Polygon',coordinates:[ring]}}
  })});
  const url=URL.createObjectURL(new Blob([data],{type:format==='csv'?'text/csv;charset=utf-8':'application/geo+json'}));
  const a=document.createElement('a');a.href=url;a.download='Dong-Duong-'+(rows.length===1?rows[0].id:rows.length+'-to')+'.'+format;a.click();setTimeout(()=>URL.revokeObjectURL(url),5000)
}
function exportDialog(){
  modal('Xuất dữ liệu','<p><b>'+state.rows.length+' / 579 tờ</b> theo bộ lọc, gồm cả các tờ ngoài vùng nhìn.</p><p>GeoJSON chứa đường bao theo hệ WGS 84 đã hiệu chỉnh. CSV chứa tọa độ tâm khung và số liệu đo. Ô trống biểu thị thiếu kết quả.</p><button class="primary wide" id="geojson">'+icon('download')+' Tải GeoJSON</button><button class="outline wide" id="csv">'+icon('download')+' Tải CSV</button><p class="note">Dữ liệu của Lê Quang Tuệ, Vietnam Map Archive · CC BY 4.0. Không kèm ảnh quét.</p>');
  for(const f of ['geojson','csv']){$(f).disabled=!state.rows.length;$(f).onclick=()=>download(state.rows,f)}
}
function scanModal(r){
  modal(r.name+' · Ấn bản '+(r.ed===1?'I':'II'),'<div id="scanMap"></div><div class="row"><small id="scanNote">Bản quét IGN / Nakala · CC BY 4.0 · '+r.w+' × '+r.h+' px</small><a href="'+Atlas.iiif(r)+'/full/800,/0/default.jpg" target="_blank" rel="noopener" class="btn outline">Mở ảnh</a></div>',true);
  const map=scanViewer=L.map('scanMap',{crs:L.CRS.Simple,attributionControl:false,minZoom:-6,maxZoom:2,zoomSnap:.25,zoomAnimation:false});
  const bounds=[[-r.h,0],[0,r.w]];
  map.fitBounds(bounds);map.setMaxBounds(L.latLngBounds(bounds).pad(.25));
  const thumb=Atlas.imageFor(r,200,Math.round(200*r.h/r.w)).toDataURL();
  L.imageOverlay(thumb,bounds).addTo(map);
  L.imageOverlay(Atlas.iiif(r)+'/full/800,/0/default.jpg',bounds).addTo(map);
  const tiles=L.GridLayer.extend({createTile(coords,done){
    const img=new Image(),f=2**(-coords.z),x=coords.x*256*f,y=coords.y*256*f,dx=Math.min(256*f,r.w-x),dy=Math.min(256*f,r.h-y);
    const node=document.createElement('div');img.style.cssText='display:block;width:'+dx/f+'px;height:'+dy/f+'px';node.append(img);
    img.onload=()=>done(null,node);
    img.onerror=()=>{img.remove();if(scanViewer===map)$('scanNote').textContent='Một số ô ảnh chi tiết chưa tải được. Ảnh tổng quan vẫn khả dụng.';done(null,node)};
    img.src=Atlas.iiif(r)+'/'+[x,y,dx,dy].join(',')+'/'+[Math.ceil(dx/f),Math.ceil(dy/f)].join(',')+'/0/default.jpg';return node
  }});
  map.createPane('scanTiles').style.zIndex=420;
  new tiles({pane:'scanTiles',maxNativeZoom:0,minNativeZoom:-5,bounds,noWrap:true,keepBuffer:1,updateWhenIdle:true}).addTo(map)
}
const studies=[
 ['Hai ấn bản','579 tờ ghép thành bản đồ Đông Dương','Ấn bản I có 219 tờ, ấn bản II có 360 tờ. Phần lớn mỗi tờ phủ 37,5 × 50 km. Viền xanh đánh dấu 533 tờ đặt tự động. Viền cam đánh dấu 46 tờ có người hỗ trợ.','Chọn một tờ để xem hồ sơ. Nút mắt xích ở giữa giữ hai khung nhìn cùng tâm và cùng tỷ lệ.'],
 ['Ba loại sai số','Khớp khung vẫn có thể lệch thực địa','Một tờ có thể bị xếp nhầm ô, cả hệ lưới có thể lệch gốc, hoặc nét vẽ bên trong khung có thể sai. Năm 1931, Sở Địa dư Đông Dương ghi nhận kinh độ Hà Nội cần dịch về đông khoảng 400 m nhưng giữ số cũ.','Trên 472 tờ đo tự động, trung vị giảm từ 514 m xuống 112 m sau khi dịch 505 m về đông và 13 m về nam. Tại Haut-Donnaï, nét sông Đồng Nai năm 1911 lệch về nam 3–6 km, rõ hơn khi đối chiếu bản năm 1953.','dn','So sánh sông Đồng Nai'],
 ['Các kiểu mép','Tìm đúng bốn góc bản đồ','Có 235 tờ mép đơn, 339 tờ mép đôi và 5 tờ khác thường. Với mép đôi cần nhận đúng đường trong cùng. 195 tờ hở một cạnh là một đặc điểm có thể trùng với kiểu mép.','Một điểm ảnh ứng với khoảng 8,5 m trên thực địa. Độ lệch điển hình so với góc chấm tay là 9 m. Khung đỏ trên hình chỉ vị trí phóng chi tiết.'],
 ['Địa tham chiếu','Tách việc đặt tờ khỏi đo sai số','Ba bước gồm đọc góc và tọa độ lề, xác nhận ô lưới, rồi khớp tờ vào ô. Khi bước đầu hoặc bước thứ hai thất bại, người vận hành bổ sung chứng cứ và áp dụng cùng quy tắc.','Sông ngòi và địa hình được đối chiếu với dữ liệu hiện đại theo ô 12 km. Sau khi dịch toàn bộ loạt bản đồ, phần còn lại phản ánh sai số riêng của từng tờ.','hp','Kiểm tra tại Hải Phòng'],
 ['Ô mục lục sai','Khong (W) cách ô mục lục 75 km','Một ô được nhận khi có ít nhất hai nguồn độc lập xác nhận, không có nguồn phản bác và khung phù hợp. Tọa độ ở lề và nét tiếp nối tại mép chỉ ra ô đúng nằm về phía đông ô ghi trong mục lục.','Trong 17 mục sai, 7 tờ được đặt tự động và 10 tờ cần người hỗ trợ. Không tờ nào nhận ô sai của mục lục. Riêng Muong Hun Xieng Hung (W) lệch khoảng 1.340 km.','kh','Xem hai ô của Khong (W)'],
 ['Thử nghiệm','Thử với 14 ô sai cho mỗi tờ','Trên 533 tờ được đặt tự động, sửa mục lục khiến 0 tờ nhận nhầm. Khi sửa tọa độ in, 11 tờ (2,1%) chấp nhận ít nhất một ô sai. Đây là phép thử cố ý đưa dữ liệu sai vào.','Địa hình được kiểm tra riêng trên 424 tờ. Các điểm xác định bằng tay trên 395 tờ giúp đối chiếu phần sai số còn lại.'],
 ['Phân bố sai số','33 tờ còn lệch trên 600 m','Có 31 tờ đo tự động và 2 tờ đo tay vượt 600 m. Tại Campuchia và Nam Lào, 26 tờ mép đơn vượt ngưỡng đều sử dụng ít nhất một phần không ảnh Anh năm 1945–1950. Trong cùng vùng, 60 tờ đo tự động vẽ từ khảo sát thực địa đều nằm trong ngưỡng.','Dữ liệu cho thấy mối liên hệ. Ảnh hưởng của nguồn ảnh và đặc điểm vùng vẫn chưa được tách riêng.','far','Lọc 33 tờ trên bản đồ'],
 ['Luồng 579 tờ','Từ kiểu mép đến sai số thực địa','Độ dày mỗi dải tương ứng với số tờ. Có 472 tờ được đo tự động và 47 tờ được đo bằng tay. Trong 60 tờ chưa có kết quả, 37 tờ có điểm không thống nhất và 23 tờ thiếu điểm sử dụng được.','414 tờ lệch đến 200 m, 72 tờ trên 200 m đến 600 m và 33 tờ trên 600 m. Các ngưỡng được áp dụng với giá trị đo gốc trước khi làm tròn.']
];
function research(i=0){
  modal('Nghiên cứu địa tham chiếu','<div class="study"><nav aria-label="Chủ đề">'+studies.map((s,k)=>'<button data-topic="'+k+'">'+s[0]+'</button>').join('')+'</nav><article id="article"></article></div>',true);
  const show=k=>{
    const [t,title,p,q,c,label]=studies[k];
    $('content').querySelectorAll('[data-topic]').forEach(b=>b.classList.toggle('active',+b.dataset.topic===k));
    $('article').innerHTML='<h2>'+title+'</h2><p>'+p+'</p><p>'+q+'</p>'+(c?'<button class="outline" id="goto">'+icon('map')+label+'</button>':'')+
      '<figure><button id="fig" title="Phóng to hình"><img src="atlas/fig/'+(k+1)+'.webp" alt="'+t+'"></button><figcaption>Chọn hình để phóng to · Lê Quang Tuệ, Vietnam Map Archive · CC BY 4.0</figcaption></figure>';
    $('content').scrollTop=0;
    if(c)$('goto').onclick=()=>{if(c==='far'){$('dialog').close();reset();state.mode='error';state.by='edge';state.labels=false;state.filters={band:'far'};update();panel(false)}else story(c)};
    $('fig').onclick=()=>{
      const z=$('zoomFig'),im=z.querySelector('img');im.src=$('fig').firstElementChild.src;im.alt=title;im.classList.remove('native');z.showModal();z.scrollTop=z.scrollLeft=0;
    };
  };
  $('content').querySelectorAll('[data-topic]').forEach(b=>b.onclick=()=>show(+b.dataset.topic));show(i)
}
function about(){
  modal('Nguồn và phương pháp','<h3>Bản đồ Đông Dương 1:100.000</h3><p>Vị trí, kết quả đo và hình nghiên cứu của <b>Lê Quang Tuệ · Vietnam Map Archive</b>, phiên bản dữ liệu 1.0.0, ngày 23/12/2026. Bản thảo chưa qua phản biện.</p>'+
    '<p><a href="'+origin+'/blob/main/paper/preprint.pdf" target="_blank" rel="noopener">Đọc nghiên cứu và phụ lục</a> · <a href="https://doi.org/10.5281/zenodo.25566719" target="_blank" rel="noopener">Zenodo</a> · <a href="'+origin+'" target="_blank" rel="noopener">GitHub</a></p>'+
    '<p>Ảnh quét của IGN qua Nakala, phục vụ bởi <a href="https://maparchive.vn/" target="_blank" rel="noopener">Vietnam Map Archive</a>. Bản thu nhỏ được nén, cắt lề theo đường bao và ghép trên lưới Web Mercator. Dữ liệu và ảnh theo <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a>.</p>'+
    '<p>Địa hình, sông và biên giới nền lấy từ Natural Earth. Lớp đối chiếu màu hồng trích từ <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap contributors, ODbL</a>. Nghiên cứu dùng thêm Copernicus GLO-30.</p>'+
    '<p class="note">WebGIS dùng cho nghiên cứu lịch sử. Biên giới nền có tính khái quát. Dữ liệu lịch sử không đủ độ chính xác cho đo đạc địa chính hoặc xác định ranh giới pháp lý. Bản ghi lưu trữ gồm 556 tờ công khai và 23 tờ ở trạng thái nháp khi tổng hợp.</p>');
}
function wire(){
  $('homeNav').onclick=()=>{panel(false);closeSheet();fit()};
  $('studyNav').onclick=()=>research();$('catalogNav').onclick=()=>catalogue();$('about').onclick=about;$('export').onclick=exportDialog;
  $('filters').onclick=filterDialog;$('reset').onclick=reset;
  $('closeModal').onclick=()=>$('dialog').close();
  $('dialog').onclose=()=>{if(scanViewer){scanViewer.remove();scanViewer=null}$('content').replaceChildren()};
  $('zoomFig').querySelector('button').onclick=()=>$('zoomFig').close();
  $('zoomFig').querySelector('img').onclick=e=>e.target.classList.toggle('native');
  for(const d of document.querySelectorAll('dialog'))d.addEventListener('click',e=>{if(e.target===d){const b=d.getBoundingClientRect();if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)d.close()}});
  $('mode').onclick=e=>{
    const key=e.target.closest('[data-val]')?.dataset.val;if(!key||key===state.mode)return;
    state.mode=key;state.by=key==='error'?'edge':'edition';state.excluded.clear();update();
    if(!mobile.matches&&$('maps').dataset.layout!=='both')layout('both')
  };
  $('grouping').onclick=e=>{
    const by=e.target.closest('[data-by]')?.dataset.by;if(!by)return;
    state.by=by;update();
    if(!mobile.matches)layout('both')
  };
  $('legend').onchange=e=>{
    const {value,checked}=e.target;if(checked)state.excluded.delete(value);else state.excluded.add(value);
    update();$('legend').querySelector('[value="'+value+'"]').focus({preventScroll:true})
  };
  for(const k of ['shift','water','labels','grid'])$(k).onchange=()=>{
    state[k]=$(k).checked;if(k==='water')useWater();controls();Atlas.draw()
  };
  $('opacity').oninput=()=>{state.opacity=+$('opacity').value/100;controls();Atlas.draw()};
  for(const [k,[name,t,id]] of Object.entries(cases)){
    if(!id)continue;const r=byPrefix(id),button=document.createElement('button');
    button.className='case';button.dataset.case=k;button.innerHTML='<span>'+name+'<small>'+t+'</small></span>'+icon('target');
    button.prepend(Atlas.imageFor(r,92,88,true));$('caseList').append(button);
  }
  document.querySelectorAll('[data-case]').forEach(b=>b.onclick=()=>story(b.dataset.case));
  $('query').oninput=search;$('query').onfocus=search;
  $('query').onkeydown=e=>{if(e.key==='Enter')$('hits').querySelector('button')?.click();if(e.key==='Escape')clearSearch()};
  document.addEventListener('pointerdown',e=>{if(!e.target.closest('.search'))$('hits').hidden=true});
  document.addEventListener('keydown',e=>{
    if(document.querySelector('dialog[open]')||e.target.tagName==='INPUT'||e.metaKey||e.ctrlKey)return;
    if(e.key==='/'){e.preventDefault();panel(true);closeSheet();$('query').focus()}
    if(e.key==='Escape'){closeSheet();panel(false)}
  });
  $('showPanel').onclick=()=>{closeSheet();panel(true)};
  $('hidePanel').onclick=$('shade').onclick=()=>panel(false);
  $('sync').onclick=()=>{
    state.sync=!state.sync;controls();if(state.sync)move(maps.find(v=>v.map===Atlas.activeMap()));
    toast(state.sync?'Đã đồng bộ vị trí và tỷ lệ':'Có thể di chuyển từng bản đồ độc lập')
  };
  $('fit').onclick=()=>{state.pin=null;fit()};
  $('plus').onclick=()=>Atlas.activeMap().zoomIn(.75,{animate:false});
  $('minus').onclick=()=>Atlas.activeMap().zoomOut(.75,{animate:false});
  $('focus').onclick=()=>{document.body.classList.toggle('full');resize()};
  for(const i of ['1','2'])$('badge'+i).onclick=()=>layout($('maps').dataset.layout===i?'both':i);
  $('split').onclick=()=>layout('both');
  document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>layout(b.dataset.mode));
  mobile.onchange=()=>layout(mobile.matches?String(state.selected?Atlas.side(state,state.selected):2):'both');
  drawer.onchange=()=>{document.body.classList.remove('full');panel(false);resize()};
  window.addEventListener('resize',resize);
}
async function start(){
  all=await Atlas.initialize();state.rows=all;
  $('maps').dataset.layout=mobile.matches?'2':'both';
  for(let i=1;i<=2;i++)Atlas.createView('map'+i,i,state,{move,select,hover});
  let lastWarning=0;
  Atlas.data.offline=()=>{if(Date.now()-lastWarning>30000){lastWarning=Date.now();toast('Một số ảnh chi tiết chưa tải được. Đang giữ ảnh tổng quan.',3500)}};
  wire();controls();update();fit();if($('query').value)search();
  $('mobile-switch').lastElementChild.classList.add('active');
  $('status').hidden=true;
  const r=all.find(x=>'#to='+x.id===location.hash);
  if(r)showSheet(r);
  document.fonts.ready.then(Atlas.draw)
}
start().catch(e=>{console.error(e);$('status').textContent='Không mở được dữ liệu. Hãy tải lại trang qua máy chủ web.'});
