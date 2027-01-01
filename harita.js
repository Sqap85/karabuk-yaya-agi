'use strict';
const $ = id => document.getElementById(id);
const data = window.CBS;
const mobile = matchMedia('(max-width:760px)').matches;

const map = L.map('map', {
   fadeAnimation:false, zoomSnap: .25, minZoom: 14.25, maxZoom: 20, maxBounds:[[41.18,32.59],[41.222,32.65]],
  attributionControl: false, preferCanvas:true
}).setView([41.204,32.619],16);
L.control.attribution({prefix:false}).addAttribution(
  '<a href="https://www.openstreetmap.org/copyright">© OpenStreetMap katkıcıları · ODbL</a> | Leaflet'
).addTo(map);
L.control.scale({imperial:false}).addTo(map);
function pane(name,z){
  map.createPane(name).style.zIndex=z;
}
pane('buffer',310);pane('streets',320);pane('trees',330);pane('paths',340);
pane('route',410);pane('proposal',420);
function layer(id,group){
  group.addTo(map);
  $(id).onchange=()=>$(id).checked ? group.addTo(map) : group.remove();
}
const fmt = v => v.toLocaleString('tr-TR',{maximumFractionDigits:1});
const lines = data.yollar;
const normal = f=>!f.properties.yaya;
const wide = f=>['primary','secondary','trunk'].includes(f.properties.sinif);
for(const outline of [true,false]){
  L.geoJSON(lines,{pane:'streets',filter:normal,interactive:false,
    style:f=>({color:outline?'#d3d9d2':'#fffefa',weight:(wide(f)?7:4)+(outline?2:0)})}).addTo(map);
}
layer('parks',L.geoJSON(data.parklar,{pane:'trees',
  style:{color:'#5da267',weight:1.4,fillColor:'#8acc91',fillOpacity:.86},
  onEachFeature:(f,l)=>{
    const p=document.createElement('b');
    p.textContent=f.properties.ad+' · '+fmt(f.properties.alan_m2)+' m²';
    l.bindPopup(p);
  }
}));
layer('walk',L.geoJSON(lines,{pane:'paths',filter:f=>f.properties.yaya && f.properties.aday,
  style:{color:'#488bab',dashArray:'4 5',weight:2.6},interactive:false}));
pane('buildings',315);
layer('build',L.geoJSON(data.engeller,{pane:'buildings',interactive:false,
  style:f=>({color:f.properties.sinif==='building'?'#d1d9d0':'#a18d81',weight:1,fillOpacity:.65})}));
