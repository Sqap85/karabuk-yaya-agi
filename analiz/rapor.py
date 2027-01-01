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
sections=list(features('kesimler'))
def plot(x,y,w,h,center,height,plan=True,detail=False):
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
    if plan:
        for geom,p in sections:
            kind=p['tur']
            if kind=='yesillendirme':
                line(geom,'#b3df8d',8)
            line(geom,dict(gecis=rust,mevcut=blue,yesillendirme=green,kontrol='#a42962')[kind],3,False,kind=='gecis')
    else:
        for geom,p in routes:
            if p['tur']=='mevcut':line(geom,blue,2.5)
    labels=[(geom,p['ad'],10,0) for geom,p in features('odaklar')]
    if plan and not detail:
        for geom,p in sections:
            k=p['kod']
            if k in ('P1','P2','P3','E'):
                labels.append((geom.interpolate(.5,normalized=True),dict(P1='Onur Park',P2='Anneler Parkı',P3='Millet Bahçesi',E='Merdiven')[k],-74 if k!='P3' else -32, -12 if k=='P3' else 0))
    for geom,label,dx,dy in labels:
        a,b=point(geom.x,geom.y)
        if x+3<a<x+w-3 and y+6<H-b<y+h-6:
            c.setFillColor(C(ink));c.circle(a,b,3,stroke=0,fill=1)
            if detail:continue
            if label=='Otogar çevresi':dx,dy=-20,17
            if label=='Çarşı':dx,dy=-15,16
            size=fonts.stringWidth(label,'B',8)
            a=min(x+w-size-5,max(x+5,a+dx))
            rect(a-2,H-b+dy-9,size+4,12,'#ffffff')
            text(a,H-b+dy,label,8,ink,True)
    c.restoreState()
    unit=100 if not detail else 50
    rect(x+6,y+h-25,unit*scale+12,20,'#ffffff')
    rect(x+12,y+h-10,unit*scale,1.5,ink);text(x+12,y+h-13,f'{unit} m',7)
    text(x+w-31,y+18,'K ↑',9,ink,True)

center=tr(32.6201,41.2022)
page(1,'Hastaneden çarşıya yeşil yaya hattı','Karabük kent merkezinde hastaneden çarşıya yürürken iki parkın içinden geçmek ve yeşillendirilen sokaklarla yolculuğu sürdürmek mümkün mü? Meydanda otogara ayrılan bir kol da önerildi.')
plot(38,145,519,451,center,1595)
for i,(label,col) in enumerate([('Kayıtlı yol',blue),('Yeşillendirme',green),('Yeni geçiş',rust),('Kot farkı','#a42962')]):
    text(42+132*i,618,'━  '+label,9,col,True)
text(38,654,'Üç parkı bağlayan sokaklar',15,ink,True)
para(678,'Onur Park ile Anneler Parkı sınırları arasında en az 529 m, Anneler Parkı ile Millet Bahçesi arasında 424 m var. Bu boşluklarda mevcut sokakların 1.299 metresi kaldırım ve ağaçlandırma incelemesi için seçildi. Bunlar bugün yeşil olduğu doğrulanmış alanlar değildir.')
para(747,'Turuncu çizgiler kavramsal öneridir. Saha incelemesi ve uygulama projesi gerekir.',size=9)
c.showPage()
page(2,'Mevcut ağ ve öneri','Her iki hesap aynı yol düğümlerini kullanır. Hastane ve otogar çevresindeki noktalar bina girişini temsil etmez. Çarşı için Kemal Güneş Caddesi’nin batı ucu seçildi.')
for i,label in enumerate(['Mevcut en kısa yollar','Önerilen park bağlantıları']):
    x=38+i*266
    text(x,159,label,12,ink,True)
    plot(x,173,253,310,center,1660,plan=bool(i))
