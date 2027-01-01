'use strict';
const $ = id => document.getElementById(id);
const data = window.CBS;
const mobile = matchMedia('(max-width:760px)').matches;
if (mobile) $('layers').open = false;
const map = L.map('map', {
  zoomSnap: .25, minZoom: 14, maxZoom: 20, maxBounds:[[41.18,32.59],[41.222,32.65]],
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
layer('zone',L.geoJSON(data.tampon,{pane:'buffer',interactive:false,
  style:{fillOpacity:.54,fillColor:'#c1e6bc',color:'#79ae77',weight:1,dashArray:'3 4'}}));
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
const modes={kisa:['En kısa rota','#305fc5'],yesil:['Yeşil rota','#087450'],oneri:['P1 senaryosu','#a64a17']};
const route=L.layerGroup().addTo(map);
let mode='yesil', closeup=false;
const options=()=>rows.filter(f=>f.properties.hedef===$('target').value);
function fit(){
  map.closePopup();
  closeup=false;
  map.fitBounds(L.geoJSON(options()).getBounds(),{paddingTopLeft:[45,78],paddingBottomRight:[65,mobile?104:82],animate:false});
}
function draw(){
  route.clearLayers();
  $('cards').replaceChildren();
  const choices=options();
  const base=choices[0].properties;
  for (const f of choices){
    const r=f.properties;
    const [title,color]=modes[r.tur];
    const btn=document.createElement('button');
    btn.className='card';btn.style.setProperty('--c',color);
    btn.setAttribute('aria-pressed',String(mode===r.tur));
    btn.innerHTML='<b>'+title+'</b><strong>'+fmt(r.uzunluk_m)+' m</strong><span>Parka en çok 50 m &nbsp; %'+fmt(r.oran)+' · '+fmt(r.yakin_m)+' m</span>';
    btn.onclick=()=>{
      mode=r.tur;
      if(closeup) fit();
      draw();
      $('cards').querySelector('[aria-pressed=true]').focus({preventScroll:true});
      if(mobile) $('map').scrollIntoView({block:'start'});
    };
    $('cards').append(btn);
    if(mode!==r.tur) continue;
    const opt={pane:'route',interactive:false};
    L.geoJSON(f,{...opt,style:{color:'white',weight:9}}).addTo(route);
    L.geoJSON(f,{...opt,style:{color,weight:5.6}}).addTo(route);
    const coords=f.geometry.coordinates;
    for(const [i,name] of [[0,'Onur Park'],[-1,r.hedef==='anneler'?'Anneler Parkı':'Millet Bahçesi']]){
      L.circleMarker(L.GeoJSON.coordsToLatLng(coords.at(i)),{pane:'route',radius:7,weight:3,
        color:'white',fillOpacity:1,fillColor:color,interactive:false}).addTo(route)
        .bindTooltip(name,{permanent:true,direction:i===0?'top':'bottom',offset:[0,i===0?-9:9]});
    }
    $('result').textContent=mode==='kisa'?'Mevcut ağda mesafeyi en aza indiren rota. Sokaklarda kaldırım bilgisi eksik olabilir.':
      mode==='yesil'?'En kısa rotadan '+fmt(r.fark_m)+' m uzun. Park yakınında '+fmt(r.yakin_m-base.yakin_m)+' m daha fazla yol var.':
      'P1 eklenirse en kısa rota '+fmt(-r.fark_m)+' m kısalıyor. Bu bağlantı varsayımsaldır.';
  }
}
$('gap').textContent='Park yolunun ucu ile sokak arası '+fmt(gap.uzunluk_m)+' m. Mevcut ağda iki nokta arası '+fmt(gap.ag_m)+' m. Geçiş yerinde kontrol edilmeli.';
$('target').onchange=()=>{fit();draw()};
$('fit').onclick=()=>{fit();draw()};
$('zoom').onclick=()=>{
  $('proposal').checked=true;proposal.addTo(map);
  if(mobile) $('map').scrollIntoView({block:'start'});
  mode='oneri';draw();closeup=true;
  map.setView(proposal.getBounds().getCenter(),20,{animate:false});
  proposal.bindPopup('P1 · '+fmt(gap.uzunluk_m)+' m<br>Öneri, saha kontrolü gerekli.').openPopup();
};
$('source').textContent='Veri tarihi '+data.tarih.split('-').reverse().join('.')+' · © OpenStreetMap katkıcıları. Altlık, seçilen yol ve park kayıtlarından oluşturuldu.';
$('info').onclick=()=>$('modal').showModal();
map.on('zoomstart',()=>map.closePopup());
fit();draw();labelRoads();
