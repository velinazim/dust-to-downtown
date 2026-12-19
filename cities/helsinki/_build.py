"""Builds cities/helsinki/city.json. Every date/figure is from research.md (sources listed there).
Run: python3 cities/helsinki/_build.py
Footprints of the 1550 town, the Vironniemi town, the Empire centre and the later districts are simplified
reconstructions (marked ≈ in research.md). Kluuvi bay and the Jätkäsaari harbour fill are timed_water "fill" sheets."""
import json, math, os

T = lambda en, tr: {"en": en, "tr": tr}
HERE = os.path.dirname(os.path.abspath(__file__))
LAT0 = 60.17
KX, KY = 111.32 * math.cos(math.radians(LAT0)), 110.574


def L(pts):
    return [[round(a, 5), round(b, 5)] for a, b in pts]


def oval(c, a_m, b_m, rot_deg=0, n=16):
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n; x, y = a_m * math.cos(t), b_m * math.sin(t)
        r = math.radians(rot_deg); x, y = x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)
        out.append((c[0] + y / 1000 / KY, c[1] + x / 1000 / KX))
    return out


def rect(s, w, n, e):
    return [(s, w), (s, e), (n, e), (n, w)]


# ------------------------------------------------------------------ sourced points (research.md "Coordinates")
RAPIDS = (60.21633, 24.98100)      # AUK
CATHEDRAL = (60.17028, 24.95222)   # CATH
SUOMENLINNA = (60.14361, 24.98444) # SUO
STATION = (60.17194, 24.94139)     # CST
OODI = (60.1738, 24.9381)          # OODI
PITKA = (60.17639, 24.95000)       # PIT
ULLANLINNA = (60.15833, 24.94722)  # ULL
KALASATAMA = (60.18472, 24.98056)  # KSA
JATKA = (60.15524, 24.91171)       # JAT
# ≈ placements (research.md)
OLDTOWN = (60.2150, 24.9765)       # ≈ the 1550 town, west of the rapids
MANOR = (60.2170, 24.9790)         # ≈ Kuninkaankartanonsaari
SENATE_SQ = (60.1694, 24.9525)
SENATE = (60.1690, 24.9540)
UNIVERSITY = (60.1693, 24.9497)
ULRIKA = (60.1695, 24.9512)
MARKET = (60.1675, 24.9530)
USPENSKI = (60.1684, 24.9598)
STADIUM = (60.1870, 24.9271)
FINLANDIA = (60.1757, 24.9335)
ATENEUM = (60.1700, 24.9443)
KAMPPI = (60.1685, 24.9320)
KALLIO = (60.1840, 24.9500)
PASILA = (60.1985, 24.9330)
ITAKESKUS = (60.2100, 25.0800)
VUOSAARI = (60.2240, 25.1900)
KAPYLA = (60.2120, 24.9530)
TOOLO = (60.1830, 24.9230)
KRUUNU = (60.1725, 24.9560)
KAISANIEMI = (60.1745, 24.9460)


# ------------------------------------------------------------------ timeline
def seg(frm, to, sec, era, title=None, sub=None, cam=None, chapter=None, pop=True):
    d = {"from": frm, "to": to, "seconds": sec, "era": era, "city_name": T("Helsinki", "Helsinki")}
    if title: d["title"] = title; d["sub"] = sub
    if pop: d["population"] = [P(frm), P(to)]
    if cam: d["camera"] = {"center": [cam[0], cam[1]], "dist_km": cam[2]}
    if chapter: d["chapter"] = chapter
    return d


SWE = T("Swedish Realm", "İsveç Krallığı"); RUS = T("Grand Duchy of Finland", "Finlandiya Büyük Dükalığı")
IND = T("Independent Finland", "Bağımsız Finlandiya"); TODAY = T("Today", "Bugün")

# sourced anchors (year, people) — research.md "Population"; log-interpolated between them.
ANCH = [(1550, 800), (1695, 2000), (1697, 1720), (1722, 800), (1747, 1375), (1810, 4065), (1830, 11100), (1850, 20700),
        (1860, 22228), (1882, 45919), (1890, 61530), (1896, 77484), (1900, 93600), (1904, 111654), (1919, 187544),
        (1930, 205833), (1940, 250000), (1945, 276000), (1945.99, 276000), (1946, 327000), (1950, 368519), (1960, 425000),
        (1973, 510614), (1995, 515765), (2001, 559718), (2012, 596233), (2017, 635000), (2019, 650000), (2025, 694392),
        (2026, 700000)]


def P(y):
    y = max(y, 1550)
    for (y0, p0), (y1, p1) in zip(ANCH, ANCH[1:]):
        if y0 <= y <= y1:
            u = (y - y0) / (y1 - y0) if y1 > y0 else 0
            v = math.exp(math.log(p0) + (math.log(p1) - math.log(p0)) * u)
            return int(round(v, -1 if v < 10000 else (-2 if v < 100000 else -3)))
    raise ValueError(y)