for i,row in enumerate([['Hedef','Ağ','Toplam','Park içi','Ek yol']]+[
    ['Çarşı' if p['hedef']=='carsi' else 'Otogar çevresi','Mevcut' if p['tur']=='mevcut' else 'Öneri',
     str(p['uzunluk_m']).replace('.',',')+' m',str(p['park_m']).replace('.',',')+' m',
     str(round(p['fark_m']))+' m'] for _,p in routes]):
    y=499+21*i
    rect(38,y,519,21,ink if not i else ('#edf4ef' if i%2 else '#f8faf8'))
    for x,s in zip([46,168,275,368,496],row):text(x,y+14,s,9,'#ffffff' if not i else ink,not i)
para(632,'Kısa yol önceliğinde doğrudan otogar güzergâhı avantajlıdır. Parklardan geçen ortak hat otogar yolculuğuna yaklaşık 794 m ekler. Millet Bahçesi kolu özellikle meydandan otogara devam eden yayalar için ayrıca değerlendirilebilir.')
para(703,'OpenStreetMap → erişim filtresi → UTM 36N → ağ → Dijkstra → öneri çizgileri → park kesişimi. Mevcut en kısa yollar, öneride ise seçilen duraklar arasındaki bağlantılar hesaplandı. Yeni geçişlerin geometrisi elle tasarlandı.')
c.showPage()
page(3,'Önerinin sahada sınanması','Her kesimde önce mevcut kullanımı ve geçiş hakkını doğrulamak gerekir. Aşağıdaki örnekler tasarım kararlarını açıklar. Ölçüler harita üzerinden hesaplandı.')
for i,(k,label,extent) in enumerate([('P1','Onur Park',145),('P2','Anneler Parkı',175),('P3','Millet Bahçesi',695)]):
    seg=next(g for g,p in sections if p['kod']==k)
    x=38+175*i
    text(x,160,k+'  '+label,10,ink,True)
    plot(x,171,166,165,(seg.centroid.x,seg.centroid.y),extent,detail=True)
    text(x,353,'Öneri  ·  '+str(round(seg.length,1)).replace('.',',')+' m',9,rust,True)
para(380,'P1 park yolunu Nilüfer Sokak’a bağlar. P2, Çağlayan Sokak’tan Anneler Parkı’na girip güneydeki yola çıkar. P3, Millet Bahçesi içinden otogar çevresine uzanır. Bina, bariyer, su ve ray sorgusunda kayıtlı engel çakışması bulunmadı. Güncel kapılar ve kotlar bilinmiyor.')
text(38,458,'Öncelik ve erişilebilirlik',14,ink,True)
para(480,'Önce P1 ve P2 ile Fatih Caddesi ve Çağlayan Sokak kaldırımları incelenmeli. Merdiven elendiğinde Anneler Parkı güneyinden yol ayrımına mesafe yaklaşık 606 m’den 1.125 m’ye çıkar. Eğim ve basamaksız bağlantı araştırılmadan erişilebilirlik iddia edilemez.')
text(38,555,'Uluslararası örneklerden alınan kararlar',14,ink,True)
para(578,'Singapur’da Jurong West parklarla toplu taşımayı bağlar. Bu fikir otogar koluna uyarlandı. Barselona Eixample’daki sokak düzenlemesi ağaç, aydınlatma ve oturma önerilerine örnek oldu. Paris Coulée verte’de ayrı bahçelerin bir yürüyüş hattında birleşmesi park geçişlerine ilham verdi.')
para(669,'Belediye aynı mevsimde gölge ve taç örtüsünü ölçerek Y1, Y2 ve Y3 kesimlerinde dikim önceliğini belirleyebilir. Yer altı altyapısı ve yaya geçiş genişliği denetlenmelidir.')
para(742,'Kaynaklar, veriler ve QGIS adımları  →  github.com/Sqap85/karabuk-yaya-agi',size=9)
c.linkURL('https://github.com/Sqap85/karabuk-yaya-agi',(36,87,541,115))
c.save()
