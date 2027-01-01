'use strict';
const $ = id => document.getElementById(id);
const data = window.CBS;
const mobile = matchMedia('(max-width:760px)').matches;
if (mobile) $('layers').open = false;
const map = L.map('map', {
  zoomSnap: .25, minZoom: 14, maxZoom: 20, maxBounds:[[41.18,32.59],[41.222,32.68]],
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
const roadLabels=L.layerGroup().addTo(map);
function labelRoads(){
  roadLabels.clearLayers();
  const seen=new Set();
  const used=[];
  for(const f of lines.features){
    const name=f.properties.ad;
    if(!name||seen.has(name)||name.length>26)continue;
    const pts=f.geometry.coordinates.map(([x,y])=>map.latLngToContainerPoint([y,x]));
    const mid=pts[Math.floor(pts.length/2)], size=map.getSize();
    if(pts[0].distanceTo(pts.at(-1))<100||mid.x<68||mid.x>size.x-68||mid.y<60||mid.y>size.y-50)continue;
    if(used.some(p=>Math.abs(p.x-mid.x)<150&&Math.abs(p.y-mid.y)<68))continue;
    if(data.odaklar.features.some(o=>map.latLngToContainerPoint(L.GeoJSON.coordsToLatLng(o.geometry.coordinates)).distanceTo(mid)<125))continue;
    const span=document.createElement('span');span.textContent=name;
    L.tooltip({permanent:true,direction:'center',className:'road-label',pane:'markerPane'})
      .setLatLng(map.containerPointToLatLng(mid)).setContent(span).addTo(roadLabels);
    used.push(mid);seen.add(name);
  }
}
map.on('moveend',labelRoads);
const gap=data.oneri.features[0].properties;
const proposal=L.geoJSON(data.oneri,{pane:'proposal',style:{color:'#ba4814',weight:6,dashArray:'6 5'}});
layer('proposal',proposal);
const rows=data.rotalar.features;
const route=L.layerGroup().addTo(map);
const points=L.layerGroup();
pane('crossings',430);
layer('zone',points);
let mode='yesil';
const key=()=>$('target').value;
const campus=()=>key()==='kampus';
const options=()=>rows.filter(f=>f.properties.hedef===key());
const parts=()=>data.park_ici.features.filter(f=>f.properties.hedef===key());
const alt=()=>campus()?'yesil':'oneri';
const scrollMap=()=>{if(mobile)$('map').scrollIntoView({block:'start'})};
function fit(){
  map.closePopup();
  map.fitBounds(L.geoJSON(options()).getBounds(),{
    paddingTopLeft:[40,84],paddingBottomRight:[40,mobile?95:80],animate:false});
}
function draw(){
  route.clearLayers();points.clearLayers();
  $('cards').replaceChildren();
  for (const f of options()){
    const r=f.properties;
    const btn=document.createElement('button');
    btn.className='card';btn.style.setProperty('--c',r.tur==='kisa'?'#305fc5':'#087450');
    btn.setAttribute('aria-pressed',String(mode===r.tur));
    const title={kisa:'En kısa yol',yesil:'İki parkın içinden',oneri:'P1 ile park içinden'}[r.tur];
    btn.innerHTML='<b>'+title+'</b><strong>'+fmt(r.uzunluk_m)+' m</strong><span>Park içinde '+fmt(r.park_m)+' m &nbsp; · &nbsp; %'+fmt(r.oran)+'</span>';
    btn.onclick=()=>{
      mode=r.tur;fit();draw();
      $('cards').querySelector('[aria-pressed=true]').focus({preventScroll:true});
      scrollMap();
    };
    $('cards').append(btn);
    if(mode!==r.tur) continue;
    const opt={pane:'route',interactive:false};
    L.geoJSON(f,{...opt,style:{color:'white',weight:9}}).addTo(route);
    L.geoJSON(f,{...opt,style:{color:'#305fc5',weight:5}}).addTo(route);
    const coords=f.geometry.coordinates;
    for(const [i,name] of [[0,'A'],[-1,'B']]){
      L.circleMarker(L.GeoJSON.coordsToLatLng(coords.at(i)),{pane:'route',radius:6,weight:2,
        color:'white',fillOpacity:1,fillColor:'#15352f',interactive:false}).addTo(route)
        .bindTooltip(name,{permanent:true,direction:i===0?'top':'bottom',offset:[0,i===0?-9:9]});
    }
    for(const piece of parts()){
      if(piece.properties.tur!==mode)continue;
      L.geoJSON(piece,{pane:'route',style:{color:'#05623f',weight:7}})
        .bindTooltip(piece.properties.ad+' · '+fmt(piece.properties.metre)+' m').addTo(route);
    }
    for(const pt of data.gecisler.features){
      const p=pt.properties;
      if(p.hedef!==key()||p.tur!==mode)continue;
      L.circleMarker(L.GeoJSON.coordsToLatLng(pt.geometry.coordinates),{
        pane:'crossings',radius:4.5,weight:2,color:'#07563e',fillColor:'#fff',fillOpacity:1})
        .bindTooltip(p.ad+' · '+p.rol).addTo(points);
    }
    $('result').textContent=mode==='kisa'?'Bu güzergâh parkların dışında kalıyor. Diğer kartı seçerek park içinden geçen seçeneği görebilirsin.':
      (campus()?'':'Önerilen çıkış açılırsa ')+fmt(r.fark_m)+' m ek yürüyüşle '+fmt(r.park_m)+' m park içinde yürüyebilirsin.';
  }
}
function selectCase(){
  mode=alt();
  const ends=data.odaklar.features.filter(f=>f.properties.hedef===key());
  $('ends').textContent=ends.map(f=>f.properties.rol+' · '+f.properties.ad).join('  →  ');
  $('proposal').parentElement.style.display=$('p1legend').style.display=campus()?'none':'flex';
  $('zoom').hidden=campus();
  $('tag').textContent=campus()?'KAYITLI YAYA YOLLARI':'VARSAYIMSAL ÇIKIŞ  ·  P1';
  $('title').textContent=campus()?'Park geçişlerini incele':'Onur Park → Nilüfer Sokak';
  $('gap').textContent=campus()?'Koyu yeşil bölümler park sınırları içinde. Yakınlaşmak için bir park seç.':
    'Park yolunun sonunda sokağa '+fmt(gap.uzunluk_m)+' m bağlantı öneriliyor. Bu geçişin varlığı yerinde kontrol edilmeli.';
  $('parts').replaceChildren();
  for(const piece of parts()){
    const btn=document.createElement('button');
    btn.textContent=piece.properties.ad+'  ·  '+fmt(piece.properties.metre)+' m  ↗';
    btn.onclick=()=>{
      mode=alt();draw();scrollMap();map.closePopup();
      const park=data.parklar.features.find(f=>f.properties.osm_id===piece.properties.park_id);
      map.fitBounds(L.geoJSON(park).getBounds(),{padding:[52,78],animate:false});
    };
    $('parts').append(btn);
  }
  fit();draw();
}
$('target').onchange=()=>{selectCase();scrollMap()};
$('fit').onclick=fit;
$('zoom').onclick=()=>{
  $('proposal').checked=true;proposal.addTo(map);scrollMap();
  mode='oneri';draw();
  map.setView(proposal.getBounds().getCenter(),20,{animate:false});
  proposal.bindPopup('P1 · '+fmt(gap.uzunluk_m)+' m<br>Öneri, saha kontrolü gerekli.').openPopup();
};
$('source').textContent='Veri tarihi '+data.tarih.split('-').reverse().join('.')+' · © OpenStreetMap katkıcıları.';
$('info').onclick=()=>$('modal').showModal();
map.on('zoomstart',()=>map.closePopup());
selectCase();labelRoads();