const routes=data.rotalar.features, sections=data.kesimler.features;
const byCode=c=>sections.find(f=>f.properties.kod===c);
const info={
  P1:['Onur Park çıkışı','Park yolunun ucunu Nilüfer Sokak’a bağla. Geçiş zaten varsa haritayı düzelt. Yoksa kot ve mülkiyeti incele.'],
  Y1:['Fatih ve Çağlayan','Kaldırım sürekliliğini ölç. Uygun genişlikte ağaç şeridi, gölgeli oturma yerleri ve kavşakta yaya geçidi değerlendir.'],
  P2:['Anneler Parkı geçişi','Çağlayan Sokak’tan parka giriş ve güneyde yaya yoluna çıkış öner. Mevcut ağaçları ve oyun alanlarını yerinde kontrol et.'],
  Y2:['Göktürkler ve Necatibey','Parktan çıkınca yaya yolunun kesilmemesi için kaldırım, gölge ve aydınlatma öner.'],
  E:['Merdiven ve kot farkı','Burada merdiven kaydı var. Eğim ölçümü ve basamaksız alternatif gerekli. Hat engelsiz kabul edilemez.'],
  Y3:['Meydan yaklaşımı','Yol ayrımına kadar gölge, dinlenme noktası ve çarşı ile otogarı gösteren yönlendirme öner.'],
  P3:['Millet Bahçesi kolu','Batıdan girip otogar çevresine çıkacak bir yürüyüş hattı öner. Güncel park projesi ve gerçek kapılarla karşılaştır.']
};
const color={gecis:'#c45617',kontrol:'#a23063',yesillendirme:'#087651',mevcut:'#23669a'};
const group=L.layerGroup().addTo(map);
let proposed=true, target='all';
const chosen=f=>target==='all'||f.properties.hedef===target;
const labels={carsi:'Çarşı',otogar:'Otogar çevresi'};
function viewAll(){
  map.closePopup();
  map.fitBounds(L.geoJSON(routes.filter(chosen)).getBounds(),{
    paddingTopLeft:[mobile?45:90,mobile?65:80],paddingBottomRight:[mobile?72:90,mobile?105:95],animate:false});
}
function zoomPart(c){
  if(!proposed){proposed=true;draw()}
  const line=L.geoJSON(byCode(c));
  if(mobile)$('map').scrollIntoView({block:'start'});
  map.fitBounds(line.getBounds(),{padding:[40,95],maxZoom:19,animate:false});
  L.popup({maxWidth:245}).setLatLng(line.getBounds().getCenter())
    .setContent('<b>'+c+' · '+info[c][0]+'</b><br>'+info[c][1]).openOn(map);
}
function tag(ll,name,side,col,code){
  const marker=L.circleMarker(ll,{pane:'proposal',radius:5,weight:2,color:'white',fillColor:col,fillOpacity:1})
    .addTo(group).bindTooltip(name,{permanent:true,direction:side,offset:[0,0]});
  if(code)marker.on('click',()=>zoomPart(code));
}
function draw(){
  group.clearLayers();map.closePopup();
  $('mevcut').setAttribute('aria-pressed',String(!proposed));
  $('plan').setAttribute('aria-pressed',String(proposed));
  $('compare').disabled=!proposed;
  for(const b of document.querySelectorAll('#focus button')){
    b.setAttribute('aria-pressed',String(b.dataset.route===target));
  }
  const selected=routes.filter(f=>chosen(f)&&f.properties.tur===(proposed?'plan':'mevcut'));
  const codes=new Set(selected.flatMap(f=>f.properties.kesimler.split(',')));
  if(!proposed||$('compare').checked){
    for(const f of routes.filter(f=>chosen(f)&&f.properties.tur==='mevcut')){
      L.geoJSON(f,{pane:'route',style:{weight:proposed?3:5,color:'#4757ac',dashArray:proposed?'6 5':null}})
        .bindTooltip(labels[f.properties.hedef]+' · en kısa yol').addTo(group);
    }
  }
  if(proposed){
    for(const f of sections.filter(f=>codes.has(f.properties.kod))){
      const p=f.properties,c=p.kod;
      const wide=p.tur==='yesillendirme';
      L.geoJSON(f,{pane:'route',interactive:false,style:{weight:wide?14:8,color:wide?'#a4d887':'white',opacity:.9}}).addTo(group);
      const l=L.geoJSON(f,{pane:'route',style:{color:color[p.tur],weight:5,dashArray:p.tur==='gecis'?'6 5':null}})
        .bindTooltip(p.ad+' · '+fmt(p.uzunluk_m)+' m').addTo(group);
      if(info[c])l.on('click',()=>zoomPart(c));
    }
    for(const [c,title,side] of [['P1','Onur Park','left'],['P2','Anneler Parkı','left'],['E','Merdiven','left'],['P3','Millet Bahçesi','top']]){
      if(codes.has(c))tag(L.geoJSON(byCode(c)).getBounds().getCenter(),title,side,color[byCode(c).properties.tur],c);
    }
  }
  for(const f of selected){
    const coords=f.geometry.coordinates;
    tag(L.GeoJSON.coordsToLatLng(coords.at(-1)),mobile&&f.properties.hedef==='otogar'?'Otogar':labels[f.properties.hedef],'bottom','#133e35');
  }
  tag(L.GeoJSON.coordsToLatLng(selected[0].geometry.coordinates[0]),'Hastane çevresi','top','#133e35');
  $('stats').innerHTML=selected.map(({properties:r})=>
    '<div><b>'+labels[r.hedef]+'</b><strong>'+fmt(r.uzunluk_m)+' m</strong><span>Park içi '+fmt(r.park_m)+' m'+
    (proposed?' · Ek '+fmt(r.fark_m)+' m':' · Mevcut en kısa yol')+'</span></div>').join('');
  $('result').textContent=proposed?'1,30 km sokakta yeşillendirme önerisi. Bu kesimler iki hattın ortak bölümüdür.':
    'Mevcut ağdaki iki en kısa yol da seçilen parkların içinden geçmiyor.';
  $('parts').replaceChildren();
  for(const [c,[title]] of Object.entries(info)){
    if(c==='P3'&&target==='carsi')continue;
    const btn=document.createElement('button');
    btn.innerHTML='<b>'+c+'</b>'+title+'<span>'+fmt(byCode(c).properties.uzunluk_m)+' m ↗</span>';
    btn.style.setProperty('--accent',color[byCode(c).properties.tur]);
    btn.onclick=()=>zoomPart(c);$('parts').append(btn);
  }
  $('legend').innerHTML=(proposed?[
    ['#23669a','Bağlantı'],['#087651','Yeşillendirme'],['#c45617','Yeni geçiş'],['#a23063','Kot farkı'],
    ...($('compare').checked?[['#4757ac','En kısa']]:[])]
    :[['#4757ac','Mevcut en kısa yollar']]).map(([c,t])=>'<span><i style="border-color:'+c+'"></i>'+t+'</span>').join('');
}
for(const b of document.querySelectorAll('#focus button'))b.onclick=()=>{target=b.dataset.route;draw();viewAll()};
$('mevcut').onclick=()=>{proposed=false;draw();viewAll()};
$('plan').onclick=()=>{proposed=true;draw();viewAll()};
$('fit').onclick=()=>{target='all';draw();viewAll()};
$('compare').onchange=draw;
$('info').onclick=()=>$('modal').showModal();
draw();viewAll();