S = [
 seg(1540, 1549.9, 9, SWE, T("Rapids at the River Mouth", "Nehir Ağzındaki Çağlayan"),
     T("Before 1550: the farm village of Forsby stands by the rapids at the mouth of the Vantaa",
       "1550'den önce: Vantaa'nın ağzındaki çağlayanın yanında Forsby köyü vardır"),
     cam=(60.2140, 24.9780, 3.2), pop=False),
 seg(1550, 1568.9, 14, SWE, T("Helsingfors Is Founded", "Helsingfors Kuruluyor"),
     T("12 June 1550: Gustav Vasa founds a town here to rival Tallinn; about 800 people move in",
       "12 Haziran 1550: Gustav Vasa, Tallinn'e rakip bir kasaba kurar; yaklaşık 800 kişi taşınır"),
     cam=(60.2145, 24.9770, 2.8), chapter=T("Founded at the Rapids", "Çağlayanda Kuruluş")),
 seg(1569, 1569.9, 11, SWE, T("A Town of Wood", "Ahşap Bir Kasaba"),
     T("1569: the town gets its charter; it is about 800 by 200 metres, all of wood",
       "1569: kasaba imtiyazlarını alır; yaklaşık 800'e 200 metre, tamamen ahşap"),
     cam=(60.2150, 24.9765, 2.6)),
 seg(1570, 1615.9, 12, SWE, T("Fire and Hard Times", "Yangın ve Zor Yıllar"),
     T("1570: fire; by the 1570s trade has slumped and houses stand empty",
       "1570: yangın; 1570'lerde ticaret çöker, evler boş kalır"),
     cam=(60.2140, 24.9770, 3.2)),
 seg(1616, 1639.9, 7, SWE, cam=(60.1950, 24.9680, 8.0)),
 seg(1640, 1653.9, 14, SWE, T("A New Site: Vironniemi", "Yeni Yer: Vironniemi"),
     T("1640: the town moves 5 km south to the Vironniemi headland, for a deeper harbour",
       "1640: kasaba daha derin bir liman için 5 km güneye, Vironniemi burnuna taşınır"),
     cam=(60.1705, 24.9545, 3.0), chapter=T("Vironniemi", "Vironniemi")),
 seg(1654, 1694.9, 12, SWE, T("The Fire of 1654", "1654 Yangını"),
     T("5 August 1654: fire destroys about three quarters of the town's buildings",
       "5 Ağustos 1654: yangın kasabadaki binaların yaklaşık dörtte üçünü yok eder"),
     cam=(60.1705, 24.9540, 2.6)),
 seg(1695, 1709.9, 12, SWE, T("The Great Famine", "Büyük Kıtlık"),
     T("1695–1697: famine; about 14% of the town's roughly 2,000 people die",
       "1695–1697: kıtlık; kasabanın yaklaşık 2.000 kişisinin %14 kadarı ölür"),
     cam=(60.1700, 24.9545, 3.0)),
 seg(1710, 1712.9, 12, SWE, T("Plague", "Veba"),
     T("1710: plague kills the greater part of the town's inhabitants",
       "1710: veba kasaba halkının büyük kısmını öldürür"),
     cam=(60.1700, 24.9540, 2.8)),
 seg(1713, 1721.9, 13, SWE, T("Burned in the Great War", "Büyük Savaşta Yakıldı"),
     T("May 1713: retreating Swedish troops burn the town; rebuilding starts after the 1721 peace",
       "Mayıs 1713: geri çekilen İsveç birlikleri kasabayı yakar; 1721 barışından sonra yeniden inşa"),
     cam=(60.1700, 24.9540, 3.2), chapter=T("War and the Sea Fortress", "Savaş ve Deniz Kalesi")),
 seg(1722, 1747.9, 11, SWE, T("Rebuilding", "Yeniden İnşa"),
     T("1722: only about 800 people; 1727: a church on the Great Square; 1743: the herring fair",
       "1722: yalnızca 800 kadar kişi; 1727: Büyük Meydan'da bir kilise; 1743: ringa panayırı"),
     cam=(60.1695, 24.9520, 3.0)),
 seg(1748, 1756.9, 14, SWE, T("Sveaborg", "Sveaborg"),
     T("January 1748: Sweden begins the sea fortress of Sveaborg on the islands off the town",
       "Ocak 1748: İsveç, kasabanın açığındaki adalarda Sveaborg deniz kalesine başlar"),
     cam=(60.1540, 24.9720, 6.0)),
 seg(1757, 1787.9, 12, SWE, T("A Fortress Town", "Bir Kale Kasabası"),
     T("Up to 6,000–8,000 builders work on the fortress; the town's population triples",
       "Kalede 6.000–8.000'e varan işçi çalışır; kasabanın nüfusu üçe katlanır"),
     cam=(60.1470, 24.9800, 3.8)),
 seg(1788, 1807.9, 7, SWE, cam=(60.1600, 24.9620, 6.0)),
 seg(1808, 1808.95, 14, SWE, T("The Finnish War", "Fin Savaşı"),
     T("1808: Russia takes the town; Sveaborg surrenders on 3 May; a fire burns a quarter of the town",
       "1808: Rusya kasabayı alır; Sveaborg 3 Mayıs'ta teslim olur; yangın kasabanın çeyreğini yakar"),
     cam=(60.1600, 24.9650, 6.5)),
 seg(1809, 1811.9, 10, RUS, T("A Grand Duchy", "Bir Büyük Dükalık"),
     T("1809: Finland becomes a Grand Duchy of the Russian Empire; 1810: about 4,000 people",
       "1809: Finlandiya, Rus İmparatorluğu'nun Büyük Dükalığı olur; 1810: yaklaşık 4.000 kişi"),
     cam=(60.1690, 24.9520, 4.0)),
 seg(1812, 1817.9, 14, RUS, T("A New Capital", "Yeni Başkent"),
     T("1812: Helsinki becomes the capital; Ehrenström's plan lays out a new stone city",
       "1812: Helsinki başkent olur; Ehrenström'ün planı yeni bir taş şehir çizer"),
     cam=(60.1690, 24.9500, 3.2), chapter=T("Capital of the Grand Duchy", "Büyük Dükalığın Başkenti")),
 seg(1818, 1829.9, 13, RUS, T("Senate Square", "Senato Meydanı"),
     T("From 1818: Engel builds the Senate; the old church on the Great Square is pulled down",
       "1818'den itibaren: Engel Senato binasını yapar; Büyük Meydan'daki eski kilise yıkılır"),
     cam=(60.1695, 24.9525, 2.2)),
 seg(1830, 1847.9, 13, RUS, T("St Nicholas' Church", "Aziz Nikolaos Kilisesi"),
     T("1830: work starts on St Nicholas' Church; the university's main building opens in 1832",
       "1830: Aziz Nikolaos Kilisesi'nin yapımı başlar; üniversitenin ana binası 1832'de açılır"),
     cam=(60.1700, 24.9515, 2.2)),
 seg(1848, 1851.9, 12, RUS, T("Draining Kluuvi Bay", "Kluuvi Koyu Kurutuluyor"),
     T("1849: a dam and a pump empty Kluuvi bay; its basin is filled with sand",
       "1849: bir set ve pompa Kluuvi koyunu boşaltır; çukur kumla doldurulur"),
     cam=(60.1720, 24.9465, 2.6)),
 seg(1852, 1854.9, 12, RUS, T("The Church Is Finished", "Kilise Tamamlanıyor"),
     T("15 February 1852: St Nicholas' Church is inaugurated after 22 years of work",
       "15 Şubat 1852: Aziz Nikolaos Kilisesi 22 yıllık çalışmanın ardından açılır"),
     cam=(60.1702, 24.9522, 2.0)),
 seg(1855, 1855.95, 12, RUS, T("Sveaborg Under Fire", "Sveaborg Ateş Altında"),
     T("9–10 August 1855: an Anglo-French fleet shells Sveaborg for 47 hours",
       "9–10 Ağustos 1855: bir İngiliz-Fransız filosu Sveaborg'u 47 saat bombalar"),
     cam=(60.1500, 24.9760, 5.0)),
 seg(1856, 1861.9, 7, RUS, cam=(60.1680, 24.9480, 4.5)),
 seg(1862, 1867.9, 13, RUS, T("The Railway Arrives", "Demiryolu Geliyor"),
     T("1862: the first railway, to Hämeenlinna, starts from a station on the dried bay",
       "1862: Hämeenlinna'ya giden ilk demiryolu, kurutulan koydaki istasyondan başlar"),
     cam=(60.1740, 24.9420, 3.2), chapter=T("Railways and Industry", "Demiryolu ve Sanayi")),
 seg(1868, 1869.9, 12, RUS, T("Uspenski Cathedral", "Uspenski Katedrali"),
     T("1868: the Orthodox Uspenski Cathedral is completed on the hill of Katajanokka",
       "1868: Ortodoks Uspenski Katedrali Katajanokka tepesinde tamamlanır"),
     cam=(60.1684, 24.9590, 2.4)),
 seg(1870, 1886.9, 12, RUS, T("Factories and Workers", "Fabrikalar ve İşçiler"),
     T("1870: a railway to St Petersburg; industry grows at Sörnäinen, workers settle in Kallio",
       "1870: St. Petersburg demiryolu; Sörnäinen'de sanayi büyür, işçiler Kallio'ya yerleşir"),
     cam=(60.1800, 24.9580, 5.0)),
 seg(1887, 1899.9, 11, RUS, T("The Ateneum", "Ateneum"),
     T("1887: the Ateneum rises on Railway Square; by 1890 the city has 61,530 people",
       "1887: Ateneum Demiryolu Meydanı'nda yükselir; 1890'da şehirde 61.530 kişi yaşar"),
     cam=(60.1705, 24.9440, 2.6)),
 seg(1900, 1911.9, 12, RUS, T("Electric Trams", "Elektrikli Tramvay"),
     T("1900: electric trams start running; the city has about 93,600 people",
       "1900: elektrikli tramvaylar çalışmaya başlar; şehirde yaklaşık 93.600 kişi yaşar"),
     cam=(60.1720, 24.9450, 6.0)),
 seg(1912, 1912.9, 12, RUS, T("The Long Bridge", "Uzun Köprü"),
     T("1912: a stone Long Bridge replaces the wooden ones that crossed here since 1651",
       "1912: 1651'den beri buradaki ahşap köprülerin yerini taş Uzun Köprü alır"),
     cam=(60.1765, 24.9500, 2.4)),
 seg(1913, 1916.9, 12, RUS, T("The West Harbour", "Batı Limanı"),
     T("1913: work starts on a new harbour, filling the sea around the Jätkäsaari islands",
       "1913: Jätkäsaari adaları çevresindeki deniz doldurularak yeni bir limanın yapımı başlar"),
     cam=(60.1580, 24.9200, 3.6)),
 seg(1917, 1918.9, 13, IND, T("Independence", "Bağımsızlık"),
     T("1917: Finland becomes independent; 13 April 1918: German troops take the city from the Reds",
       "1917: Finlandiya bağımsız olur; 13 Nisan 1918: Alman birlikleri şehri Kızıllardan alır"),
     cam=(60.1700, 24.9480, 6.0), chapter=T("Independent Finland", "Bağımsız Finlandiya")),
 seg(1919, 1929.9, 13, IND, T("Central Station", "Merkez İstasyonu"),
     T("1919: Eliel Saarinen's granite Central Station opens; the city has 187,544 people",
       "1919: Eliel Saarinen'in granit Merkez İstasyonu açılır; şehirde 187.544 kişi yaşar"),
     cam=(60.1722, 24.9414, 2.4)),
 seg(1930, 1937.9, 9, IND, T("200,000 People", "200.000 İnsan"),
     T("1930: the city reaches 200,000 people; new stone blocks fill Töölö",
       "1930: şehir 200.000 kişiye ulaşır; Töölö yeni taş bloklarla dolar"),
     cam=(60.1800, 24.9350, 7.0)),
 seg(1938, 1938.95, 12, IND, T("The Olympic Stadium", "Olimpiyat Stadı"),
     T("1934–1938: a stadium with a 72-metre tower is built for the 1940 Games",
       "1934–1938: 1940 Oyunları için 72 metrelik kuleli bir stat inşa edilir"),
     cam=(60.1870, 24.9275, 2.6)),
 seg(1939, 1943.9, 12, IND, T("The Winter War", "Kış Savaşı"),
     T("30 November 1939: the Soviet Union attacks Finland and Helsinki is bombed",
       "30 Kasım 1939: Sovyetler Birliği Finlandiya'ya saldırır, Helsinki bombalanır"),
     cam=(60.1720, 24.9500, 9.0), chapter=T("War and the Olympics", "Savaş ve Olimpiyatlar")),
 seg(1944, 1945.9, 13, IND, T("The Great Raids", "Büyük Hava Saldırıları"),
     T("February 1944: three great air raids; only 530 of some 16,500 bombs hit the inner city",
       "Şubat 1944: üç büyük hava saldırısı; 16.500 kadar bombanın yalnızca 530'u şehir merkezine düşer"),
     cam=(60.1650, 24.9600, 12.0)),
 seg(1946, 1951.9, 13, IND, T("Greater Helsinki", "Büyük Helsinki"),
     T("1946: the city's area grows fivefold, and 51,000 new residents join it",
       "1946: şehrin yüzölçümü beş katına çıkar ve 51.000 yeni sakin katılır"),
     cam=(60.2100, 24.9700, 24.0)),
 seg(1952, 1952.95, 13, IND, T("The 1952 Olympics", "1952 Olimpiyatları"),
     T("19 July 1952: the Summer Olympics open with 69 nations; athletes live in Käpylä",
       "19 Temmuz 1952: Yaz Olimpiyatları 69 ülkeyle açılır; sporcular Käpylä'da kalır"),
     cam=(60.1980, 24.9400, 6.0)),
 seg(1953, 1966.9, 11, IND, T("Forest Suburbs", "Orman Banliyöleri"),
     T("From the 1960s: new suburbs rise in the east; Helsinki passes half a million people",
       "1960'lardan itibaren: doğuda yeni banliyöler yükselir; Helsinki yarım milyonu geçer"),
     cam=(60.2050, 25.0300, 18.0), chapter=T("Suburbs and the Metro", "Banliyöler ve Metro")),
 seg(1967, 1972.9, 12, IND, T("Finlandia Hall", "Finlandia Salonu"),
     T("2 December 1971: Alvar Aalto's white Finlandia Hall is completed by Töölö Bay",
       "2 Aralık 1971: Alvar Aalto'nun beyaz Finlandia Salonu Töölö Koyu kıyısında tamamlanır"),
     cam=(60.1757, 24.9340, 2.6)),
 seg(1973, 1981.9, 11, IND, T("East Pasila", "Doğu Pasila"),
     T("1970s–1980s: a new district, East Pasila, is built beside the rail yard",
       "1970'ler–1980'ler: demiryolu sahasının yanında yeni bir semt, Doğu Pasila kurulur"),
     cam=(60.1985, 24.9360, 4.0)),
 seg(1982, 1990.9, 13, IND, T("The Metro", "Metro"),
     T("1982: the Metro opens between Hakaniemi and Itäkeskus; it reaches Kamppi in 1983",
       "1982: metro Hakaniemi ile Itäkeskus arasında açılır; 1983'te Kamppi'ye ulaşır"),
     cam=(60.2060, 25.0100, 12.0)),
 seg(1991, 2007.9, 12, TODAY, T("World Heritage", "Dünya Mirası"),
     T("1991: Suomenlinna becomes a UNESCO World Heritage Site; 2000: European Capital of Culture",
       "1991: Suomenlinna UNESCO Dünya Mirası olur; 2000: Avrupa Kültür Başkenti"),
     cam=(60.1460, 24.9840, 3.8), chapter=T("Helsinki Today", "Bugünün Helsinki'si")),
 seg(2008, 2009.9, 12, TODAY, T("The Harbours Move Out", "Limanlar Taşınıyor"),
     T("November 2008: the cargo port moves to Vuosaari, freeing Jätkäsaari and Kalasatama",
       "Kasım 2008: yük limanı Vuosaari'ye taşınır; Jätkäsaari ve Kalasatama boşalır"),
     cam=(60.1800, 25.0300, 16.0)),
 seg(2010, 2017.9, 12, TODAY, T("New Waterfronts", "Yeni Kıyılar"),
     T("From 2010: homes on Jätkäsaari, towers at Kalasatama; 2017: the West Metro opens",
       "2010'dan itibaren: Jätkäsaari'de konutlar, Kalasatama'da kuleler; 2017: Batı Metrosu açılır"),
     cam=(60.1700, 24.9450, 7.5)),
 seg(2018, 2019.9, 12, TODAY, T("Oodi", "Oodi"),
     T("5 December 2018: the Oodi central library opens; 2019: the Tripla mall at Pasila",
       "5 Aralık 2018: Oodi merkez kütüphanesi açılır; 2019: Pasila'da Tripla alışveriş merkezi"),
     cam=(60.1765, 24.9380, 3.0)),
 seg(2020, 2026, 18, TODAY, T("Helsinki Today", "Bugünün Helsinki'si"),
     T("August 2026: the city passes 700,000 people; 1.6 million live in the Helsinki Region",
       "Ağustos 2026: şehir 700.000 kişiyi geçer; Helsinki Bölgesi'nde 1,6 milyon kişi yaşar"),
     cam=(60.1900, 24.9750, 26.0)),
]

