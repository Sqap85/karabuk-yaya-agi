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
    colors=dict(kisa=blue,yesil=blue,oneri=blue)
    for geom,p in routes:
        if (p['hedef'],p['tur']) not in selected:continue
        line(geom,colors[p['tur']],2.7)
        for seg,info in features('park_ici'):
            if (info['hedef'],info['tur']) in selected:
                line(seg,green,4)
        if p['p1']:line(gap,rust,3,dash=True)
        for pt in [geom.coords[0],geom.coords[-1]]:
            c.circle(*point(*pt),4,stroke=0,fill=1)
    if detail:
        line(gap,rust,3.8,dash=True)
        for pt in gap.coords:c.circle(*point(*pt),4,stroke=0,fill=1)
    else:
        for geom,p in features('odaklar'):
            a,b=point(geom.x,geom.y)
            if x+22<a<x+w-22 and y+20<H-b<y+h-20:
                label=p['rol']
                a=max(x+5,min(a+7,x+w-15))
                rect(a-2,H-b-10,fonts.stringWidth(label,'B',8)+5,14,'#ffffff')
                text(a,H-b,label,8,ink,True)
    c.restoreState()
    unit=10 if detail else 100
    rect(x+8,y+h-26,unit*scale+13,21,'#ffffff')
    rect(x+14,y+h-11,unit*scale,1.5,ink);text(x+14,y+h-14,f'{unit} m',7)
    text(x+w-31,y+18,'K ↑',9,ink,True)

page(1,'Günlük yürüyüşte iki parkın içinden','Karabük Üniversitesi çevresinde batıdaki yaya yolundan (A) doğudaki servis yoluna (B) giderken ne kadar yol parkların içinde yürünebilir? İki nokta da park sınırlarının dışındadır.')
plot(38,148,519,360,tr(32.65642,41.20977),317,[('kampus','yesil')])
text(42,531,'━  Park içi yaya yolu',9,green,True);text(214,531,'━  Rotanın kalan kısmı',9,blue,True)
text(414,531,'┄  Diğer yaya yolları',9,gray,True)
text(38,571,'79 m ek yürüyüşle iki park geçişi',15,ink,True)
para(596,'En kısa yol 608,5 m ve tamamı parkların dışında. Park içini tercih eden yol 687,5 m. Bu yolun 273,4 metresi (%39,8) park sınırları içinde. İki park arasındaki kesimde ağ, karşıya geçmek için kuzeydeki bağlantıyı kullanıyor.')
text(38,674,'Saha kontrolü gerekli',14,ink,True)
para(699,'Haritadaki giriş ve çıkışlar, rota çizgisinin park sınırlarını kestiği noktalardır. Gerçek kapılar, kampüs izinleri, kaldırımlar ve yol geçişleri yerinde doğrulanmadı. Gölge ve çevrenin görsel niteliği ölçülmedi. Bu harita bir planlama örneğidir.')
c.showPage()
page(2,'Aynı yolculuk, iki seçenek','A ve B sabit tutuldu. Dijkstra algoritması ilkinde yol uzunluğunu, ikincisinde park içinde yürümeyi teşvik eden maliyeti en aza indirdi.')
for i,(mode,title,col) in enumerate([('kisa','01   En kısa yol',blue),('yesil','02   Parkların içinden',green)]):
    x=38+i*266
    text(x,158,title,12,col,True)
    plot(x,176,253,270,tr(32.65642,41.20931),418,[('kampus',mode)])
for i,row in enumerate([['Örnek','Seçenek','Uzunluk','Park içinde','Pay']]+[
    ['KBÜ çevresi' if p['hedef']=='kampus' else 'Onur Park',
     dict(kisa='En kısa',yesil='İki park',oneri='P1 önerisi')[p['tur']],
     str(p['uzunluk_m']).replace('.',',')+' m',str(p['park_m']).replace('.',',')+' m',
     '%'+str(p['oran']).replace('.',',')] for _,p in routes]):
    y=462+22*i
    rect(38,y,519,22,ink if not i else ('#edf4ef' if i%2 else '#f8faf8'))
    for x,s in zip([46,168,275,368,496],row):text(x,y+15,s,9,'#ffffff' if not i else ink,not i)
text(38,606,'Hesap nasıl yapıldı?',14,ink,True)
para(630,'OpenStreetMap → erişim süzgeci → UTM 36N → yol ağı → yaya çizgisi ile park poligonunun kesişimi → rota seçimi → aynı uçlar için karşılaştırma.')
para(682,'Park içinde kalan yaya yolu veya patikanın her metresi tercihte 0,35 birim, diğer kesimlerin her metresi 1 birim sayıldı. Katsayı bir senaryo tercihidir. Tabloda geometrik uzunluklar verildi. Park içi payı, park içindeki yaya yolu uzunluğunun toplam rota uzunluğuna oranıdır.')
c.showPage()
page(3,'Onur Park’a ikinci çıkış önerisi','Hastane çevresinden Nilüfer Sokak’a giderken park yolu tek uçta kalıyor. P1, park yolunu sokağa bağlama fikrini mevcut ağın kopyasında sınar.')
plot(38,150,250,260,tr(32.61925,41.2074),265,[('onur','oneri')])
plot(303,150,254,260,(gap.centroid.x,gap.centroid.y),73,detail=True)
text(40,431,'━  Park içi bölüm',9,green,True);text(307,431,'┄  P1 önerisi  ·  10,3 m',9,rust,True)
text(38,472,'Neden yeni bir çıkış?',14,ink,True)
para(496,'Mevcut en kısa yol 275 m. P1 mümkünse park içinden geçen seçenek 300,6 m olur. 25,6 m ek yürüyüşle Onur Park içinde 58,1 m yol alınır. Önerilen bağlantı park içi metreye eklenmedi.')
para(553,'Açıklık eksik haritalamadan kaynaklanabilir. Önce geçişin mevcut olup olmadığı araştırılmalı. Yoksa kot, duvar, mülkiyet, kaldırım ve taşıt etkileşimi kontrol edilmelidir.')
text(38,622,'Daha keyifli yürüyüş için bir sonraki adım',14,ink,True)
para(646,'Belediye, yol boyunca ağaç gölgesini aynı mevsim ve saatlerde ölçebilir. Kullanıcıların manzara ve konfor değerlendirmeleriyle birlikte bu veriler, iki park arasındaki sokaklarda ağaçlandırma ve bakım önceliklerini belirlemeye yardımcı olabilir.')
para(731,'Veri, yöntem, QGIS adımları ve kaynaklar  →  github.com/Sqap85/karabuk-yaya-agi')
c.linkURL('https://github.com/Sqap85/karabuk-yaya-agi',(36,99,541,130))
c.save()
