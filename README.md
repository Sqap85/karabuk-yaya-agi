# Karabük Yeşil Yaya Ağı

**[Etkileşimli haritayı aç](https://sqap85.github.io/karabuk-yaya-agi/) · [Haritalı rapor (PDF)](belgeler/rapor.pdf) · [QGIS katmanları](veri/)**

Bir yerden diğerine giderken ne kadar yolu parkların **içinde** yürüyebiliriz? Karabük’te seçilen iki örnekte hem başlangıç hem varış noktası parkların dışındadır. Proje, yaya ulaşımı ve belediye planlaması için bir masa başı çalışmasıdır.

Haritada **KBÜ çevresi** seçiliyken **En kısa yol** ile **İki parkın içinden** kartları arasında geçiş yapın. Koyu yeşil çizgiler park içindeki yaya yollarını, mavi çizgiler rotanın kalanını gösterir. Park adlarına basarak yakınlaşın. Beyaz işaretler park sınırı ile rotanın kesişimleridir. **Onur Park çevresi** seçeneğinde ikinci çıkış önerisini inceleyin.

> Erişim, kampüs izinleri, yol geçişleri, kaldırım sürekliliği ve park kapıları yerinde doğrulanmadı. Ölçülen değer park içindeki yaya yolu uzunluğudur. Gölge, manzara, konfor ve güvenlik hakkında ölçüm yoktur.

## Sonuçlar

| Örnek | Seçenek | Toplam | Park içi | Pay |
|---|---|---:|---:|---:|
| KBÜ çevresi | En kısa | 608,5 m | 0 m | %0 |
| KBÜ çevresi | İki parkın içinden | 687,5 m | 273,4 m | %39,8 |
| Onur Park çevresi | En kısa | 275 m | 0 m | %0 |
| Onur Park çevresi | P1 önerisiyle | 300,6 m | 58,1 m | %19,3 |

**KBÜ çevresi.** Batıdaki yaya yolundan doğudaki servis yoluna 79 m ek yürüyüşle iki parktan geçilebiliyor. İki OSM poligonunun adı olmadığı için konumlarına göre Batı parkı (555822421) ve Doğu parkı (555822428) etiketleri kullanıldı. 100,7 ve 172,8 m olarak gösterilen kesimler yuvarlamadan önce toplanır. Parklar arasındaki kesimde harita ağı kuzeydeki bağlantıya yönelir.

**Onur Park çevresi.** Hastane çevresinden Nilüfer Sokak’a mevcut ağdaki tercih hesabı da park içi geçiş üretmedi. Onur Park’ın tek uçlu 13906592468 düğümünden 6446159319 düğümüne 10,3 m uzunluğunda **varsayımsal** bir kenar eklendi. Amaç parktan çıkıp yolculuğa devam edebilmektir. Yeni seçenek 25,6 m daha uzun. Sokakta geçiş zaten varsa veri düzeltilebilir. Önce kot, duvar, mülkiyet ve taşıt etkileşimi incelenmelidir.

## Veri ve yöntem

1. [Overpass sorgusuyla](analiz/karabuk.ql) 01.01.2027 tarihli OSM kesiti alındı. Merkezde iki ucu bağlı park geçişi sınırlı olduğundan KBÜ çevresi ikinci inceleme alanına dahil edildi. [Süzgeç](analiz/suz.py) park, yol, erişim ve düğüm verilerini saklar.
2. PyProj ile WGS 84 boylam/enlemden (EPSG:4326) UTM 36N (EPSG:32636) sistemine geçildi. Metre hesabı bu sistemdedir. Leaflet gösterimi EPSG:3857 kullanır.
3. NetworkX yönsüz grafında ardışık düğümler bağlandı. Ortak düğüm olmadan kesişen sokaklar birleştirilmedi. Etiketli erişim kısıtları, engeller, sıfır uzunluklar, alan yolları ve seçilen türlerin dışı elendi. Ağda sokak eksenleri, servis yolları ve merdivenler olabilir. Araç tek yönleri yayaya uygulanmadı.
4. Erişim engeli görülmeyen kapalı park poligonları birleştirildi. Shapely ile yaya yolu, yaya caddesi ve patika (footway, pedestrian, path) çizgilerinin park içinde kalan uzunluğu ölçüldü. Sınır boyunca giden parçalar ve P1 önerisi bu hesaba katılmadı.
5. Dijkstra önce uzunluğu, sonra tercih maliyetini en aza indirir. L kenar boyu ve P park içi yaya uzunluğu ise maliyet **L − 0,65 × P**. Böylece iç kısımda 1 m, seçimde 0,35 birim sayılır. Bu deneysel katsayı sıfıra indirildiğinde en kısa yol hesabına dönülür. Park payı = 100 × toplam P / toplam L. Gösterilen uzunluklar geometriktir.
6. Uç noktalar ve katsayılar örnek amaçlı seçildi. Her rota için döngüsüzlük, uçların dışarıda olması, park sınırında farklı giriş ve çıkışlar, kenar toplamı ve çizgi-poligon kesişim uzunluğu denetlendi. P1 yalnızca ağın kopyasında yer alır. Kontroller saha doğrulaması sağlamaz.

## Veri şeması ve uygulama

Dosya tabanlı vektör veri kullanıldı. Ayrı bir veritabanı veya uygulama sunucusu gerekmez. İki sabit yolculuk için sonuçlar Python ile önceden hesaplanır. Leaflet ve JavaScript yerel katmanları gösterir. Büyük, canlı veya çok kullanıcılı bir ağda PostGIS ve sunucu taraflı yönlendirme değerlendirilebilir.

| Dosya | Geometri | Temel alanlar |
|---|---|---|
| osm.json | düğüm ve yol kayıtları | id, lon, lat, nodes, tags |
| parklar.geojson | poligon | osm_id, ad, alan_m2 |
| yollar.geojson | çizgi | osm_id, ad, sinif, aday, yaya |
| odaklar.geojson | nokta | dugum, hedef, rol, ad |
| park_ici.geojson | çizgi | hedef, tur, park_id, ad, metre |
| gecisler.geojson | nokta | hedef, tur, park_id, rol, sira_m |
| oneri.geojson | çizgi | kod, bas, son, uzunluk_m, ag_m, durum |
| rotalar.geojson | çizgi | hedef, tur, bas, son, uzunluk_m, park_m, oran, park_sayisi, fark_m, p1 |

Yollar katmanı pilot çevresindeki çizgileri içerir. Hesaplama tüm kesitteki uygun kenarları kullanır. Düğüm ve yol kimlikleri ayrı OSM kimlik alanlarıdır.

```text
Park.osm_id ← Park_ici.park_id       Odak.dugum ← Rota.bas / son
Düğüm.id ← Yol.nodes[]           Düğüm.id ← Öneri.bas / son

Overpass → süzme → osm.json → UTM → park kesişimi + yol ağı
                                       ↓
                          Dijkstra → mevcut / yeşil / P1
                                       ↓
                     GeoJSON → QGIS    +    katmanlar.js → Leaflet
```

## Yeniden üretim ve QGIS

İndirilen klasörde index.html dosyası tarayıcıda doğrudan açılır. Python yalnızca sonuçları yeniden üretmek için gerekir. Python 3.14 ile çalıştırıldı.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python analiz/uret.py
```

Haritalı PDF için ayrıca matplotlib ve reportlab kurup `analiz/rapor.py` çalıştırın. PDF ve bu metindeki yorumlar arşivlenmiş kesite aittir. Yeni veri kullanılırsa düğüm kimlikleri, katsayılar ve bulgu metinleri yeniden kontrol edilmelidir.

1. QGIS’te veri klasöründeki yedi GeoJSON dosyasını açın. Proje sistemini EPSG:32636 seçin.
2. Parklar ve rotalar katmanlarını EPSG:32636 ile **Farklı Kaydet** üzerinden yeniden projelendirin.
3. Rotalarda `"hedef" = 'kampus' AND "tur" = 'yesil'` filtresini kullanın. Kesişim aracıyla rota çizgisini park poligonlarıyla kesin. Parçaların `length($geometry)` toplamını tam rota uzunluğuna bölüp 100 ile çarpın. Bu örnekte kesişen parçalar yaya yollarındadır.
4. Parkları açık yeşil, park_ici katmanını koyu yeşil ve oneri katmanını kesikli turuncu gösterin. Giriş ve çıkışları gecisler katmanından inceleyin.

## Yönetim senaryosu ve örnekler

Belediye aynı mevsime ait yıllık ağaç taç örtüsü ve park sınırlarını karşılaştırarak yeşil kaybını park içi ve dışı yol kesimleriyle kesiştirebilir. Saha kontrolünden sonra gölge kaybı yüksek sokaklarda bakım ve dikim önceliği belirlenebilir. Bu senaryo için zaman serisi toplanmadı.

- [Singapur NParks, Park Connector Network](https://pcn.nparks.gov.sg/recreational-connectivity/aboutrecreationalconnectivity/) parklar arası bağlantı fikrine örnektir.
- [Transport for London, Green Chain Walk](https://tfl.gov.uk/help-with-travel/ways-to-travel/green-chain-walk) yürüyüş ağını bölümler üzerinden sunar. Burada iki kısa yolculuk ayrı incelendi.
- [Shenzhen yeşil yol ağı araştırması](https://research.polyu.edu.hk/en/publications/where-do-networks-really-work-the-effects-of-the-shenzhen-greenwa/) yeşil yolların çevredeki sokak ağıyla birlikte değerlendirilmesine dayanak sağlar.


## Kaynak ve lisans

Harita verileri ve türetilen veri katmanları © [OpenStreetMap katkıcıları](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Leaflet 1.9.4 [BSD-2-Clause lisansı](vendor/LICENSE) ile dağıtılır.