for s_ in S: s_["seconds"] = round(s_["seconds"] * 0.96 * 2) / 2   # pace to ~9 min

# ------------------------------------------------------------------ geography of growth (≈ reconstructions, research.md)
OLD1550 = oval(OLDTOWN, 400, 100, rot_deg=35, n=14)
VIRO = [(60.1683, 24.9478), (60.1682, 24.9575), (60.1700, 24.9605), (60.1735, 24.9598), (60.1740, 24.9510),
        (60.1722, 24.9472)]
TOWN1750 = [(60.1672, 24.9448), (60.1668, 24.9585), (60.1690, 24.9620), (60.1745, 24.9612), (60.1752, 24.9500),
            (60.1725, 24.9450)]
FIRE1808 = oval((60.1695, 24.9515), 230, 160, n=12)
SQ = rect(60.1688, 24.9515, 60.1700, 24.9535)
ESPL = rect(60.1667, 24.9440, 60.1675, 24.9520)
MKT = rect(60.1668, 24.9522, 60.1683, 24.9545)
EMPIRE = [(60.1640, 24.9390), (60.1640, 24.9600), (60.1670, 24.9640), (60.1760, 24.9640), (60.1765, 24.9480),
          (60.1700, 24.9390)]
KLUUVI_BAY = [(60.1769, 24.9446), (60.1767, 24.9488), (60.1756, 24.9490), (60.1732, 24.9482), (60.1712, 24.9472), (60.1696, 24.9464),
              (60.1688, 24.9452), (60.1694, 24.9434), (60.1712, 24.9440), (60.1735, 24.9443), (60.1752, 24.9440)]
