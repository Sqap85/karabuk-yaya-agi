# Karabük Yeşil Yaya Ağı

**[Etkileşimli haritayı aç](https://sqap85.github.io/karabuk-yaya-agi/) · [Haritalı rapor (PDF)](belgeler/rapor.pdf) · [QGIS katmanları](veri/)**

Karabük kent merkezinde parklar günlük yaya ulaşımını nasıl destekleyebilir? Bu CBS pilot çalışması Onur Park’tan Anneler Parkı ve Millet Bahçesi çevresine iki örnek yolculuğu inceler. Hedef kitle yayalar ve belediyenin planlama birimleridir.

Haritada varış noktasını seçin. En kısa rota, yeşil rota ve P1 senaryosu arasında geçiş yapın. **Bağlantıyı incele** ile Nilüfer Sokak’a yakınlaşın. **Tüm rota** ile geri dönün. Parklara tıklayarak OSM poligonlarının hesaplanan alanını görebilirsiniz.

> Saha çalışması yapılmadı. Sokak eksenleri, patikalar ve merdivenler ağda yer alabilir. Harita, engelsiz veya güvenli geçiş garantisi vermez. P1 bir planlama varsayımıdır.

## Bulgular

Aynı başlangıç ve bitiş düğümleriyle üretilen sonuçlar aşağıdadır. Yakınlık, park poligonlarının içi ve dış sınırından en çok 50 m uzaklıktaki alan içindeki yol payıdır.

| Hedef | Seçenek | Uzunluk | Park yakınında | Pay |
|---|---|---:|---:|---:|
| Anneler Parkı | En kısa | 860,4 m | 169,6 m | %19,7 |
| Anneler Parkı | Yeşil | 908,8 m | 301,5 m | %33,2 |
| Anneler Parkı | P1 eklenirse | 822,0 m | 214,7 m | %26,1 |
| Millet Bahçesi | En kısa | 1.276,9 m | 490,8 m | %38,4 |
| Millet Bahçesi | Yeşil | 1.301,4 m | 609,4 m | %46,8 |
| Millet Bahçesi | P1 eklenirse | 1.190,0 m | 404,0 m | %33,9 |

Anneler Parkı’na yeşil seçenek 48,4 m ek yürüyüşle park yakınında 131,9 m daha fazla yol sunuyor. P1, Millet Bahçesi güzergâhını yaklaşık 87 m kısaltırken park yakınındaki payı düşürüyor. Kısa yol ve park yakınlığı ayrı planlama hedefleridir. Sonuçlar bu iki örneğe özgüdür. Ondalıklar model hesabını gösterir. Gerçek konumsal doğruluk ölçülmedi.

## Veri ve yöntem

1. **Kesit.** [Overpass sorgusu](analiz/karabuk.ql) ile 01.01.2027 tarihli OSM verisi alındı. Güney, batı, kuzey ve doğu sınırları 41.182, 32.598, 41.219 ve 32.650 derecedir. Sınırı kesen yolların dışarıdaki düğümleri korunur. [Süzgeç](analiz/suz.py) analiz için gerekli yolları, parkları ve düğümleri saklar.
2. **Park seçimi.** Kapalı, erişim kısıtı görülmeyen altı park poligonu hesaba girer. Üç isimli parkın 10 m yakınındaki seçilmiş yol düğümleri yolculukları temsil eder. Park girişleri doğrulanmadı. Güzergâhlar park merkeziyle birleştirilmedi. Özel bahçeler, orman ve ağaç örtüsü ölçülmedi.
3. **Koordinatlar.** OSM ve GeoJSON boylam/enlem (WGS 84, EPSG:4326). PyProj ile WGS 84 / UTM 36N (EPSG:32636) dönüşümü yapılarak metre ve metrekare hesaplandı. Leaflet gösterimi EPSG:3857 kullanır.
4. **Ağ.** NetworkX yönsüz grafında ardışık OSM düğümleri bağlandı. Kesişen çizgiler ortak düğüm yoksa bağlanmadı. Araç tek yönü yayaya uygulanmadı. Belirlenen yol türlerinin dışı, inşaat, ana transit yollar (trunk), alan geometrileri, sıfır uzunluk, etiketli engeller ve bilinen erişim kısıtları süzüldü. Aynı düğüm çifti için düşük maliyetli kenar korundu. Kısıt verisinin eksikliği, kaldırım veya yasal erişim bulunduğunu kanıtlamaz.
5. **İki mevcut rota.** Dijkstra önce uzunluğu, sonra ağırlıklı maliyeti en aza indirir. Shapely ile parklar birleştirildi, 50 m tampon alındı ve her kenarın bunun içinde kalan kısmı ölçüldü. Çakışan tamponlar iki kez sayılmaz. Kenar uzunluğu L, tampon içi uzunluk Y ise maliyet (L − 0,45 × Y) × k. Yaya yolu ve yaya caddesi için k = 0,8, diğerleri için k = 1. Bunlar farkı sınamak için seçilmiş tercih katsayılarıdır. Güvenlik ve konfor puanı değildir. Park yakınlığı %100 × ΣY / ΣL olarak hesaplandı. Aynı Anneler Parkı yeşil rotasında 100 m eşiği kullanılırsa oran %65,2 olur. Bu ikinci eşikte rota yeniden seçilmedi.
6. **P1.** Onur Park’ın tek uçlu 13906592468 düğümü ile Nilüfer Sokak’taki 6446159319 düğümü elle seçildi. Düz mesafe 10,3 m ve ağ mesafesi 121,4 m. Mevcut grafın kopyasına tek kenar eklenerek en kısa yol tekrar hesaplandı. Açıklık eksik haritalamadan kaynaklanabilir. Öncelik geçişi, mülkiyeti, kotu, duvarları ve taşıt etkileşimini yerinde kontrol etmektir. Mevcut geçiş varsa veri güncellenebilir.
7. **Kontrol.** Üretim kodu geometrileri, seçilen uçların parklara mesafesini, P1’in özgün ağda bulunmadığını, rota uzunluğunun kenar toplamına eşitliğini ve 50 m payının 100 m payını aşmadığını denetler. Yeni kenar eklenince minimum mesafe artmamalıdır. Bu kontroller saha doğrulamasının yerini tutmaz.

## Veri şeması ve uygulama

Dosya tabanlı vektör veri kullanıldı. Ayrı bir veritabanı veya uygulama sunucusu gerekmez. İki sabit hedef için sonuçlar Python ile önceden hesaplanır. Leaflet ve JavaScript yerel katmanları gösterir. Büyük, canlı veya çok kullanıcılı bir ağda PostGIS ve sunucu taraflı yönlendirme değerlendirilebilir.

| Dosya | Geometri | Temel alanlar |
|---|---|---|
| osm.json | düğüm ve yol kayıtları | id, lon, lat, nodes, tags |
| parklar.geojson | poligon | osm_id, ad, alan_m2 |
| yollar.geojson | çizgi | osm_id, ad, sinif, aday, yaya |
| odaklar.geojson | nokta | dugum, park_id, ad, uzaklik_m |
| tampon.geojson | çoklu poligon | mesafe_m |
| oneri.geojson | çizgi | kod, bas, son, uzunluk_m, ag_m, durum |
| rotalar.geojson | çizgi | hedef, tur, bas, son, uzunluk_m, yakin_m, oran, oran100, fark_m, p1 |

Yollar katmanı pilot çevresindeki çizgileri içerir. Hesaplama tüm kesitteki uygun kenarları kullanır. Düğüm ve yol kimlikleri ayrı OSM kimlik alanlarıdır.

```text
Park.osm_id ← Odak.park_id       Odak.dugum ← Rota.bas / son
Düğüm.id ← Yol.nodes[]           Düğüm.id ← Öneri.bas / son

Overpass → süzme → osm.json → UTM → park tamponu + yol ağı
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

1. QGIS’te veri klasöründeki altı GeoJSON dosyasını açın. Proje koordinat sistemini EPSG:32636 seçin.
2. Metre bazlı işlemler için parklar ve rotalar katmanlarını EPSG:32636 ile **Farklı Kaydet** üzerinden yeniden projelendirin.
3. Parklar için 50 m **Tampon** oluşturun, sonucu çözerek birleştirin. Tamponu açık yeşil, parkları koyu yeşil renklendirin.
4. Rotaları hedef ve tür ile süzün. Örneğin `"hedef" = 'anneler' AND "tur" = 'yesil'`. Kesişim aracıyla rotayı tamponla kesip parçaların `length($geometry)` toplamını tam rota uzunluğuna bölün. Yüzde için 100 ile çarpın.
5. Öneriyi kesikli turuncu gösterin. Odak ve yol katmanlarını açın. P1 çevresinde iki düğümün konumunu inceleyin. Yuvarlama ve tampon yay çözünürlüğü küçük farklar yaratabilir.

## Yönetim senaryosu ve örnekler

Belediye aynı mevsime ait yıllık ağaç taç örtüsü ve park sınırlarını karşılaştırarak yeşil kaybını yol koridorlarıyla kesiştirebilir. Saha kontrolünden sonra gölge kaybı yüksek sokaklarda bakım ve dikim önceliği belirlenebilir. Bu senaryo için zaman serisi toplanmadı.

- [Singapur NParks, Park Connector Network](https://pcn.nparks.gov.sg/recreational-connectivity/aboutrecreationalconnectivity/) parklar arası bağlantı fikrine örnektir.
- [Transport for London, Green Chain Walk](https://tfl.gov.uk/help-with-travel/ways-to-travel/green-chain-walk) yürüyüş ağını bölümler üzerinden sunar. Burada iki kısa yolculuk ayrı incelendi.
- [Shenzhen yeşil yol ağı araştırması](https://research.polyu.edu.hk/en/publications/where-do-networks-really-work-the-effects-of-the-shenzhen-greenwa/) yeşil yolların çevredeki sokak ağıyla birlikte değerlendirilmesine dayanak sağlar.
- [Karabük Belediyesi, Millet Bahçesi ve Kent Meydanı](https://www.karabuk.bel.tr/proje.asp?id=411) yerel planlama bağlamını açıklar. Hesapta OSM geometrisi kullanıldı.

## Kaynak ve lisans

Harita verileri ve türetilen veri katmanları © [OpenStreetMap katkıcıları](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Leaflet 1.9.4 [BSD-2-Clause lisansı](vendor/LICENSE) ile dağıtılır.
