"""Haritalı A4 raporu üretir. Ek paketler: matplotlib ve reportlab."""
import json
from pathlib import Path
from matplotlib import get_data_path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as C
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from pyproj import Transformer
from shapely.geometry import shape, box
from shapely import transform

ROOT=Path(__file__).resolve().parents[1]
for f,suf in [('D',''),('B','-Bold')]:
    fonts.registerFont(TTFont(f,str(Path(get_data_path())/('fonts/ttf/DejaVuSans'+suf+'.ttf'))))
ink='#123E36'
green='#087450'
blue='#305FC5'
rust='#AA461B'
gray='#495F5A'
W,H=A4
c=canvas.Canvas(str(ROOT/'belgeler/rapor.pdf'),pagesize=A4)
c.setTitle('Karabük Yeşil Yaya Ağı | Pilot çalışma')
c.setAuthor('Sqap85')
def text(x,y,s,n=10,color=ink,b=False):
    font='B' if b else 'D'
    c.setFont(font,n);c.setFillColor(C(color));c.drawString(x,H-y,s)
    assert x+fonts.stringWidth(s,font,n)<W-14, s
def para(y,s,width=516,x=38,size=10):
    for l in simpleSplit(s,'D',size,width):
        text(x,y,l,size,gray);y+=size*1.5
    return y
def rect(x,y,w,h,color):
    c.setFillColor(C(color));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def page(i,title,sub):
    rect(0,0,W,9,green)
    text(38,43,'KARABÜK    /    YEŞİL YAYA AĞI                                      CBS    •    PİLOT ÇALIŞMA',9,green,True)
    text(38,84,title,23,ink,True);para(109,sub)
    rect(38,787,519,1,'#d3dfdb')
    text(38,808,'© OpenStreetMap katkıcıları  ·  ODbL  ·  openstreetmap.org/copyright  ·  01.01.2027',8,gray)
    text(526,808,f'{i} / 3',9,green,True)
    c.linkURL('https://www.openstreetmap.org/copyright',(38,25,430,50))
tr=Transformer.from_crs(4326,32636,always_xy=True).transform
def features(k):
    for f in json.loads((ROOT/'veri'/f'{k}.geojson').read_text())['features']:
        yield transform(shape(f['geometry']),tr,interleaved=False),f['properties']
roads=list(features('yollar'))
parks=list(features('parklar'))
routes=list(features('rotalar'))
gap,gp=next(features('oneri'))
def plot(x,y,w,h,center,height,selected=(),detail=False):
    scale=h/height
    cx,cy=center
    clip=box(cx-w/(2*scale),cy-height/2,cx+w/(2*scale),cy+height/2)
    def point(a,b):
        return x+w/2+(a-cx)*scale,H-y-h/2+(b-cy)*scale
    def line(geom,color,size=1,fill=False,dash=False):
        if not clip.intersects(geom):return
        pts=list(geom.exterior.coords if fill else geom.coords)
        path=c.beginPath();path.moveTo(*point(*pts[0]))
        for pt in pts[1:]:path.lineTo(*point(*pt))
        c.setStrokeColor(C(color));c.setFillColor(C(color));c.setLineWidth(size)
        c.setDash([4,3] if dash else [])
        c.drawPath(path,fill=int(fill),stroke=1);c.setDash([])
    rect(x,y,w,h,'#eef1ed')
    c.saveState();path=c.beginPath();path.rect(x,H-y-h,w,h);c.clipPath(path,stroke=0)
    c.setLineCap(1);c.setLineJoin(1)
    for geom,p in parks:line(geom,'#9bd49c',.6,True)
    for geom,p in roads:
        if not p['yaya']:line(geom,'#c4cfc9',3 if detail else 1.8)
    for geom,p in roads:
        if p['yaya'] and p['aday']:line(geom,'#4785a3',2 if detail else 1.2,dash=True)
    colors=dict(kisa=blue,yesil=green,oneri=rust)
    for geom,p in routes:
        if (p['hedef'],p['tur']) not in selected:continue
        line(geom,colors[p['tur']],2.7,dash=p['tur']=='oneri')
        for pt in [geom.coords[0],geom.coords[-1]]:
            c.circle(*point(*pt),4,stroke=0,fill=1)
    if detail:
        line(gap,rust,3.8,dash=True)
        for pt in gap.coords:c.circle(*point(*pt),4,stroke=0,fill=1)
    else:
        for geom,p in features('odaklar'):
            a,b=point(geom.x,geom.y)
            if x+22<a<x+w-22 and y+20<H-b<y+h-20:
                label=p['ad'].replace('Karabük Millet Bahçesi ve Kent Meydanı','Millet Bahçesi')
                a=max(x+5,min(a+7,x+w-84))
                rect(a-2,H-b-10,fonts.stringWidth(label,'B',8)+5,14,'#ffffff')
                text(a,H-b,label,8,ink,True)
    c.restoreState()
    unit=10 if detail else 100
    rect(x+8,y+h-26,unit*scale+13,21,'#ffffff')
    rect(x+14,y+h-11,unit*scale,1.5,ink);text(x+14,y+h-14,f'{unit} m',7)
    text(x+w-31,y+18,'K ↑',9,ink,True)

