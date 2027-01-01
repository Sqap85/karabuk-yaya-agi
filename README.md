# Karabük Yeşil Yaya Ağı

**Hastaneden çarşıya yürürken parkların içinden geçebilsek yolculuk nasıl değişirdi?**

Karabük kent merkezinde bu soruyu iki yolculuk üzerinden inceledik. Hastaneden çarşıya uzanan bir yaya hattı tasarladık. Meydan yakınında bu hattan ayrılan ikinci kolu, Millet Bahçesi içinden otogar çevresine bağladık.

**[Haritayı aç](https://sqap85.github.io/karabuk-yaya-agi/)　·　[Haritalı rapor (PDF)](https://sqap85.github.io/karabuk-yaya-agi/belgeler/rapor.pdf)　·　[Tasarım kararları](belgeler/plan.md)　·　[CBS analizi ve QGIS](belgeler/yontem.md)**

[![Karabük merkezinde önerilen yaya ağı. Solda iki yolculuğun mesafeleri ve yedi plan kararı, sağda üç parkı bağlayan hatlar yer alıyor.](belgeler/ekranlar/karabuk.png)](https://sqap85.github.io/karabuk-yaya-agi/)

> **Bu bir plan önerisidir.** Turuncu kesikli çizgiler tasarladığımız geçişleri, yeşil çizgiler ağaçlandırma ve kaldırım iyileştirmesi için seçtiğimiz sokakları gösteriyor. Saha çalışması yapılmadı.

## Neyi araştırdık?

Onur Park ile Anneler Parkı arasında kuş uçuşu en az **529 m**, Anneler Parkı ile Millet Bahçesi arasında **424 m** var. Parkların içinden geçmek yolculuğun yalnızca bir bölümü. Bir parktan çıkınca yürüyüşe hangi sokaktan devam edileceğini de planladık.

- **Parkların içinde** Onur Park’a ikinci bir çıkış, Anneler Parkı’na kuzeyden güneye bir geçiş ve Millet Bahçesi’ne otogar yönünde bir yürüyüş yolu önerdik.
- **Parkların arasında** toplam **1,30 km** sokakta kaldırım sürekliliği, gölge ağaçları ve dinlenme alanları için inceleme önerdik. İki hat bu sokakları ortak kullanıyor.
- **Merdivenli kesimde** basamak kullanamayan bir yayanın ne kadar ek yol yürüyebileceğini hesapladık.

## Mevcut yollar ile öneri nasıl farklılaşıyor?

| Mevcut ağda en kısa yollar | Parklardan geçen öneri |
| :---: | :---: |
| [![Daha kısa iki yolun hastane çevresinden ayrılarak çarşıya ve otogara ulaşması](belgeler/ekranlar/mevcut.png)](belgeler/ekranlar/mevcut.png) | [![Onur Park ve Anneler Parkı üzerinden ortak hat ve Millet Bahçesi içinden otogar kolu](belgeler/ekranlar/oneri.png)](belgeler/ekranlar/oneri.png) |

Her iki senaryoda da aynı başlangıç ve varış noktalarını kullandık. Kayıtlı ağdaki en kısa yolların ikisi de seçtiğimiz parkların dışından geçiyor. Öneride yalnızca **park sınırları içinde kalan yaya yolu parçalarını** park içi mesafeye kattık.

| Hastane çevresinden | En kısa yol | Önerilen hat | Ek yürüyüş | Öneride park içi |
| --- | ---: | ---: | ---: | ---: |
| Çarşı | 1.699,1 m | 1.956,1 m | +257 m | 136,5 m (%7,0) |
| Otogar çevresi | 1.541,1 m | 2.335,0 m | +794 m | 691,3 m (%29,6) |

**Çarşıya giderken** 257 m ek yürüyüş karşılığında iki parkın içinde toplam 136,5 m yürümek mümkün olabilir. **Otogara yetişmek isteyen biri** için 794 m ek yol önemli bir fark. Bu nedenle Millet Bahçesi kolunu özellikle meydan çevresinden otogara devam eden yayalar için değerlendirmeyi öneriyoruz.

## Haritada kendin dene

1. [Haritayı aç](https://sqap85.github.io/karabuk-yaya-agi/) ve **Çarşı** seçeneğine bas. **Mevcut ağ** ile **Önerilen ağ** arasında geçiş yap.
2. **Önerilen ağ** açıkken **Katmanlar → En kısa yollar** kutusunu işaretle. İki güzergâhın nerelerde ayrıldığını gör.
3. **P2 · Anneler Parkı geçişi** satırına bas. Önerilen yolun nereden girip çıktığını incele. **Tüm ağ** ile geri dön.

| P2 · Parktan geçiş | E · Merdiven engeli |
| :---: | :---: |
| [![Anneler Parkı içinde önerilen 90,7 metrelik bağlantının yakın planı](belgeler/ekranlar/anneler.png)](belgeler/ekranlar/anneler.png) | [![Çamlık Caddesi yakınında merdiven kaydı olan ve kot ölçümü gereken kesim](belgeler/ekranlar/merdiven.png)](belgeler/ekranlar/merdiven.png) |
| Çağlayan Sokak ile güneydeki yaya yolu arasında 90,7 m bağlantı önerdik. | Merdiveni hesap dışında bırakınca Anneler Parkı güneyinden yol ayrımına mesafe yaklaşık 606 m’den 1.125 m’ye çıktı. |

## Bu planı nasıl geliştirdik?

[Singapur, Barselona ve Paris’teki örnekleri](belgeler/plan.md) inceledik. Karabük’te parkları günlük ulaşım noktalarına bağlama, aradaki sokakları yeşillendirme ve geçişleri sürdürme fikirlerini bir araya getirdik.

OpenStreetMap verilerinden Python ile bir yol ağı kurduk. Dijkstra algoritmasıyla en kısa yolları hesapladık. Üç yeni geçişi harita üzerinde tasarladık. Bu çizgileri park sınırları ve kayıtlı engellerle karşılaştırdık. Sonuçları Leaflet ile etkileşimli haritaya aktardık.

**Saha kontrolü neden gerekli?** Park içi mesafe, bir yolun ne kadar gölgeli veya konforlu olduğunu göstermez. Gerçek girişlerin, kaldırım genişliklerinin, eğimin ve geçiş izinlerinin yerinde kontrol edilmesi gerekir.

| Proje dosyaları | İçerik |
| --- | --- |
| [Plan ve örnek kentler](belgeler/plan.md) | Yedi kesim, seçim gerekçeleri ve saha öncelikleri |
| [Analiz kılavuzu](belgeler/yontem.md) | İş akışı, veri şeması, Python kurulumu ve QGIS kontrolü |
| [Veri katmanları](veri/) · [Analiz kodu](analiz/) | GeoJSON dosyaları, Overpass sorguları ve hesaplamalar |
| [Haritalı rapor](belgeler/rapor.pdf) | Üç sayfada öneri, karşılaştırma ve park geçişleri |

Harita ve ekran görüntülerindeki veriler © [OpenStreetMap katkıcıları](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · 1 Ocak 2027. [Leaflet 1.9.4 lisansı](vendor/LICENSE).