WEST1850 = [(60.1630, 24.9260), (60.1640, 24.9390), (60.1700, 24.9390), (60.1725, 24.9370), (60.1720, 24.9260)]
KATAJA = [(60.1660, 24.9615), (60.1665, 24.9760), (60.1705, 24.9760), (60.1712, 24.9620)]
OBS = oval((60.1625, 24.9545), 170, 120, n=10)
SOUTH = [(60.1545, 24.9280), (60.1545, 24.9520), (60.1600, 24.9560), (60.1645, 24.9520), (60.1640, 24.9280)]
KALLIO_P = [(60.1775, 24.9420), (60.1780, 24.9640), (60.1870, 24.9700), (60.1920, 24.9600), (60.1910, 24.9420)]
SORN = [(60.1800, 24.9650), (60.1810, 24.9820), (60.1900, 24.9820), (60.1880, 24.9690)]
TOOLO_P = [(60.1760, 24.9120), (60.1770, 24.9300), (60.1850, 24.9310), (60.1950, 24.9250), (60.1940, 24.9100),
           (60.1850, 24.9050)]
STADIUM_P = oval(STADIUM, 200, 150, n=10)
INNER = [(60.1500, 24.8700), (60.2300, 24.8700), (60.2350, 25.0300), (60.1950, 25.0400), (60.1600, 25.0100)]
CORE_HULL = [(60.1540, 24.9050), (60.1960, 24.9050), (60.1960, 24.9830), (60.1640, 24.9800), (60.1540, 24.9550)]
POST46 = [(60.1400, 24.7800), (60.2950, 24.7800), (60.3050, 25.1000), (60.2550, 25.2100), (60.1900, 25.2100),
          (60.1750, 25.0500)]