page(1,'Parklar günlük rotayı nasıl değiştirir?','Karabük merkezinde Onur Park’tan Anneler Parkı ve Millet Bahçesi çevresine iki örnek yolculuk incelendi. Odaklar, parklara en fazla 10 m uzaklıktaki seçilmiş ağ düğümleridir.')
plot(38,147,519,350,tr(32.6206,41.20225),1460)
text(48,517,'■  Park poligonu',9,green,True);text(185,517,'┄  Yaya yolu ve merdiven',9,blue,True)
text(384,517,'━  Diğer yollar',9,gray,True)
text(38,555,'Çalışma alanı ve veri',15,ink,True)
para(580,'OpenStreetMap sorgusundaki altı kapalı park poligonu yakınlık hesabına girdi. Adı bulunan üç park, iki yolculuğun odakları olarak seçildi. Bahçeler ve ağaç örtüsü park hesabına katılmadı. Yol çizgileri sokak eksenlerini de içerir. Her birinde kaldırım olduğu varsayılamaz.')
text(38,656,'İş akışı',15,ink,True)
para(679,'Overpass → etiket ve erişim süzgeci → metreye dönüşüm (UTM 36N) → ortak düğümlerden ağ → birleşik 50 m tampon → Dijkstra → P1 deneyi → GeoJSON ve Leaflet haritası.')
para(732,'Sınır • Çalışma bir masa başı ön değerlendirmesidir. Geçiş hakkı, güvenlik, gölge, eğim ve kaldırım sürekliliği sahada ölçülmedi.')
c.showPage()
page(2,'Mesafe ve park yakınlığı','Renkli çizgiler Onur Park ile Anneler Parkı arasındaki iki seçeneği gösterir. Noktalar değişmez. Yeşil seçenekte tercih maliyeti değişir. Uzunluklar her iki durumda da metredir.')
for i,(mode,title,col) in enumerate([('kisa','01   En kısa yol',blue),('yesil','02   Yeşil rota',green)]):
    x=38+i*266
    text(x,163,title,12,col,True)
    plot(x,178,253,255,tr(32.6194,41.20435),790,[('anneler',mode)])
text(38,460,'İki hedef için sonuçlar',14,ink,True)
for i,row in enumerate([['Hedef','Seçenek','Uzunluk','Park yakınında','Pay']]+[
    ['Anneler Parkı' if p['hedef']=='anneler' else 'Millet Bahçesi',
     dict(kisa='En kısa',yesil='Yeşil',oneri='P1 eklenirse')[p['tur']],
     str(p['uzunluk_m']).replace('.',',')+' m',str(p['yakin_m']).replace('.',',')+' m',
     '%'+str(p['oran']).replace('.',',')] for _,p in routes]):
    y=475+22*i
    rect(38,y,519,22,ink if not i else ('#edf4ef' if i%2 else '#f8faf8'))
    for x,s in zip([46,168,275,368,496],row):text(x,y+15,s,9,'#ffffff' if not i else ink,not i)
para(653,'Park yakınlığı, birleşik 50 m tampon içinde kalan rota uzunluğunun toplam uzunluğa oranıdır. Yeşil maliyet, kenar uzunluğundan tampon içindeki kısmın %45’i çıkarılarak bulunur. Yaya yolu ve yaya caddesinde sonuç 0,8 ile çarpılır. Katsayılar örnek tercihlerdir.')
para(724,'Anneler Parkı için 48,4 m ek yürüyüşle park çevresindeki mesafe 131,9 m artıyor. Aynı yeşil rotada eşik 100 m alınırsa pay %33,2’den %65,2’ye çıkıyor. Eşik seçimi sonucu etkiler.')
c.showPage()
page(3,'Nilüfer Sokak bağlantısı','P1, Onur Park’taki yaya yolu ucunu yakındaki sokak düğümüne bağlayan bir sınamadır. Kesikli turuncu çizgi yalnızca öneri katmanında bulunur.')
plot(38,153,519,224,(gap.centroid.x,gap.centroid.y),73,detail=True)
text(44,397,'┄  P1 önerisi',9,rust,True);text(184,397,'┄  Yaya yolu',9,blue,True);text(350,397,'━  Sokak ekseni',9,gray,True)
text(38,441,'Önce yerinde kontrol',14,ink,True)
para(465,'İki düğüm kuş uçuşu 10,3 m, mevcut ağda 121,4 m uzakta. Fark eksik haritalamadan kaynaklanabilir. Geçiş zaten varsa kayıt düzeltilir. Yoksa kot, duvar, mülkiyet, kaldırım ve karşıya geçiş koşulları incelenmeden yapım kararı verilmez.')
text(38,532,'Senaryo ne gösteriyor?',14,ink,True)
para(556,'P1 eklenince Anneler Parkı rotası yaklaşık 38 m, Millet Bahçesi rotası yaklaşık 87 m kısalıyor. İkinci rotada park yakınlığı %38,4’ten %33,9’a geriliyor. Hangi seçeneğin tercih edileceği planlama hedefine bağlı.')
text(38,625,'Kentsel yeşil alan yönetimi',14,ink,True)
para(649,'Belediye, her yıl aynı mevsimde ağaç taç örtüsünü ve park sınırlarını güncelleyebilir. Örtü kaybını yaya güzergâhlarıyla çakıştırıp gölge eksikliği görülen kesimleri yerinde inceleyebilir. Bu senaryo için henüz ağaç verisi toplanmadı.')
para(726,'Veri, yöntem, QGIS adımları ve kaynaklar  →  github.com/Sqap85/karabuk-yaya-agi')
c.linkURL('https://github.com/Sqap85/karabuk-yaya-agi',(36,99,541,130))
c.save()
