[← Proje özeti](../README.md) · [Tasarım kararları](plan.md) · [Haritayı aç](https://sqap85.github.io/karabuk-yaya-agi/)

# CBS analizi ve doğrulama

Başlangıç noktası hastane çevresindeki bir yol düğümü. Çarşı için Kemal Güneş Caddesi’nin batı ucunu, otogar için Ergenekon Caddesi üzerinde terminale yakın bir düğümü kullandık. Bu seçim, her hedef için aynı iki uç arasında ölçüm yapmamızı sağladı.

<table>
<tr><td width="49%"><img src="ekranlar/karsilastirma.png" alt="En kısa yollar ve öneri aynı haritada"></td>
<td>

<strong>Haritayı okuma</strong>

<p>Mor kesikli çizgiler, kayıtlı ağda hesaplanan en kısa yolları gösterir. Yeşil çizgiler, iyileştirme için seçilen sokaklardır. Turuncu kesikler, park geçişi taslaklarıdır.</p>

<strong>İki ayrı ölçü</strong>

<p>Çarşı önerisinin toplam uzunluğu 1.956,1 m. Bunun 136,5 metresi park sınırları içindeki yaya yoludur. Bu iki uzunluğu oranlayınca park içi payı yaklaşık %7 çıkar.</p>

</td></tr>
</table>

Harita verileri © [OpenStreetMap katkıcıları](https://www.openstreetmap.org/copyright) · ODbL 1.0

## İş akışı

1. OpenStreetMap verisi 01.01.2027 tarihinde Overpass ile alındı. [Yol ve park sorgusu](../analiz/karabuk.ql) daha geniş ağ kesitini, [engel sorgusu](../analiz/engel.ql) merkezdeki seçili yapıları kapsar. İlgili dönüştürücüler [suz.py](../analiz/suz.py) ve [engeller.py](../analiz/engeller.py) dosyalarıdır.
2. PyProj ile WGS 84 (EPSG:4326) boylam/enlem verisi UTM 36N (EPSG:32636) sistemine çevrildi. Tüm uzunluklar yatay metredir. Sonuçlar GeoJSON için WGS 84’e döndürüldü. Leaflet gösterim sistemi EPSG:3857.
3. NetworkX yönsüz grafında ardışık OSM düğümleri bağlandı. Kısıtlı yollar, engel etiketleri, alan yolları ve sıfır uzunluklu kenarlar süzüldü. Araç tek yönleri yayaya uygulanmadı. Merdivenler ilk hesapta dahil. Çizgiler ortak düğümleri yoksa bağlanmadı.
4. Dijkstra önce iki hedefe en kısa yolları hesapladı. Öneride park uçları ara durak olarak seçildi ve araları mevcut ağdaki en kısa kesimlerle birleştirildi. P1–P3 [uret.py](../analiz/uret.py) içinde elle çizilen önerilerdir. Bu üç çizginin konumu tasarım kararıdır. Algoritma, aradaki kayıtlı sokakları seçer.
5. Park poligonları ile rota çizgileri kesiştirildi. Seçilen park içinde kayıtlı yaya çizgileri ve önerilen geçişler ölçüldü. Park payı = 100 × park içi uzunluk / toplam uzunluk. Y1–Y3 bu paya eklenmez.
6. Kontroller uç noktaları, geometrileri, parça toplamını, giriş-çıkış ayrımını ve döngüleri kapsar. P1–P3 için sorguda dönen bina, bariyer, su ve demiryolu geometrileriyle kesişim bulunmadı. Sorgu yalnız OSM way kayıtlarını kullanır. Veri boşlukları olabilir. Merdivenler kapatılınca Anneler Parkı güneyinden yol ayrımına ağ mesafesi yaklaşık 606 m’den 1.125 m’ye çıkar. Kalan yolun engelsiz olduğu doğrulanmadı.

## Şema ve dosyalar

| Vektör katmanı | Geometri | Temel alanlar |
|---|---|---|
| parklar | poligon | osm_id, ad, alan_m2 |
| yollar | çizgi | osm_id, ad, sinif, aday, yaya |
| odaklar | nokta | dugum, ad |
| kesimler | çizgi | kod, bas, son, tur, ad, uzunluk_m |
| oneri | çizgi | kod, durum, cakisma |
| rotalar | çizgi | hedef, tur, bas, son, kesimler, uzunluk_m, fark_m, park_m, oran |
| park_ici | çizgi | hedef, tur, park_id, metre |
| gecisler | nokta | hedef, tur, park_id, rol, sira_m |
| engeller | çizgi ve poligon | osm_id, sinif |

```text
Park.osm_id ← Park_ici.park_id      Rota.(hedef,tur) ← Park_ici.(hedef,tur)
Odak.dugum ← Rota.bas / son         Kesim.kod ← Öneri.kod
Overpass → Python → UTM ve yol ağı → mevcut / taslak → kesişim ve kontrol
                                        ↓
                         GeoJSON → QGIS   +   katmanlar.js → Leaflet
```

## Yerel çalıştırma

Depoyu indirin ve `index.html` dosyasını tarayıcıda açın. Harita, önceden hesaplanan sonuçları `katmanlar.js` dosyasından okur. Küçük ve sabit bir kesit için ayrı sunucu veya PostGIS gerekmiyor. Analizi Python 3.14 ile tekrarlamak için proje klasöründe çalıştırın.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python analiz/uret.py
```

Haritalı rapor için aynı klasörde devam edin.

```sh
.venv/bin/python -m pip install matplotlib reportlab
.venv/bin/python analiz/rapor.py
```

Bu komutlar ilgili çıktıları yeniden yazar. Metinler, duraklar ve etiketler arşivlenmiş veri kesitine aittir.

## QGIS ile park içi mesafeyi denetleme

1. [Veri klasöründeki](../veri/) GeoJSON katmanlarını açın. Projeyi EPSG:32636 yapın. Parklar ve rotaları EPSG:32636 ile farklı kaydedin.
2. Rotaları `"hedef" = 'carsi' AND "tur" = 'plan'` ile süzün. Parkları `"osm_id" IN (1442083300,1493860048,375674482)` ile süzün.
3. Kesişim aracında bu parklar ile planı kesin. Parçalardaki yaya kesimlerinin `length($geometry)` toplamını aynı hedef ve tür için süzülmüş `park_ici` katmanındaki `metre` değerlerinin toplamıyla karşılaştırın. Beklenen toplam yaklaşık **136,5 m**.
4. Önerileri kesikli turuncu ve yeşillendirme kesimlerini yeşil gösterin.