EAST = [(60.1950, 25.0350), (60.2450, 25.0350), (60.2500, 25.1600), (60.2150, 25.1700), (60.1950, 25.1000)]
OUTER = [(60.1300, 24.7050), (60.3250, 24.7050), (60.3250, 25.2450), (60.1700, 25.2450), (60.1300, 25.1000)]
CENTRAL_PARK = [(60.1900, 24.9200), (60.1920, 24.9280), (60.2100, 24.9250), (60.2500, 24.9250), (60.2600, 24.9150),
                (60.2400, 24.9050), (60.2100, 24.9080)]
AIRPORT = rect(60.3000, 24.9200, 60.3300, 25.0000)
KAIVO = [(60.1545, 24.9520), (60.1550, 24.9600), (60.1590, 24.9620), (60.1600, 24.9560)]
HIETANIEMI = oval((60.1720, 24.9180), 350, 250, n=10)
TOOLONLAHTI_PARK = oval((60.1800, 24.9370), 250, 180, n=10)
JATKA_P = [(60.1520, 24.9060), (60.1505, 24.9160), (60.1560, 24.9220), (60.1600, 24.9170), (60.1590, 24.9070)]
SVEA = oval(SUOMENLINNA, 650, 300, rot_deg=80, n=14)
PASILA_E = oval((60.1990, 24.9380), 500, 330, n=12)
KSA_LAND = [(60.1815, 24.9720), (60.1820, 24.9860), (60.1905, 24.9860), (60.1900, 24.9720)]
KALASATAMA_P = oval((60.1860, 24.9790), 450, 300, rot_deg=60, n=12)


def D(name, style, poly, frm, to, dens, grain, grow, **kw):
    d = {"name": name, "style": style, "poly": L(poly), "from": frm, "to": to, "density": dens, "grain_m": grain,
         "grow_from": list(grow)}
    d.update(kw); return d


districts = [
 D("Helsingfors 1550 (≈)", "medieval", OLD1550, 1550.4, 1562, 0.55, 40, OLDTOWN, fade=[1640, 1660, 0.03]),
 D("Vironniemi town 1640 (≈)", "medieval", VIRO, 1640.4, 1652, 0.55, 45, (60.1705, 24.9530)),
 D("Town rebuilt after 1654 (≈)", "medieval", VIRO, 1655, 1680, 0.6, 45, (60.1705, 24.9530)),
 D("Town rebuilt after 1721 (≈)", "medieval", TOWN1750, 1721.5, 1747, 0.6, 45, (60.1705, 24.9530),
   holes=[L(rect(60.1688, 24.9505, 60.1700, 24.9520))]),
 D("Sveaborg (≈)", "stone", SVEA, 1748.3, 1790, 0.45, 55, SUOMENLINNA),
 D("Town after 1808 (≈)", "medieval", FIRE1808, 1809, 1811, 0.45, 45, (60.1695, 24.9515)),
 D("Empire centre, 1812 plan (≈)", "stone", EMPIRE, 1812.5, 1850, 0.75, 55, SENATE_SQ, grid_deg=0,
   holes=[L(SQ), L(ESPL), L(MKT)]),
 D("Kluuvi and Kamppi (≈)", "stone", WEST1850, 1850, 1895, 0.7, 60, (60.1690, 24.9380), grid_deg=0),
 D("Sörnäinen industry (≈)", "industrial", SORN, 1865, 1900, 0.6, 80, (60.1850, 24.9720)),
 D("Kallio workers' houses (≈)", "victorian", KALLIO_P, 1870, 1900, 0.55, 60, KALLIO),
 D("Ullanlinna and Punavuori (≈)", "stone", SOUTH, 1880, 1915, 0.75, 60, (60.1610, 24.9400), grid_deg=0, holes=[L(OBS)]),
 D("Katajanokka (≈)", "stone", KATAJA, 1890, 1912, 0.7, 60, (60.1680, 24.9680), holes=[L(oval(USPENSKI, 70, 50, n=8))]),
 D("Kallio in stone (≈)", "stone", KALLIO_P, 1905, 1930, 0.75, 60, KALLIO, grid_deg=0),
 D("West Harbour (≈)", "industrial", JATKA_P, 1926, 1940, 0.5, 90, JATKA),
 D("Töölö (≈)", "stone", TOOLO_P, 1910, 1940, 0.7, 60, TOOLO, holes=[L(STADIUM_P)]),
 D("Inner suburbs 1915–1955 (≈)", "suburb", INNER, 1915, 1955, 0.6, 85, (60.1800, 24.9500),
   holes=[L(CORE_HULL), L(CENTRAL_PARK)]),
 D("Greater Helsinki 1946–1985 (≈)", "suburb", POST46, 1946.2, 1985, 0.55, 140, (60.2000, 24.9600),
   holes=[L(INNER), L(CENTRAL_PARK), L(EAST)]),
 D("East Helsinki suburbs (≈)", "modern", EAST, 1960, 1990, 0.5, 110, ITAKESKUS),
 D("Region 1965–2015 (≈)", "suburb", OUTER, 1965, 2015, 0.4, 200, (60.2000, 24.9600),
   holes=[L(POST46), L(AIRPORT)]),
 D("East Pasila (≈)", "modern", PASILA_E, 1972, 1988, 0.5, 90, PASILA),
 D("Jätkäsaari (≈)", "modern", JATKA_P, 2010, 2025, 0.6, 80, JATKA),
 D("Kalasatama (≈)", "highrise", KALASATAMA_P, 2010, 2026, 0.4, 100, KALASATAMA),
]

landmarks = [
 {"type": "church", "name": T("Ulrika Eleonora Church", "Ulrika Eleonora Kilisesi"), "at": list(ULRIKA), "built": 1727.3,
  "removed": 1827, "rise_s": 4, "size_m": [36, 16, 14], "scale": 1.4, "rot_deg": 90,
  "colors": {"wall": "#9b6a4a", "roof": "#5a4a40"}},
 {"type": "fort", "name": T("Sveaborg", "Sveaborg"), "at": [60.1460, 24.9830], "built": 1748.3, "rise_s": 10,
  "size_m": [260, 160, 14], "scale": 1.3, "rot_deg": 80, "colors": {"wall": "#b7aa95", "roof": "#6f6a62"}},
 {"type": "palace", "name": T("Senate", "Senato"), "at": list(SENATE), "built": 1818.3, "rise_s": 8,
  "size_m": [90, 60, 18], "rot_deg": 90, "colors": {"wall": "#e7cf9b", "roof": "#6d7477"}},
 {"type": "palace", "name": T("University main building", "Üniversite ana binası"), "at": list(UNIVERSITY), "built": 1828.5,
  "rise_s": 8, "size_m": [90, 55, 18], "rot_deg": 90, "colors": {"wall": "#e7cf9b", "roof": "#6d7477"}},
 {"type": "domechurch", "name": T("St Nicholas' Church", "Aziz Nikolaos Kilisesi"), "at": list(CATHEDRAL), "built": 1830.3,
  "rise_s": 30, "size_m": [70, 70, 62], "scale": 1.3, "colors": {"wall": "#f2efe6", "roof": "#4f8f74", "lantern": True}},
 {"type": "cathedral", "name": T("Uspenski Cathedral", "Uspenski Katedrali"), "at": list(USPENSKI), "built": 1864.5,
  "rise_s": 14, "size_m": [70, 35, 40], "scale": 1.3, "rot_deg": 90, "colors": {"wall": "#9a4a3a", "roof": "#4f7f68"}},
 {"type": "station", "name": T("First railway station", "İlk tren istasyonu"), "at": [60.1712, 24.9425], "built": 1862.1,
  "removed": 1915, "rise_s": 4, "size_m": [90, 25, 12], "scale": 1.3, "colors": {"wall": "#d8c7a4", "roof": "#6d6d6d"}},
 {"type": "station", "name": T("Central Station", "Merkez İstasyonu"), "at": list(STATION), "built": 1915.5, "rise_s": 10,
  "size_m": [140, 60, 20], "scale": 1.3, "colors": {"wall": "#b9b2a5", "roof": "#3f6f62"}},
 {"type": "clocktower", "name": T("Central Station clock tower", "Merkez İstasyonu saat kulesi"), "at": [60.17165, 24.9422],
  "built": 1916.5, "rise_s": 6, "size_m": [12, 12, 48], "scale": 1.3, "colors": {"wall": "#b9b2a5", "roof": "#3f6f62"}},
 {"type": "box", "name": T("Ateneum", "Ateneum"), "at": list(ATENEUM), "built": 1886.0, "rise_s": 6,
  "size_m": [80, 45, 20], "scale": 1.3, "colors": {"wall": "#e3d6bd", "roof": "#6d7477"}},
 {"type": "stadium", "name": T("Olympic Stadium", "Olimpiyat Stadı"), "at": list(STADIUM), "built": 1934.5, "rise_s": 8,
  "size_m": [240, 170, 25], "scale": 1.3, "colors": {"wall": "#ece9e2", "roof": "#8f9497"}},
 {"type": "tower", "name": T("Stadium tower", "Stat kulesi"), "at": [60.1862, 24.9282], "built": 1936.5, "rise_s": 6,
  "size_m": [10, 10, 72], "scale": 1.2, "colors": {"wall": "#f2f0ea", "roof": "#c9c6bd"}},
 {"type": "box", "name": T("Finlandia Hall", "Finlandia Salonu"), "at": list(FINLANDIA), "built": 1968.0, "rise_s": 8,
  "size_m": [160, 50, 25], "scale": 1.3, "rot_deg": 75, "colors": {"wall": "#f6f5f0", "roof": "#2c2c2c"}},
 {"type": "box", "name": T("Oodi library", "Oodi kütüphanesi"), "at": list(OODI), "built": 2017.0, "rise_s": 6,
  "size_m": [120, 40, 18], "scale": 1.3, "rot_deg": 0, "colors": {"wall": "#c8a477", "roof": "#dfe6e8"}},
 {"type": "box", "name": T("Tripla", "Tripla"), "at": [60.1985, 24.9310], "built": 2018.0, "rise_s": 6,
  "size_m": [300, 110, 30], "scale": 1.1, "rot_deg": 90, "colors": {"wall": "#9fa7ad", "roof": "#7d8387"}},
 {"type": "harbor", "name": T("Vuosaari Harbour", "Vuosaari Limanı"), "at": list(VUOSAARI), "built": 2007.0, "rise_s": 6,
  "size_m": [900, 400, 10], "colors": {"wall": "#8a8f92", "roof": "#c0502e"}},
]

bridges = [
 {"name": "Pitkäsilta (wooden)", "path": [[60.1757, 24.9530], [60.1784, 24.9530]], "built": 1651, "removed": 1911.5,
  "style": "wood", "width_m": 10},
 {"name": "Pitkäsilta (stone)", "path": [[60.1757, 24.9530], [60.1784, 24.9530]], "built": 1911.6, "style": "stone",
  "width_m": 20},
]

roads = [
 {"name": "Railway to Hämeenlinna (≈ line)", "path": L([(60.1728, 24.9410), (60.1790, 24.9380), (60.1870, 24.9350),
  (60.1990, 24.9345), (60.2150, 24.9370), (60.2380, 24.9520), (60.2550, 24.9800), (60.2750, 25.0200), (60.2920, 25.0440),
  (60.3240, 25.0600)]), "from": 1861.5, "kind": "rail", "width_m": 14},
]

timed_water = [
 {"name": "Kluuvi bay (≈, filled; land by 1862)", "fill": True, "from": 1540, "to": 1861.5, "poly": L(KLUUVI_BAY)},
 {"name": "Jätkäsaari harbour fill (≈)", "fill": True, "from": 1540, "to": 1925, "poly": L(JATKA_P)},
 {"name": "Sörnäinen harbour fill (≈)", "fill": True, "from": 1540, "to": 1880, "poly": L(KSA_LAND)},
]

fires = [
 {"year": 1570.3, "poly": L(OLD1550), "duration_s": 6, "plumes": 5},
 {"year": 1654.6, "poly": L(VIRO), "duration_s": 7, "plumes": 7},
 {"year": 1713.4, "poly": L(VIRO), "duration_s": 7, "plumes": 7},
 {"year": 1808.85, "poly": L(FIRE1808), "duration_s": 6, "plumes": 5},
]
smoke = [
 {"at": [60.1450, 24.9840], "from": 1855.6, "to": 1855.75, "scale": 1.4},
 {"at": [60.1450, 24.9840], "from": 1808.1, "to": 1808.33, "scale": 1.0},
]


def lab(en, tr, at, frm=None, to=None, kind="place", now=None, lift=None):
    d = {"text": T(en, tr), "at": list(at), "kind": kind}
    if frm is not None: d["from"] = frm
    if to is not None: d["to"] = to
    if now: d["now"] = T(*now)
    if lift: d["lift_m"] = lift
    return d


labels = [
 lab("GULF OF FINLAND", "FİNLANDİYA KÖRFEZİ", (60.1250, 24.9500), kind="water", to=1640),
 lab("Forsby", "Forsby", OLDTOWN, 1540, 1549.9, lift=10),
 lab("Helsingfors", "Helsingfors", OLDTOWN, 1550, 1568.9, now=("Vanhakaupunki (Old Town)", "Vanhakaupunki (Eski Şehir)"),
     lift=15),
 lab("King's manor", "Kral çiftliği", MANOR, 1569, 1615.9, now=("Museum of Technology", "Teknoloji Müzesi"), lift=15),
 lab("Vironniemi", "Vironniemi", (60.1712, 24.9545), 1640, 1653.9, now=("Kruununhaka", "Kruununhaka"), lift=15),
 lab("Great Square", "Büyük Meydan", SENATE_SQ, 1722, 1747.9, now=("Senate Square", "Senato Meydanı"), lift=15),
 lab("Sveaborg", "Sveaborg", SUOMENLINNA, 1748, 1787.9, now=("Suomenlinna", "Suomenlinna"), lift=25),
 lab("Ulrikasborg", "Ulrikasborg", (60.1565, 24.9480), 1788, 1807.9, now=("Ullanlinna", "Ullanlinna"), lift=10),
 lab("Sveaborg", "Sveaborg", SUOMENLINNA, 1808, 1808.95, lift=25),
 lab("Fishing piers", "Balıkçı iskeleleri", MARKET, 1812, 1817.9, now=("Market Square", "Pazar Meydanı"), lift=10),
 lab("Senate", "Senato", SENATE, 1818, 1829.9, lift=30),
 lab("St Nicholas' Church", "Aziz Nikolaos Kilisesi", CATHEDRAL, 1830, 1847.9, now=("Helsinki Cathedral", "Helsinki Katedrali"),
     lift=70),
 lab("Kluuvi bay", "Kluuvi koyu", (60.1722, 24.9462), 1848, 1851.9, now=("Railway Square & Kaisaniemi", "Demiryolu Meydanı ve Kaisaniemi"),
     lift=10),
 lab("St Nicholas' Church", "Aziz Nikolaos Kilisesi", CATHEDRAL, 1852, 1854.9, lift=80),
 lab("Sveaborg", "Sveaborg", SUOMENLINNA, 1855, 1855.95, lift=25),
 lab("Railway station", "Tren istasyonu", (60.1712, 24.9425), 1862, 1867.9, lift=20),
 lab("Uspenski Cathedral", "Uspenski Katedrali", USPENSKI, 1868, 1869.9, lift=60),
 lab("Sörnäinen Harbour", "Sörnäinen Limanı", (60.1855, 24.9760), 1870, 1886.9, now=("Kalasatama", "Kalasatama"), lift=10),
 lab("Kallio", "Kallio", KALLIO, 1870, 1886.9, lift=10),
 lab("Ateneum", "Ateneum", ATENEUM, 1887, 1899.9, lift=35),
 lab("Kamppi barracks", "Kamppi kışlası", KAMPPI, 1900, 1911.9, now=("Kamppi bus station", "Kamppi otogarı"), lift=15),
 lab("Long Bridge (Pitkäsilta)", "Uzun Köprü (Pitkäsilta)", PITKA, 1912, 1912.9, lift=10),
 lab("Busholmen", "Busholmen", JATKA, 1913, 1916.9, now=("Jätkäsaari", "Jätkäsaari"), lift=10),
 lab("Suomenlinna", "Suomenlinna", SUOMENLINNA, 1917, 1918.9, lift=25),
 lab("Central Station", "Merkez İstasyonu", STATION, 1919, 1929.9, lift=60),
 lab("Töölö", "Töölö", TOOLO, 1930, 1937.9),
 lab("Olympic Stadium", "Olimpiyat Stadı", STADIUM, 1938, 1938.95, lift=90),
 lab("Senate Square", "Senato Meydanı", SENATE_SQ, 1939, 1945.9, lift=20),
 lab("Annexed in 1946", "1946'da katılan bölgeler", (60.2500, 25.0000), 1946, 1951.9, kind="region"),
 lab("Olympic Village, Käpylä", "Olimpiyat Köyü, Käpylä", KAPYLA, 1952, 1952.95, lift=10),
 lab("Olympic Stadium", "Olimpiyat Stadı", STADIUM, 1952, 1952.95, lift=90),
 lab("Itäkeskus", "Itäkeskus", ITAKESKUS, 1953, 1966.9),
 lab("Finlandia Hall", "Finlandia Salonu", FINLANDIA, 1967, 1972.9, lift=40),
 lab("East Pasila", "Doğu Pasila", (60.1990, 24.9390), 1973, 1981.9, lift=10),
 lab("Itäkeskus", "Itäkeskus", ITAKESKUS, 1982, 1990.9),
 lab("Hakaniemi", "Hakaniemi", (60.1790, 24.9510), 1982, 1990.9),
 lab("Suomenlinna", "Suomenlinna", SUOMENLINNA, 1991, 2007.9, lift=25),
 lab("Vuosaari Harbour", "Vuosaari Limanı", VUOSAARI, 2008, 2009.9, lift=20),
 lab("Jätkäsaari", "Jätkäsaari", JATKA, 2010, 2017.9),
 lab("Kalasatama", "Kalasatama", KALASATAMA, 2010, 2017.9),
 lab("Oodi", "Oodi", OODI, 2018, 2019.9, lift=30),
 lab("GULF OF FINLAND", "FİNLANDİYA KÖRFEZİ", (60.1150, 24.9700), 2020, kind="water"),
 lab("Kruununhaka", "Kruununhaka", KRUUNU, 2020),
 lab("Kallio", "Kallio", KALLIO, 2020),
 lab("Töölö", "Töölö", TOOLO, 2020),
 lab("Pasila", "Pasila", PASILA, 2020),
 lab("Kalasatama", "Kalasatama", KALASATAMA, 2020),
 lab("Jätkäsaari", "Jätkäsaari", JATKA, 2020),
 lab("Suomenlinna", "Suomenlinna", SUOMENLINNA, 2020),
 lab("Itäkeskus", "Itäkeskus", ITAKESKUS, 2020),
 lab("Vuosaari", "Vuosaari", VUOSAARI, 2020),
 lab("Vanhakaupunki", "Vanhakaupunki", RAPIDS, 2020),
]

N_YEARS = 2026 - 1550
city = {
 "slug": "helsinki", "seed": 1550, "long_ok": True,
 "name": T("Helsinki", "Helsinki"),
 "intro": T("", ""), "intro_seconds": 3,
 "cold_open": {"seconds": 7, "hold": 4.5,
               "kicker": T(f"{N_YEARS} years · from a wooden town to a Nordic capital",
                           f"{N_YEARS} yıl · ahşap bir kasabadan Kuzey'in başkentine"),
               "camera": {"center": [60.1680, 24.9500], "dist_km": 11.0}},
 "people_notes": True,
 "closing_question": T("When did your family's story in Helsinki begin?", "Ailenizin Helsinki hikâyesi hangi yıl başladı?"),
 "music": {"style": "eras"},
 "geo": {"bbox": [60.08, 24.68, 60.34, 25.26], "cell_m": 100, "core_bbox": [60.135, 24.89, 60.225, 25.0],
         "core_cell_m": 30, "rivers_keep": ["Vantaa", "Vantaanjoki"], "sea_level_m": 19.5},
 "view": {"azimuth_deg": 0, "pitch_deg": 46, "fov": 34},
 "render": {"vertical_exaggeration": 0.5},
 "segments": S,
 "districts": districts,
 "walls": [], "roads": roads, "bridges": bridges, "landmarks": landmarks, "fires": fires, "smoke": smoke,
 "timed_water": timed_water,
 "geo_edits": [{"op": "land", "poly": L(JATKA_P)}, {"op": "land", "poly": L(KSA_LAND)}],
 "open_spaces": [{"name": n, "poly": L(p)} for n, p in [
  ("Senate Square", SQ), ("Esplanadi (≈)", ESPL), ("Market Square (≈)", MKT), ("Observatory Hill (≈)", OBS),
  ("Kaivopuisto (≈)", KAIVO), ("Central Park (≈)", CENTRAL_PARK), ("Hietaniemi (≈)", HIETANIEMI),
  ("Töölö Bay park (≈)", TOOLONLAHTI_PARK), ("Helsinki Airport (≈)", AIRPORT)]],
 "labels": labels,
 "youtube": {
  "title": T("How a Small Wooden Town Became Helsinki (3D Timelapse)", "Küçük Ahşap Bir Kasaba Nasıl Helsinki Oldu? (3D Timelapse)"),
  "description": T(
   "In 1550 the Swedish king Gustav Vasa founded a small wooden town at the rapids of the Vantaa river, to rival "
   "Tallinn. Watch it fail, move to the Vironniemi headland in 1640, burn in 1654 and 1713, survive famine and plague, "
   "and grow beside the sea fortress of Sveaborg. Then the war of 1808, the new capital of 1812 with Engel's Senate "
   "Square and St Nicholas' Church, the draining of Kluuvi bay, the railway, Uspenski Cathedral, Kallio and the stone "
   "city; independence, Saarinen's Central Station, the Olympic Stadium, the raids of 1944, the annexation of 1946, the "
   "1952 Olympics, the suburbs, Finlandia Hall and the Metro; Jätkäsaari, Kalasatama and Oodi — up to more than "
   "700,000 people today, with the year and the population on screen.",
   "1550'de İsveç kralı Gustav Vasa, Tallinn'e rakip olsun diye Vantaa nehrinin çağlayanında küçük ahşap bir kasaba "
   "kurdu. Kasabanın tutunamayışını, 1640'ta Vironniemi burnuna taşınmasını, 1654 ve 1713'te yanmasını, kıtlık ve "
   "vebayı atlatmasını, Sveaborg deniz kalesinin yanında büyümesini izleyin. Ardından 1808 savaşı, Engel'in Senato "
   "Meydanı ve Aziz Nikolaos Kilisesi ile 1812'nin yeni başkenti, Kluuvi koyunun kurutulması, demiryolu, Uspenski "
   "Katedrali, Kallio ve taş şehir; bağımsızlık, Saarinen'in Merkez İstasyonu, Olimpiyat Stadı, 1944 saldırıları, 1946 "
   "ilhakı, 1952 Olimpiyatları, banliyöler, Finlandia Salonu ve metro; Jätkäsaari, Kalasatama ve Oodi — bugün "
   "700.000'i aşan nüfusa kadar; yıl ve nüfus ekranda."),
  "tags": ["helsinki history", "history of helsinki", "helsingfors", "suomenlinna", "3d timelapse", "city evolution",
           "how helsinki grew", "helsinki timelapse", "finland history", "senate square", "urban history"],
  "hashtags": ["#Helsinki", "#History", "#Timelapse"],
  "playlist": T("Cities of Europe", "Avrupa Şehirleri"),
  "thumb": {"line1": T("Helsinki", "Helsinki"), "line2": T("1550 → TODAY", "1550 → BUGÜN"),
            "line3": T("From a small wooden town to a capital", "Küçük ahşap bir kasabadan başkente"),
            "extra": "&pitch=32&az=0&cam=60.1620,24.9620,4.5", "style": "v3", "before_year": 1760,
            "hook": T("From a small wooden town", "Küçük ahşap bir kasabadan")},
 },
 "sources": [],
}
total = sum(s_["seconds"] for s_ in S) + city["cold_open"]["seconds"]
mins = round(total / 60)
city["intro"] = T(f"{N_YEARS} Years in {mins} Minutes", f"{mins} Dakikada {N_YEARS} Yıl")
city["sources"] = json.load(open(os.path.join(HERE, "_sources.json")))
json.dump(city, open(os.path.join(HERE, "city.json"), "w"), ensure_ascii=False, indent=1)
print("segments", len(S), "duration", total, "s =", f"{int(total) // 60}:{int(total) % 60:02d}")
