"""Builds cities/moscow/city.json. Every date/figure is from research.md (sources listed there).
Run: python3 cities/moscow/_build.py
Footprints of growth are simplified reconstructions (marked ≈); landmark points are Wikipedia infobox coordinates where
research.md says so, otherwise ≈ placements."""
import json, math, os

T = lambda en, tr: {"en": en, "tr": tr}
HERE = os.path.dirname(os.path.abspath(__file__))
LAT0 = 55.75
KX, KY = 111.32 * math.cos(math.radians(LAT0)), 111.2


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


# ------------------------------------------------------------------ points (research.md "Coordinates")
CITYPT = (55.75583, 37.61778)      # WP Moscow (north part of the Kremlin)
REDSQ = (55.75417, 37.62000)       # WP Red Square
ALEXG = (55.75250, 37.61389)       # WP Alexander Garden
BOLSHOI = (55.76028, 37.61861)     # WP Bolshoi Theatre
CHRIST = (55.74444, 37.60556)      # WP Cathedral of Christ the Saviour
LUZH = (55.71556, 37.55361)        # WP Luzhniki Stadium
MSU = (55.7031, 37.5303)           # WP MSU main building
OSTANK = (55.81972, 37.61167)      # WP Ostankino Tower
VOSTOK = (55.7497694, 37.5371389)  # WP Federation Tower
# ≈ placements (no coordinates on the pages opened)
KREM = (55.7515, 37.6175)          # ≈ middle of the Kremlin
DORM = (55.7510, 37.6170)          # ≈ Dormition Cathedral
IVAN = (55.7506, 37.6178)          # ≈ Ivan the Great Bell Tower
BASIL = (55.7525, 37.6231)         # ≈ St Basil's, south end of Red Square
KAZAN = (55.7553, 37.6193)         # ≈ Kazan Cathedral, north-east corner of Red Square
RESURR = (55.7557, 37.6183)        # ≈ Resurrection Gate
MAUS = (55.7537, 37.6199)          # ≈ Lenin Mausoleum
GUM = (55.7547, 37.6215)           # ≈ GUM
HISTMUS = (55.7554, 37.6176)       # ≈ State Historical Museum
ZARYAD = (55.7512, 37.6285)        # ≈ Zaryadye / Rossiya Hotel / Zaryadye Park
SUKHAREV = (55.7722, 37.6328)      # ≈ Garden Ring × Sretenka
REDGATE = (55.7688, 37.6488)       # ≈ Krasnye Vorota square
STA_LEN = (55.7764, 37.6553)       # ≈ Saint Petersburg (Leningradsky) station
STA_KAZ = (55.7737, 37.6571)       # ≈ Kazansky station
STA_YAR = (55.7770, 37.6577)       # ≈ Yaroslavsky station
STA_BEL = (55.7765, 37.5815)       # ≈ Belorussky station
STA_KUR = (55.7578, 37.6610)       # ≈ Kursky station
STA_PAV = (55.7297, 37.6403)       # ≈ Paveletsky station
STA_KIE = (55.7434, 37.5660)       # ≈ Kiyevsky station
UKRAINA = (55.7516, 37.5664)       # ≈ Hotel Ukraina
MFA = (55.7461, 37.5843)           # ≈ Foreign Ministry
LENHOT = (55.7745, 37.6545)        # ≈ Leningradskaya Hotel
KOTEL = (55.7470, 37.6425)         # ≈ Kotelnicheskaya Embankment Building
KUDRIN = (55.7591, 37.5813)        # ≈ Kudrinskaya Square Building
REDGB = (55.7695, 37.6475)         # ≈ Red Gates Administrative Building
POOL = CHRIST                      # Moskva Pool was on the cathedral's site
KKVAL = (55.7445, 37.6900)         # ≈ a point on the customs rampart (east, near Rogozhsky Val)
# today's districts (label points ≈)
DIST = {
 "Kitay-gorod": (55.7570, 37.6270), "Zamoskvorechye": (55.7370, 37.6290),
 "Tushino": (55.8260, 37.4370), "Kuntsevo": (55.7300, 37.4200), "Perovo": (55.7510, 37.7850),
 "Lyublino": (55.6760, 37.7620), "Babushkin": (55.8700, 37.6650), "Zelenograd": (55.9910, 37.2140),
 "Troitsk": (55.4840, 37.3070), "Shcherbinka": (55.5000, 37.5600), "Moscow City": (55.7490, 37.5390),
}


# ------------------------------------------------------------------ timeline
def seg(frm, to, sec, era, city, title=None, sub=None, pop=None, cam=None, chapter=None):
    d = {"from": frm, "to": to, "seconds": sec, "era": era, "city_name": city}
    if title: d["title"] = title; d["sub"] = sub
    if pop is not None: d["population"] = pop
    if cam: d["camera"] = {"center": [cam[0], cam[1]], "dist_km": cam[2]}
    if chapter: d["chapter"] = chapter
    return d


RUS = T("Rus'", "Rus"); GP = T("Grand Principality", "Büyük Prenslik"); TS = T("Tsardom", "Çarlık")
EMP = T("Russian Empire", "Rus İmparatorluğu"); SOV = T("Soviet Union", "Sovyetler Birliği"); TODAY = T("Today", "Bugün")
# the USSR was only formed on 30 Dec 1922: no "Soviet Union" label before the 1924 segment (QA 10 Dec 2026)
WAR = T("War and Revolution", "Savaş ve Devrim"); RSF = T("Soviet Russia", "Sovyet Rusya")
MO = T("Moscow", "Moskova")

# sourced anchors (year, people) — research.md; log-interpolated between them. No figure before 1500.
ANCH = [(1500, 100000), (1520, 100000), (1571.3, 100000), (1580, 30000), (1600, 100000), (1680, 200000),
        (1750, 130000), (1811, 275000), (1835, 336000), (1871, 602000), (1882, 753469), (1900, 1023817),
        (1915, 1983700), (1920, 1027300), (1926, 2029425), (1939, 4141633), (1959, 5045905), (1970, 6941961),
        (1979, 7830509), (1989, 8769117), (2002, 10382754), (2010, 11503501), (2021, 13010112), (2025, 13300000)]


def P(y):
    if y > ANCH[-1][0]: y = ANCH[-1][0]
    for (y0, p0), (y1, p1) in zip(ANCH, ANCH[1:]):
        if y0 <= y <= y1:
            u = (y - y0) / (y1 - y0); v = math.exp(math.log(p0) + (math.log(p1) - math.log(p0)) * u)
            return int(round(v, -2 if v < 100000 else -3))
    raise ValueError(y)


PI = lambda a, b: [P(a), P(b)]
K = KREM
S = [
 seg(1147, 1155, 11, RUS, MO, T("First Mention", "İlk Kayıt"),
     T("1147: the chronicles first name Moscow, where Yuri Dolgoruky meets Prince Sviatoslav",
       "1147: kroniklerde Moskova ilk kez geçer; Yuri Dolgorukiy burada Prens Svyatoslav ile buluşur"),
     cam=(55.7515, 37.6175, 2.6), chapter=T("A Wooden Fort", "Ahşap Bir Kale")),
 seg(1156, 1236, 11, RUS, MO, T("A Timber Fort", "Ahşap Bir Kale"),
     T("1156: Yuri Dolgoruky rings the hilltop town with a timber wall and a moat",
       "1156: Yuri Dolgorukiy tepedeki kasabayı ahşap bir sur ve hendekle çevirir"),
     cam=(55.7515, 37.6175, 2.2)),
 seg(1237, 1238.2, 11, GP, MO, T("The Mongols", "Moğollar"),
     T("Winter 1237–38: Mongol armies of the Golden Horde take Moscow and burn it",
       "1237–38 kışı: Altın Orda'nın Moğol orduları Moskova'yı alır ve yakar"),
     cam=(55.7520, 37.6200, 3.0)),
 seg(1238.3, 1338, 7, GP, MO, cam=(55.7515, 37.6190, 2.8)),
 seg(1339, 1366, 11, GP, MO, T("Walls of Oak", "Meşe Surlar"),
     T("1339–40: Prince Ivan Kalita rebuilds the Kremlin walls in oak",
       "1339–40: Prens İvan Kalita Kremlin surlarını meşeden yeniden yaptırır"),
     cam=(55.7515, 37.6175, 2.4)),
 seg(1367, 1379, 11, GP, MO, T("The White-Stone Kremlin", "Beyaz Taş Kremlin"),
     T("1367–68: Dmitry Donskoy begins the first stone walls of the Kremlin",
       "1367–68: Dmitri Donskoy Kremlin'in ilk taş surlarını yaptırmaya başlar"),
     cam=(55.7515, 37.6175, 2.2), chapter=T("The Stone Kremlin", "Taş Kremlin")),
 seg(1380, 1474, 11, GP, MO, T("Kulikovo", "Kulikovo"),
     T("1380: Dmitry Donskoy wins at Kulikovo; two years later Moscow is besieged again",
       "1380: Dmitri Donskoy Kulikovo'da kazanır; iki yıl sonra Moskova yeniden kuşatılır"),
     cam=(55.7525, 37.6220, 3.4)),
 seg(1475, 1484, 11, GP, MO, T("The Dormition Cathedral", "Uspenski Katedrali"),
     T("1475–79: the white-stone Dormition Cathedral rises; in 1480 Tatar rule ends",
       "1475–79: beyaz taştan Uspenski Katedrali yükselir; 1480'de Tatar hâkimiyeti biter"),
     cam=(55.7510, 37.6170, 1.8)),
 seg(1485, 1495, 11, GP, MO, T("Red Brick Walls", "Kırmızı Tuğla Surlar"),
     T("1485–1495: Italian architects build the Kremlin walls that still stand today",
       "1485–1495: İtalyan mimarlar bugün hâlâ ayakta olan Kremlin surlarını inşa eder"),
     cam=(55.7515, 37.6180, 2.4)),
 seg(1496, 1504, 11, GP, MO, T("Red Square", "Kızıl Meydan"),
     T("1493–95: houses near the new wall are cleared, leaving the open ground of Red Square",
       "1493–95: yeni surun yakınındaki evler kaldırılır; Kızıl Meydan'ın açık alanı doğar"),
     pop=PI(1500, 1504), cam=(55.7530, 37.6210, 1.8)),
 seg(1505, 1519, 11, GP, MO, T("Ivan the Great", "Büyük İvan"),
     T("1505–08: the Ivan the Great Bell Tower rises over the Kremlin",
       "1505–08: Büyük İvan Çan Kulesi Kremlin'in üzerinde yükselir"),
     pop=PI(1505, 1519), cam=(55.7508, 37.6178, 1.6)),
 seg(1520, 1534, 11, GP, MO, T("100,000 People", "100.000 Kişi"),
     T("1520: about 100,000 people live in tens of thousands of wooden houses",
       "1520: on binlerce ahşap evde yaklaşık 100.000 kişi yaşar"),
     pop=PI(1520, 1534), cam=(55.7530, 37.6230, 4.5), chapter=T("Walls and Fires", "Surlar ve Yangınlar")),
 seg(1535, 1546, 11, GP, MO, T("The Kitay-gorod Wall", "Kitay-gorod Suru"),
     T("1535–1538: Petrok Maly walls in the merchant quarter, Kitay-gorod",
       "1535–1538: Petrok Malıy tüccar mahallesi Kitay-gorod'u surla çevirir"),
     pop=PI(1535, 1546), cam=(55.7545, 37.6260, 2.2)),
 seg(1547, 1554, 11, TS, MO, T("The Fires of 1547", "1547 Yangınları"),
     T("1547: two great fires destroy much of the wooden town",
       "1547: iki büyük yangın ahşap şehrin büyük kısmını yok eder"),
     pop=PI(1547, 1554), cam=(55.7550, 37.6200, 3.6)),
 seg(1555, 1570, 11, TS, MO, T("St Basil's Cathedral", "Aziz Vasil Katedrali"),
     T("1555–1561: Ivan the Terrible builds St Basil's to mark the capture of Kazan",
       "1555–1561: Korkunç İvan, Kazan'ın alınışı anısına Aziz Vasil Katedrali'ni yaptırır"),
     pop=PI(1555, 1570), cam=(55.7525, 37.6225, 1.5)),
 seg(1571.35, 1571.5, 11, TS, MO, T("Moscow Burns", "Moskova Yanıyor"),
     T("24 May 1571: a Crimean army sets Moscow on fire; the town burns down in hours",
       "24 Mayıs 1571: bir Kırım ordusu Moskova'yı ateşe verir; şehir saatler içinde yanar"),
     pop=PI(1571.35, 1571.5), cam=(55.7550, 37.6200, 5.0)),
 seg(1571.6, 1584, 7, TS, MO, pop=PI(1571.6, 1584), cam=(55.7550, 37.6200, 5.0)),
 seg(1585, 1590, 11, TS, MO, T("The White City", "Beyaz Şehir"),
     T("1585–1593: Fyodor Kon builds a 10 km stone wall with 28 towers: the White City",
       "1585–1593: Fyodor Kon 28 kuleli, 10 km'lik bir taş sur yapar: Beyaz Şehir"),
     pop=PI(1585, 1590), cam=(55.7560, 37.6220, 5.5), chapter=T("Three Rings of Walls", "Üç Sur Halkası")),
 seg(1591, 1609, 11, TS, MO, T("The Outer Rampart", "Dış Sur"),
     T("1591–92: after another Crimean raid, a timber wall encircles the outer town",
       "1591–92: yeni bir Kırım akınından sonra dış şehri ahşap bir sur çevreler"),
     pop=PI(1591, 1609), cam=(55.7520, 37.6200, 8.0)),
 seg(1610, 1612.9, 11, TS, MO, T("Occupation", "İşgal"),
     T("1610–1612: Polish–Lithuanian forces hold Moscow until Minin and Pozharsky drive them out",
       "1610–1612: Lehistan-Litvanya kuvvetleri Moskova'yı tutar; Minin ve Pojarski onları çıkarır"),
     pop=PI(1610, 1612.9), cam=(55.7520, 37.6190, 3.5), chapter=T("Tsars' Moscow", "Çarların Moskova'sı")),
 seg(1613, 1653, 11, TS, MO, T("The Earth Rampart", "Toprak Sur"),
     T("1613: Michael Romanov is elected tsar; by 1638 an earth rampart rings the city",
       "1613: Mihail Romanov çar seçilir; 1638'e dek şehri bir toprak sur çevreler"),
     pop=PI(1613, 1653), cam=(55.7520, 37.6200, 8.5)),
 seg(1654, 1691, 11, TS, MO, T("Plague", "Veba"),
     T("1654–55: plague kills a large part of the city's people",
       "1654–55: veba şehir halkının büyük bir kısmını öldürür"),
     pop=PI(1654, 1691), cam=(55.7550, 37.6250, 7.0)),
 seg(1692, 1711, 11, TS, MO, T("The Sukharev Tower", "Suharev Kulesi"),
     T("1692: work begins on the Sukharev Tower, a gateway on the road north",
       "1692: kuzey yolu üzerindeki bir giriş kapısı olan Suharev Kulesi'nin yapımı başlar"),
     pop=PI(1692, 1711), cam=(55.7680, 37.6320, 3.0)),
 seg(1712, 1730, 11, EMP, MO, T("The Capital Moves", "Başkent Taşınıyor"),
     T("1712: Peter the Great moves the government to St Petersburg",
       "1712: Büyük Petro hükümeti St. Petersburg'a taşır"),
     pop=PI(1712, 1730), cam=(55.7530, 37.6200, 8.0), chapter=T("The Second City", "İkinci Şehir")),
 seg(1731, 1774, 11, EMP, MO, T("The Customs Rampart", "Gümrük Suru"),
     T("1731–1742: a 37 km earth rampart with checkpoints is built around the city",
       "1731–1742: şehrin çevresine kontrol noktalı, 37 km'lik bir toprak sur yapılır"),
     pop=PI(1731, 1774), cam=(55.7520, 37.6250, 16.0)),
 seg(1775, 1811, 11, EMP, MO, T("The First Boulevard", "İlk Bulvar"),
     T("1796: Tverskoy, the first boulevard, appears along the line of the White City wall",
       "1796: Beyaz Şehir surunun hattı boyunca ilk bulvar Tverskoy ortaya çıkar"),
     pop=PI(1775, 1811), cam=(55.7600, 37.6100, 4.0)),
 seg(1812, 1812.7, 11, EMP, MO, T("Napoleon", "Napolyon"),
     T("14 September 1812: the French enter Moscow; that evening the first fires break out",
       "14 Eylül 1812: Fransızlar Moskova'ya girer; o akşam ilk yangınlar çıkar"),
     pop=PI(1812, 1812.7), cam=(55.7540, 37.6200, 6.0), chapter=T("Fire and Rebirth", "Yangın ve Yeniden Doğuş")),
 seg(1812.72, 1812.8, 11, EMP, MO, T("Three-Quarters Burn", "Dörtte Üçü Yanıyor"),
     T("6,496 of 9,151 houses burn; on 19 October the French army leaves",
       "9.151 evden 6.496'sı yanar; 19 Ekim'de Fransız ordusu şehirden çekilir"),
     pop=PI(1812.72, 1812.8), cam=(55.7540, 37.6200, 7.5)),
 seg(1812.9, 1824, 11, EMP, MO, T("The Garden Ring", "Bahçe Halkası"),
     T("1818–1826: the old earth rampart is levelled into a ring of streets and gardens",
       "1818–1826: eski toprak sur düzleştirilir; yerine bahçeli bir cadde halkası açılır"),
     pop=PI(1812.9, 1824), cam=(55.7530, 37.6200, 8.0)),
 seg(1825, 1850, 11, EMP, MO, T("The Bolshoi", "Bolşoy"),
     T("18 January 1825: the Bolshoi Petrovsky Theatre opens on the new square",
       "18 Ocak 1825: Bolşoy Petrovski Tiyatrosu yeni meydanda açılır"),
     pop=PI(1825, 1850), cam=(55.7580, 37.6180, 2.0)),
 seg(1851, 1881, 11, EMP, MO, T("The Railway", "Demiryolu"),
     T("1851: the 645 km railway to St Petersburg opens",
       "1851: St. Petersburg'a giden 645 km'lik demiryolu açılır"),
     pop=PI(1851, 1881), cam=(55.7650, 37.6400, 7.0), chapter=T("Railways and Factories", "Demiryolları ve Fabrikalar")),
 seg(1882, 1899, 11, EMP, MO, T("Christ the Saviour", "Kurtarıcı İsa"),
     T("26 May 1883: the Cathedral of Christ the Saviour is consecrated, 44 years after work began",
       "26 Mayıs 1883: Kurtarıcı İsa Katedrali, yapımına başlandıktan 44 yıl sonra kutsanır"),
     pop=PI(1882, 1899), cam=(55.7460, 37.6060, 2.0)),
 seg(1900, 1913, 11, EMP, MO, T("One Million", "Bir Milyon"),
     T("1900: Moscow passes one million people; by 1915 it has nearly two million",
       "1900: Moskova bir milyon nüfusu geçer; 1915'te neredeyse iki milyondur"),
     pop=PI(1900, 1913), cam=(55.7550, 37.6200, 12.0)),
 seg(1914, 1918.9, 11, WAR, MO, T("Capital Again", "Yeniden Başkent"),
     T("1917: the Bolsheviks take power; on 12 March 1918 Moscow becomes the capital again",
       "1917: Bolşevikler iktidarı alır; 12 Mart 1918'de Moskova yeniden başkent olur"),
     pop=PI(1914, 1918.9), cam=(55.7520, 37.6180, 5.0), chapter=T("Soviet Capital", "Sovyet Başkenti")),
 seg(1919, 1923, 11, RSF, MO, T("The Civil War", "İç Savaş"),
     T("Civil war and hunger: by 1920 the city has shrunk to 1,027,300 people",
       "İç savaş ve açlık: 1920'de şehrin nüfusu 1.027.300'e düşer"),
     pop=PI(1919, 1923), cam=(55.7550, 37.6200, 11.0)),
 seg(1924, 1930, 11, SOV, MO, T("The Mausoleum", "Anıtmezar"),
     T("1924: a wooden tomb for Lenin on Red Square; the stone one is built in 1929–30",
       "1924: Kızıl Meydan'da Lenin için ahşap bir türbe; taştan olanı 1929–30'da yapılır"),
     pop=PI(1924, 1930), cam=(55.7535, 37.6200, 2.0)),
 seg(1931, 1933, 11, SOV, MO, T("The Cathedral Is Blown Up", "Katedral Havaya Uçuruluyor"),
     T("5 December 1931: the Cathedral of Christ the Saviour is dynamited",
       "5 Aralık 1931: Kurtarıcı İsa Katedrali dinamitle yıkılır"),
     pop=PI(1931, 1933), cam=(55.7450, 37.6060, 2.0)),
 seg(1934, 1934.9, 11, SOV, MO, T("Walls Come Down", "Surlar Yıkılıyor"),
     T("1934: the Sukharev Tower and much of the Kitay-gorod wall are torn down",
       "1934: Suharev Kulesi ve Kitay-gorod surunun büyük kısmı yıkılır"),
     pop=PI(1934, 1934.9), cam=(55.7620, 37.6280, 4.0)),
 seg(1935, 1940, 11, SOV, MO, T("The Metro", "Metro"),
     T("15 May 1935: the first metro line opens, 8.4 km from Sokolniki to Park Kultury",
       "15 Mayıs 1935: ilk metro hattı açılır; Sokolniki'den Park Kultury'ye 8,4 km"),
     pop=PI(1935, 1940), cam=(55.7600, 37.6300, 13.0)),
 seg(1941, 1942.05, 11, SOV, MO, T("The Battle of Moscow", "Moskova Muharebesi"),
     T("Autumn 1941: German armies come within 32 km; on 6 December the Red Army strikes back",
       "1941 sonbaharı: Alman orduları 32 km'ye kadar yaklaşır; 6 Aralık'ta Kızıl Ordu karşı saldırır"),
     pop=PI(1941, 1942.05), cam=(55.7550, 37.6100, 24.0), chapter=T("War and Skyscrapers", "Savaş ve Gökdelenler")),
 seg(1942.1, 1946, 7, SOV, MO, pop=PI(1942.1, 1946), cam=(55.7500, 37.6100, 16.0)),
 seg(1947, 1953, 11, SOV, MO, T("The Seven Sisters", "Yedi Kız Kardeş"),
     T("1947–1953: seven tall Stalin-era towers rise; the university opens on 1 September 1953",
       "1947–1953: Stalin döneminin yedi yüksek kulesi yükselir; üniversite 1 Eylül 1953'te açılır"),
     pop=PI(1947, 1953), cam=(55.7380, 37.5850, 9.0)),
 seg(1954, 1959, 11, SOV, MO, T("Luzhniki", "Lujniki"),
     T("31 July 1956: Luzhniki Stadium opens; in 1958 a pool fills the cathedral's site",
       "31 Temmuz 1956: Lujniki Stadı açılır; 1958'de katedralin yerine bir havuz yapılır"),
     pop=PI(1954, 1959), cam=(55.7300, 37.5750, 5.5)),
 seg(1960, 1966, 11, SOV, MO, T("The Ring Road", "Çevre Yolu"),
     T("1960: the new ring road becomes the city limit, taking in Kuntsevo and Tushino",
       "1960: yeni çevre yolu şehir sınırı olur; Kuntsevo ve Tuşino şehre katılır"),
     pop=PI(1960, 1966), cam=(55.7500, 37.6100, 36.0), chapter=T("The Big Expansion", "Büyük Genişleme")),
 seg(1967, 1979, 11, SOV, MO, T("Ostankino", "Ostankino"),
     T("1967: the 540 m Ostankino Tower and the vast Rossiya Hotel are completed",
       "1967: 540 m'lik Ostankino Kulesi ve devasa Rossiya Oteli tamamlanır"),
     pop=PI(1967, 1979), cam=(55.7850, 37.6150, 10.0)),
 seg(1980, 1990, 11, SOV, MO, T("The Olympics", "Olimpiyatlar"),
     T("1980: Moscow hosts the Summer Olympics, with Luzhniki as the main stadium",
       "1980: Moskova Yaz Olimpiyatları'na ev sahipliği yapar; ana stat Lujniki"),
     pop=PI(1980, 1990), cam=(55.7250, 37.5650, 7.0)),
 # distances must not jump 2 km -> 40 km: the camera curve then dips below the ground (QA 10 Dec 2026)
 seg(1991, 2001, 11, TODAY, MO, T("The Cathedral Returns", "Katedral Geri Dönüyor"),
     T("1995–2000: the Cathedral of Christ the Saviour is rebuilt where the pool was",
       "1995–2000: Kurtarıcı İsa Katedrali havuzun yerinde yeniden inşa edilir"),
     pop=PI(1991, 2001), cam=(55.7450, 37.6060, 3.0), chapter=T("Moscow Today", "Bugünün Moskova'sı")),
 seg(2002, 2011, 11, TODAY, MO, T("Zaryadye", "Zaryadye"),
     T("2006: the Rossiya Hotel is taken down; Zaryadye Park opens on its site in 2017",
       "2006: Rossiya Oteli sökülür; yerinde 2017'de Zaryadye Parkı açılır"),
     pop=PI(2002, 2011), cam=(55.7515, 37.6260, 6.0)),
 seg(2012, 2016, 11, TODAY, MO, T("New Moscow", "Yeni Moskova"),
     T("1 July 2012: Moscow grows from 1,070 to about 2,550 km², stretching far to the south-west",
       "1 Temmuz 2012: Moskova 1.070 km²'den yaklaşık 2.550 km²'ye büyür; güneybatıya uzanır"),
     pop=PI(2012, 2016), cam=(55.6200, 37.4500, 36.0)),
 seg(2017, 2025, 11, TODAY, MO, T("Moscow City", "Moskova City"),
     T("December 2017: the 374 m Vostok tower is finished in the Moscow City business district",
       "Aralık 2017: Moskova City iş bölgesinde 374 m'lik Vostok kulesi tamamlanır"),
     pop=PI(2017, 2025), cam=(55.7480, 37.5500, 6.0)),
 seg(2026, 2026, 16, TODAY, MO, T("Moscow Today", "Bugünün Moskova'sı"),
     T("From a timber fort on a hill in 1156 to about 13.3 million people today",
       "1156'da bir tepedeki ahşap kaleden bugün yaklaşık 13,3 milyon kişiye"),
     pop=[13300000, 13300000], cam=(55.7400, 37.5900, 34.0)),
]
for s_ in S:   # pacing
    if s_.get("title"): s_["seconds"] = 16 if s_["to"] == 2026 else 11.6

# ------------------------------------------------------------------ geography of growth (≈ reconstructions, research.md)
KREM_WALL = [(55.7490, 37.6125), (55.7497, 37.6232), (55.7525, 37.6213), (55.7547, 37.6188), (55.7558, 37.6172),
             (55.7520, 37.6138), (55.7496, 37.6114)]
KREM_P = KREM_WALL
REDSQ_P = [(55.7525, 37.6218), (55.7552, 37.6195), (55.7560, 37.6205), (55.7530, 37.6236)]
ALEXG_P = [(55.7496, 37.6108), (55.7520, 37.6132), (55.7558, 37.6165), (55.7562, 37.6150), (55.7525, 37.6118),
           (55.7500, 37.6098)]
KITAY_WALL = [(55.7562, 37.6178), (55.7578, 37.6205), (55.7596, 37.6245), (55.7590, 37.6300), (55.7556, 37.6336),
              (55.7522, 37.6345), (55.7497, 37.6332)]
KITAY_P = KITAY_WALL + [(55.7497, 37.6240), (55.7525, 37.6215), (55.7547, 37.6190)]
WHITE_WALL = [(55.74391, 37.60701), (55.7440, 37.6035), (55.7470, 37.6015), (55.7525, 37.6005), (55.7575, 37.5995), (55.7655, 37.6055),
              (55.7680, 37.6145), (55.7675, 37.6215), (55.7660, 37.6305), (55.7650, 37.6385), (55.7585, 37.6460),
              (55.7515, 37.6450), (55.74838, 37.64272)]
NORTH_BANK = [(55.74838, 37.64272), (55.7495, 37.6330), (55.7493, 37.6240), (55.7488, 37.6125), (55.7468, 37.6075),
              (55.7440, 37.6035), (55.74391, 37.60701)]
WHITE_P = WHITE_WALL + NORTH_BANK[1:-1]
GARDEN_N = [(55.73664, 37.60032), (55.7380, 37.5900), (55.7480, 37.5830), (55.7595, 37.5815), (55.7695, 37.5960),
            (55.7735, 37.6150), (55.7722, 37.6325), (55.7690, 37.6480), (55.7570, 37.6590), (55.7425, 37.6545),
            (55.73848, 37.64756)]
GARDEN_S = [(55.73282, 37.65083), (55.7305, 37.6385), (55.7285, 37.6230), (55.7305, 37.6110), (55.73395, 37.60113)]
GARDEN_P = GARDEN_N + GARDEN_S
ZEMLY_N_P = GARDEN_N + list(reversed(WHITE_WALL))
ZAMOSK_P = [(55.7462, 37.6080), (55.7468, 37.6250), (55.7455, 37.6420), (55.7395, 37.6510)] + GARDEN_S
KK_RING = oval((55.7530, 37.6250), 6400, 5600, n=24)
SOV_P = oval((55.7550, 37.6200), 9500, 9000, n=24)
POSTWAR_P = oval((55.7500, 37.6100), 12500, 13000, n=24)
MKAD_RING = oval((55.7450, 37.6100), 15200, 18500, n=36)
REGION = [(55.4500, 37.1000), (56.0300, 37.1000), (56.0300, 38.1500), (55.4500, 38.1500)]
ZELENO_P = oval(DIST["Zelenograd"], 2800, 2600, n=14)
NEWMOS_P = [(55.3800, 37.1000), (55.6100, 37.1500), (55.6150, 37.4300), (55.5500, 37.6200), (55.4600, 37.6000),
            (55.3800, 37.4000)]
MCITY_P = rect(55.7470, 37.5330, 55.7515, 37.5440)
ZARYAD_P = rect(55.7498, 37.6255, 55.7528, 37.6315)

# parks: never built on (≈ outlines)
LOSINY = oval((55.8600, 37.7700), 4200, 3200, n=16)
IZMAIL = oval((55.7750, 37.7850), 2000, 1400, n=14)
SOKOL = oval((55.7960, 37.6750), 1200, 1000, n=12)
BITSA = oval((55.6050, 37.5500), 1400, 3000, n=14)
GORKY = oval((55.7230, 37.5950), 600, 1300, rot_deg=-30, n=12)
SPARROW = oval((55.7100, 37.5470), 900, 450, rot_deg=20, n=12)
KUZMINKI = oval((55.6900, 37.7800), 1500, 1200, n=12)
TIMIR = oval((55.8200, 37.5500), 1000, 1000, n=12)
KOLOM = oval((55.6680, 37.6700), 900, 1200, n=12)
GREEN = [LOSINY, IZMAIL, SOKOL, BITSA, GORKY, SPARROW, KUZMINKI, TIMIR, KOLOM]


def D(name, style, poly, frm, to, dens, grain, grow_, **kw):
    d = {"name": name, "style": style, "poly": L(poly), "from": frm, "to": to, "density": dens, "grain_m": grain,
         "grow_from": list(grow_)}
    d.update(kw); return d


OPEN_CORE = [L(REDSQ_P), L(ALEXG_P)]
districts = [
 D("Kremlin hill town (≈)", "medieval", KREM_P, 1147, 1200, 0.55, 40, KREM),
 D("Kremlin rebuilt (≈)", "medieval", KREM_P, 1240, 1300, 0.6, 40, KREM),
 D("Posad east of the Kremlin (≈)", "medieval", KITAY_P, 1260, 1400, 0.5, 45, (55.7540, 37.6250), holes=[L(REDSQ_P)]),
 D("Zamoskvorechye village (≈)", "medieval", ZAMOSK_P, 1300, 1500, 0.25, 70, (55.7440, 37.6250)),
 D("Wooden town, north (≈)", "medieval", WHITE_P, 1380, 1520, 0.45, 55, (55.7560, 37.6230),
   holes=[L(KREM_P), L(KITAY_P)] + OPEN_CORE),
 D("Rebuilt after 1547, Kremlin (≈)", "stone", KREM_P, 1548, 1560, 0.4, 45, KREM),
 D("Rebuilt after 1547, posad (≈)", "medieval", KITAY_P, 1548, 1565, 0.6, 42, (55.7550, 37.6280), holes=[L(REDSQ_P)]),
 D("Rebuilt after 1547, wooden town (≈)", "medieval", WHITE_P, 1548, 1568, 0.45, 55, (55.7580, 37.6200),
   holes=[L(KREM_P), L(KITAY_P)] + OPEN_CORE),
 D("Kremlin after 1571 (≈)", "stone", KREM_P, 1572, 1600, 0.4, 45, KREM),
 D("Kitay-gorod (≈)", "medieval", KITAY_P, 1572, 1600, 0.7, 40, (55.7550, 37.6280), holes=[L(REDSQ_P)]),
 D("White City rebuilt (≈)", "medieval", WHITE_P, 1572, 1610, 0.55, 50, (55.7580, 37.6200),
   holes=[L(KREM_P), L(KITAY_P)] + OPEN_CORE),
 D("Earth Town, north (≈)", "medieval", ZEMLY_N_P, 1590, 1680, 0.45, 60, (55.7650, 37.6200)),
 D("Zamoskvorechye (≈)", "medieval", ZAMOSK_P, 1590, 1680, 0.45, 60, (55.7400, 37.6250)),
 D("Suburbs to the customs rampart (≈)", "medieval", KK_RING, 1700, 1810, 0.22, 90, KREM,
   holes=[L(GARDEN_P), L(SOKOL)]),
 D("Rebuilt after 1812, White City (≈)", "georgian", WHITE_P, 1813, 1840, 0.75, 50, (55.7600, 37.6200),
   holes=[L(KREM_P), L(KITAY_P)] + OPEN_CORE),
 D("Rebuilt after 1812, Kremlin (≈)", "stone", KREM_P, 1813, 1825, 0.4, 45, KREM),
 D("Rebuilt after 1812, Kitay-gorod (≈)", "georgian", KITAY_P, 1813, 1830, 0.7, 42, (55.7560, 37.6280),
   holes=[L(REDSQ_P)]),
 D("Rebuilt after 1812, Earth Town (≈)", "georgian", ZEMLY_N_P, 1813, 1850, 0.62, 60, (55.7650, 37.6200)),
 D("Rebuilt after 1812, Zamoskvorechye (≈)", "georgian", ZAMOSK_P, 1813, 1850, 0.55, 60, (55.7400, 37.6250)),
 D("Industrial ring (≈)", "industrial", KK_RING, 1851, 1914, 0.5, 80, (55.7550, 37.6250),
   holes=[L(GARDEN_P), L(SOKOL), L(GORKY)]),
 D("Kitay-gorod, business quarter (≈)", "victorian", KITAY_P, 1870, 1910, 0.75, 42, (55.7560, 37.6280),
   holes=[L(REDSQ_P), L(ZARYAD_P)]),
 D("Early Soviet city (≈)", "industrial", SOV_P, 1926, 1941, 0.42, 110, KREM,
   holes=[L(KK_RING), L(SOKOL), L(GORKY), L(SPARROW)]),
 D("Post-war ring (≈)", "modern", POSTWAR_P, 1946, 1962, 0.42, 130, KREM,
   holes=[L(SOV_P)] + [L(p) for p in GREEN]),
 D("Rossiya Hotel block (≈) — cleared Zaryadye", "modern", ZARYAD_P, 1947, 1948, 0.0, 80, ZARYAD),
 D("Microdistricts to the ring road (≈)", "highrise", MKAD_RING, 1960, 1992, 0.5, 170, KREM,
   holes=[L(POSTWAR_P)] + [L(p) for p in GREEN]),
 D("Zelenograd (≈)", "highrise", ZELENO_P, 1958, 1990, 0.5, 150, DIST["Zelenograd"]),
 D("Moscow City (≈)", "highrise", MCITY_P, 2003, 2019, 0.75, 70, DIST["Moscow City"]),
 D("New Moscow (≈)", "suburb", NEWMOS_P, 2012.5, 2025, 0.22, 230, (55.6000, 37.4000)),
 D("Suburbs beyond the ring road (≈)", "suburb", REGION, 1985, 2024, 0.2, 260, KREM,
   holes=[L(MKAD_RING), L(NEWMOS_P), L(ZELENO_P), L(LOSINY)]),
]


def W(name, path, built, removed, height="mid", towers=0, **kw):
    d = {"name": name, "path": L(path), "built": built, "height": height, "towers_m": towers}
    if removed is not None: d["removed"] = removed
    d.update(kw); return d


KW_CLOSED = KREM_WALL + [KREM_WALL[0]]
walls = [
 W("Kremlin, timber wall (≈)", KW_CLOSED, 1156, 1237.9, height="low"),
 W("Kremlin, earth and timber (≈)", KW_CLOSED, 1300, 1339.4, height="low"),
 W("Kremlin, oak walls (≈)", KW_CLOSED, 1339.5, 1367.9, height="low", towers=110),
 W("Kremlin, white stone (≈)", KW_CLOSED, 1368, 1485.4, height="mid", towers=110),
 W("Kremlin, red brick (≈ path)", KW_CLOSED, 1485.5, None, height="high", towers=100),
 W("Kitay-gorod wall (≈)", KITAY_WALL, 1535.5, 1934.5, height="mid", towers=200),
 W("White City wall (≈)", WHITE_WALL, 1585.5, 1796, height="mid", towers=330),
 W("Earth Town rampart, north (≈)", GARDEN_N, 1591.5, 1822, height="low"),
 W("Earth Town rampart, south (≈)", GARDEN_S, 1591.5, 1822, height="low"),
]

landmarks = [
 {"type": "cathedral", "name": T("Dormition Cathedral", "Uspenski Katedrali"), "at": list(DORM), "built": 1477, "rise_s": 5,
  "size_m": [38, 26, 30], "scale": 1.4, "colors": {"wall": "#ece5d6", "roof": "#d4a840"}},
 {"type": "tower", "name": T("Ivan the Great Bell Tower", "Büyük İvan Çan Kulesi"), "at": list(IVAN), "built": 1506.5,
  "rise_s": 5, "size_m": [16, 16, 81], "scale": 1.3, "colors": {"wall": "#efe9dc", "roof": "#d4a840"}},
 {"type": "domechurch", "name": T("St Basil's Cathedral", "Aziz Vasil Katedrali"), "at": list(BASIL), "built": 1557,
  "rise_s": 6, "size_m": [60, 60, 47], "scale": 1.5, "colors": {"wall": "#b4473a", "roof": "#3f8a6b"}},
 {"type": "church", "name": T("Kazan Cathedral", "Kazan Katedrali"), "at": list(KAZAN), "built": 1636,
  "removed": 1936, "rise_s": 3, "size_m": [20, 14, 18], "scale": 1.3, "colors": {"wall": "#c0573f", "roof": "#3d6b4f"}},
 {"type": "church", "name": T("Kazan Cathedral (rebuilt)", "Kazan Katedrali (yeniden)"), "at": list(KAZAN), "built": 1993,
  "rise_s": 3, "size_m": [20, 14, 18], "scale": 1.3, "colors": {"wall": "#c0573f", "roof": "#3d6b4f"}},
 {"type": "tower", "name": T("Sukharev Tower", "Suharev Kulesi"), "at": list(SUKHAREV), "built": 1693, "removed": 1934.4,
  "rise_s": 5, "size_m": [30, 20, 64], "scale": 1.4, "colors": {"wall": "#b5543e", "roof": "#3f5a4c"}},
 {"type": "box", "name": T("Red Gate", "Kızıl Kapı"), "at": list(REDGATE), "built": 1753, "removed": 1927.4, "rise_s": 3,
  "size_m": [28, 10, 25], "scale": 1.5, "colors": {"wall": "#b4473a", "roof": "#d4a840"}},
 {"type": "temple", "name": T("Bolshoi Theatre", "Bolşoy Tiyatrosu"), "at": list(BOLSHOI), "built": 1824, "rise_s": 5,
  "size_m": [80, 50, 30], "scale": 1.3, "rot_deg": 90, "colors": {"wall": "#e6dcc8", "roof": "#7d7a74"}},
 {"type": "domechurch", "name": T("Cathedral of Christ the Saviour", "Kurtarıcı İsa Katedrali"), "at": list(CHRIST),
  "built": 1882.4, "removed": 1931.93, "rise_s": 9, "size_m": [85, 85, 103], "scale": 1.2,
  "colors": {"wall": "#f0ede6", "roof": "#d6ae4a"}},
 {"type": "domechurch", "name": T("Cathedral of Christ the Saviour (rebuilt)", "Kurtarıcı İsa Katedrali (yeniden)"),
  "at": list(CHRIST), "built": 1996, "rise_s": 9, "size_m": [85, 85, 103], "scale": 1.2,
  "colors": {"wall": "#f0ede6", "roof": "#d6ae4a"}},
 {"type": "box", "name": T("State Historical Museum", "Devlet Tarih Müzesi"), "at": list(HISTMUS), "built": 1878,
  "rise_s": 5, "size_m": [80, 40, 30], "scale": 1.2, "colors": {"wall": "#b8473a", "roof": "#6b5a50"}},
 {"type": "box", "name": T("GUM", "GUM"), "at": list(GUM), "built": 1891.5, "rise_s": 5, "size_m": [140, 60, 20],
  "rot_deg": 55, "colors": {"wall": "#d8cdb8", "roof": "#8f9aa0"}},
 {"type": "box", "name": T("Lenin's Mausoleum", "Lenin'in Anıtmezarı"), "at": list(MAUS), "built": 1929.5, "rise_s": 3,
  "size_m": [24, 24, 12], "scale": 1.4, "colors": {"wall": "#6e2f2a", "roof": "#3a2a2a"}},
 {"type": "station", "name": T("Saint Petersburg Station", "St. Petersburg Garı"), "at": list(STA_LEN), "built": 1850,
  "rise_s": 4, "size_m": [90, 40, 18], "scale": 1.2, "colors": {"wall": "#d7c7a8", "roof": "#6f7a7a"}},
 {"type": "station", "name": T("Kazansky Station", "Kazanski Garı"), "at": list(STA_KAZ), "built": 1863.5,
  "rise_s": 4, "size_m": [110, 40, 20], "scale": 1.2, "colors": {"wall": "#c96d4a", "roof": "#4f6a66"}},
 {"type": "station", "name": T("Yaroslavsky Station", "Yaroslavski Garı"), "at": list(STA_YAR), "built": 1862,
  "rise_s": 4, "size_m": [70, 35, 18], "scale": 1.2, "colors": {"wall": "#e2dccb", "roof": "#4f6a66"}},
 {"type": "station", "name": T("Belorussky Station", "Belorusski Garı"), "at": list(STA_BEL), "built": 1870,
  "rise_s": 4, "size_m": [90, 40, 18], "scale": 1.2, "colors": {"wall": "#cfe0d8", "roof": "#6f7a7a"}},
 {"type": "station", "name": T("Kursky Station", "Kurski Garı"), "at": list(STA_KUR), "built": 1896, "rise_s": 4,
  "size_m": [100, 40, 18], "scale": 1.2, "colors": {"wall": "#d6d2c8", "roof": "#6f7a7a"}},
 {"type": "station", "name": T("Paveletsky Station", "Paveletski Garı"), "at": list(STA_PAV), "built": 1900, "rise_s": 4,
  "size_m": [80, 35, 16], "scale": 1.2, "colors": {"wall": "#e0d2b0", "roof": "#6f7a7a"}},
 {"type": "station", "name": T("Kiyevsky Station", "Kiyevski Garı"), "at": list(STA_KIE), "built": 1918, "rise_s": 4,
  "size_m": [110, 45, 20], "scale": 1.2, "colors": {"wall": "#e2dccb", "roof": "#6f7a7a"}},
 {"type": "skyscraper", "name": T("Moscow State University", "Moskova Devlet Üniversitesi"), "at": list(MSU), "built": 1949,
  "rise_s": 9, "size_m": [120, 60, 240], "colors": {"wall": "#e3dccb", "roof": "#c9a35a"}},
 {"type": "skyscraper", "name": T("Hotel Ukraina", "Ukrayna Oteli"), "at": list(UKRAINA), "built": 1953, "rise_s": 8,
  "size_m": [60, 40, 206], "colors": {"wall": "#e3dccb", "roof": "#c9a35a"}},
 {"type": "skyscraper", "name": T("Foreign Ministry", "Dışişleri Bakanlığı"), "at": list(MFA), "built": 1948, "rise_s": 8,
  "size_m": [60, 40, 172], "colors": {"wall": "#e3dccb", "roof": "#c9a35a"}},
 {"type": "skyscraper", "name": T("Leningradskaya Hotel", "Leningradskaya Oteli"), "at": list(LENHOT), "built": 1949,
  "rise_s": 8, "size_m": [40, 40, 136], "colors": {"wall": "#e3dccb", "roof": "#c9a35a"}},
 {"type": "skyscraper", "name": T("Kotelnicheskaya Building", "Kotelniçeskaya Binası"), "at": list(KOTEL), "built": 1947.5,
  "rise_s": 8, "size_m": [60, 40, 176], "colors": {"wall": "#e3dccb", "roof": "#c9a35a"}},
 {"type": "skyscraper", "name": T("Kudrinskaya Square Building", "Kudrinskaya Meydanı Binası"), "at": list(KUDRIN),
  "built": 1950, "rise_s": 8, "size_m": [50, 40, 160], "colors": {"wall": "#e3dccb", "roof": "#c9a35a"}},
 {"type": "skyscraper", "name": T("Red Gates Building", "Kızıl Kapı Binası"), "at": list(REDGB), "built": 1947.5,
  "rise_s": 8, "size_m": [50, 40, 138], "colors": {"wall": "#e3dccb", "roof": "#c9a35a"}},
 {"type": "stadium", "name": T("Luzhniki Stadium", "Lujniki Stadı"), "at": list(LUZH), "built": 1955.5, "rise_s": 6,
  "size_m": [300, 240, 40], "colors": {"wall": "#e3e7ea"}},
 {"type": "tower", "name": T("Ostankino Tower", "Ostankino Kulesi"), "at": list(OSTANK), "built": 1963, "rise_s": 10,
  "size_m": [20, 20, 540], "colors": {"wall": "#e4e6e8", "roof": "#c9cdd1"}},
 {"type": "box", "name": T("Rossiya Hotel", "Rossiya Oteli"), "at": list(ZARYAD), "built": 1964.5, "removed": 2006.2,
  "rise_s": 8, "size_m": [160, 160, 40], "colors": {"wall": "#e6e6e0", "roof": "#8a9096"}},
 {"type": "skyscraper", "name": T("Vostok Tower", "Vostok Kulesi"), "at": list(VOSTOK), "built": 2005, "rise_s": 12,
  "size_m": [50, 50, 374], "colors": {"wall": "#cfd9df", "roof": "#bfcad1"}},
]

# bridges with researched dates only (Timeline: 1868 Borodinsky, 1937 Smolensky metro bridge, 1938 Kamenny + Ustinsky)
KAMEN = [(55.74755, 37.61111), (55.7464, 37.61314)]   # ≈
USTIN = [(55.7472, 37.64145), (55.74637, 37.6374)]   # ≈
BOROD = [(55.7472, 37.57631), (55.7472, 37.57232)]   # ≈
bridges = [
 {"name": "Bolshoy Kamenny Bridge (≈)", "path": L(KAMEN), "built": 1938, "style": "modern", "width_m": 40},
 {"name": "Bolshoy Ustinsky Bridge (≈)", "path": L(USTIN), "built": 1938, "style": "modern", "width_m": 30},
 {"name": "Borodinsky Bridge (≈)", "path": L(BOROD), "built": 1868, "style": "iron", "width_m": 24},
]

roads = [
 {"name": "Moscow–Saint Petersburg railway (≈)", "path": L([STA_LEN, (55.7900, 37.6450), (55.8200, 37.6050),
   (55.8600, 37.5500), (55.9100, 37.4800), (55.9700, 37.4000), (56.0300, 37.3000)]), "from": 1851, "kind": "rail", "width_m": 14},
 {"name": "Nizhny Novgorod railway (≈)", "path": L([STA_KUR, (55.7550, 37.6900), (55.7500, 37.7500), (55.7400, 37.8500),
   (55.7300, 37.9500), (55.7200, 38.1000)]), "from": 1862, "kind": "rail", "width_m": 14},
 {"name": "Customs rampart line (≈)", "path": L(KK_RING + [KK_RING[0]]), "from": 1742, "kind": "road", "width_m": 18},
 {"name": "Moscow Ring Road (≈)", "path": L(MKAD_RING + [MKAD_RING[0]]), "from": 1962, "kind": "motorway", "width_m": 40},
]

FIRE_1238 = KITAY_P
fires = [
 {"year": 1237.95, "poly": L([(55.7488, 37.6100), (55.7565, 37.6160), (55.7600, 37.6260), (55.7500, 37.6350)]),
  "duration_s": 6, "plumes": 5},
 {"year": 1547.4, "poly": L(WHITE_P), "duration_s": 5, "plumes": 6},
 {"year": 1571.4, "poly": L(GARDEN_P), "duration_s": 6, "plumes": 8},
 {"year": 1812.71, "poly": L([(55.7360, 37.6000), (55.7600, 37.5850), (55.7720, 37.6100), (55.7700, 37.6450),
   (55.7550, 37.6570), (55.7330, 37.6450), (55.7300, 37.6150)]), "duration_s": 7, "plumes": 9},
]
smoke = [
 {"at": list(KREM), "from": 1237.9, "to": 1238.3, "scale": 0.4},
 {"at": list(KREM), "from": 1382, "to": 1383, "scale": 0.3},
 {"at": list(REDSQ), "from": 1571.38, "to": 1571.6, "scale": 0.6},
 {"at": list(KREM), "from": 1812.7, "to": 1812.82, "scale": 0.7},
 {"at": list(CHRIST), "from": 1931.92, "to": 1932.1, "scale": 0.3},
 {"at": (55.7650, 37.4500), "from": 1941.8, "to": 1942.05, "scale": 0.5},
]
camps = [{"poly": L([(55.6800, 37.6000), (55.7000, 37.5700), (55.7150, 37.6000), (55.7000, 37.6300)]),
          "from": 1571.3, "to": 1571.45, "count": 120}]

timed_water = [{"name": "Moskva Pool (≈ on the cathedral site)", "poly": L(oval(CHRIST, 65, 65, n=12)),
                "from": 1958, "to": 1994}]


def lab(en, tr, at, frm=None, to=None, kind="place", now=None, lift=None):
    d = {"text": T(en, tr), "at": list(at), "kind": kind}
    if frm is not None: d["from"] = frm
    if to is not None: d["to"] = to
    if now: d["now"] = T(*now)
    if lift: d["lift_m"] = lift
    return d


labels = [
 lab("MOSKVA RIVER", "MOSKOVA NEHRİ", (55.7475, 37.6000), kind="water", to=1584),
 lab("MOSKVA RIVER", "MOSKOVA NEHRİ", (55.7200, 37.5800), kind="water", frm=1731, to=1774),
 lab("Kremlin", "Kremlin", KREM, 1147, 1238.2, lift=20),
 lab("Neglinnaya River", "Neglinnaya Nehri", (55.7540, 37.6145), 1147, 1366, kind="water",
     now=("Alexander Garden", "Aleksandr Bahçesi")),
 lab("Dormition Cathedral", "Uspenski Katedrali", DORM, 1475, 1484, lift=40),
 lab("Red Square", "Kızıl Meydan", REDSQ, 1496, 1504, kind="region"),
 lab("Ivan the Great Bell Tower", "Büyük İvan Çan Kulesi", IVAN, 1505, 1519, lift=90),
 lab("Zaryadye", "Zaryadye", ZARYAD, 1520, 1534, now=("Zaryadye Park", "Zaryadye Parkı")),
 lab("Kitay-gorod wall", "Kitay-gorod suru", (55.7590, 37.6280), 1535, 1546,
     now=("a stretch survives behind the Metropol", "bir parçası Metropol'ün ardında")),
 lab("St Basil's Cathedral", "Aziz Vasil Katedrali", BASIL, 1555, 1570, lift=60),
 lab("White City wall", "Beyaz Şehir suru", (55.7655, 37.6055), 1585, 1590, now=("Boulevard Ring", "Bulvar Halkası")),
 lab("Earth Rampart", "Toprak Sur", (55.7595, 37.5815), 1613, 1653, now=("Garden Ring", "Bahçe Halkası")),
 lab("Zamoskvorechye", "Zamoskvoreçye", DIST["Zamoskvorechye"], 1591, 1653),
 lab("Kazan Cathedral", "Kazan Katedrali", KAZAN, 1636, 1653, now=("rebuilt in 1993", "1993'te yeniden yapıldı"), lift=30),
 lab("Sukharev Tower", "Suharev Kulesi", SUKHAREV, 1692, 1711, lift=70),
 lab("Customs rampart", "Gümrük suru", KKVAL, 1742, 1770, now=("streets named '... Val'", "adı '... Val' olan caddeler")),
 lab("Red Gate", "Kızıl Kapı", REDGATE, 1753, 1774, now=("Krasnye Vorota square and metro", "Krasnıye Vorota meydanı ve metrosu"),
     lift=30),
 lab("Tverskoy Boulevard", "Tverskoy Bulvarı", (55.7615, 37.6020), 1796, 1811),
 lab("Kremlin", "Kremlin", KREM, 1812, 1812.8, lift=40),
 lab("Garden Ring", "Bahçe Halkası", (55.7695, 37.5960), 1818, 1824),
 lab("Alexander Garden", "Aleksandr Bahçesi", ALEXG, 1819, 1824),
 lab("Bolshoi Theatre", "Bolşoy Tiyatrosu", BOLSHOI, 1825, 1850, lift=40),
 lab("Saint Petersburg Station", "St. Petersburg Garı", STA_LEN, 1851, 1881, lift=25),
 lab("Cathedral of Christ the Saviour", "Kurtarıcı İsa Katedrali", CHRIST, 1883, 1899, lift=110),
 lab("Lenin's Mausoleum", "Lenin'in Anıtmezarı", MAUS, 1924, 1930, lift=15),
 lab("Resurrection Gate", "Diriliş Kapısı", RESURR, 1924, 1930, now=("rebuilt in 1996", "1996'da yeniden yapıldı"), lift=25),
 lab("Sukharev Tower", "Suharev Kulesi", SUKHAREV, 1934, 1934.9, lift=70),
 lab("Moscow State University", "Moskova Devlet Üniversitesi", MSU, 1953, 1959, lift=250),
 lab("Moskva Pool", "Moskova Havuzu", POOL, 1958, 1994, now=("Cathedral of Christ the Saviour", "Kurtarıcı İsa Katedrali")),
 lab("Luzhniki Stadium", "Lujniki Stadı", LUZH, 1956, 1959, lift=50),
 lab("Kuntsevo", "Kuntsevo", DIST["Kuntsevo"], 1960), lab("Tushino", "Tuşino", DIST["Tushino"], 1960),
 lab("Perovo", "Perovo", DIST["Perovo"], 1960), lab("Lyublino", "Lyublino", DIST["Lyublino"], 1960),
 lab("Babushkin", "Babuşkin", DIST["Babushkin"], 1960),
 lab("Zelenograd", "Zelenograd", DIST["Zelenograd"], 1960),
 lab("Ostankino Tower", "Ostankino Kulesi", OSTANK, 1967, 1979, lift=560),
 lab("Rossiya Hotel", "Rossiya Oteli", ZARYAD, 1967, 1979, now=("Zaryadye Park", "Zaryadye Parkı"), lift=50),
 lab("Rossiya Hotel", "Rossiya Oteli", ZARYAD, 2002, 2005, now=("Zaryadye Park", "Zaryadye Parkı"), lift=50),  # not in 1980–2001: there it sat on top of the population counter
 lab("Kitay-gorod", "Kitay-gorod", DIST["Kitay-gorod"], 1991),
 lab("Troitsk", "Troitsk", DIST["Troitsk"], 2012.5), lab("Shcherbinka", "Şçerbinka", DIST["Shcherbinka"], 2012.5),
 lab("Moscow City", "Moskova City", DIST["Moscow City"], 2017, lift=400),
]

city = {
 "slug": "moscow", "seed": 1147, "long_ok": True,
 "name": T("Moscow", "Moskova"),
 "intro": T("880 Years in 9 Minutes", "9 Dakikada 880 Yıl"), "intro_seconds": 3,
 "cold_open": {"seconds": 7, "hold": 4.5,
               "kicker": T("880 years · from a timber fort to a megacity", "880 yıl · ahşap bir kaleden megakente"),
               "camera": {"center": [55.7480, 37.6000], "dist_km": 16.0}},
 "people_notes": True,
 "closing_question": T("When did your family's story in Moscow begin?", "Ailenizin Moskova hikâyesi hangi yıl başladı?"),
 "music": {"style": "eras"},
 "geo": {"bbox": [55.36, 37.05, 56.06, 38.20], "cell_m": 120, "core_bbox": [55.70, 37.50, 55.80, 37.70],
         "core_cell_m": 30, "lakes_from": 1937},
 "view": {"azimuth_deg": 0, "pitch_deg": 46, "fov": 34},
 "render": {"vertical_exaggeration": 1.6},
 "segments": S,
 "districts": districts,
 "walls": walls, "bridges": bridges, "roads": roads, "landmarks": landmarks,
 "fires": fires, "smoke": smoke, "camps": camps, "timed_water": timed_water,
 "open_spaces": [{"name": n, "poly": L(p)} for n, p in [
  ("Red Square (≈)", REDSQ_P), ("Alexander Garden (≈)", ALEXG_P), ("Losiny Ostrov (≈)", LOSINY),
  ("Izmailovo Park (≈)", IZMAIL), ("Sokolniki Park (≈)", SOKOL), ("Bitsa Park (≈)", BITSA),
  ("Gorky Park / Neskuchny Garden (≈)", GORKY), ("Sparrow Hills (≈)", SPARROW), ("Kuzminki (≈)", KUZMINKI),
  ("Timiryazev Park (≈)", TIMIR), ("Kolomenskoye (≈)", KOLOM)]],
 "labels": labels,
 "youtube": {
  "title": T("Moscow: 880 Years in 9 Minutes (3D Timelapse)", "Moskova: 9 Dakikada 880 Yıl (3D Timelapse)"),
  "description": T(
   "In 1147 the chronicles first named Moscow; in 1156 Yuri Dolgoruky ringed the hilltop with a timber wall. Watch the "
   "city grow from that wooden fort — the Mongol burning, the white-stone and then red-brick Kremlin, Red Square and St "
   "Basil's, the fire of 1571, three rings of walls, the move of the capital to St Petersburg, Napoleon and the fire of "
   "1812, the Garden Ring and the Bolshoi, the railways, the Soviet capital, the metro, the Battle of Moscow, the Seven "
   "Sisters, the ring road, Ostankino, the 1980 Olympics, the rebuilt Cathedral of Christ the Saviour, New Moscow and "
   "Moscow City — up to about 13.3 million people today, with the year and the population on screen.",
   "1147'de kronikler Moskova'yı ilk kez andı; 1156'da Yuri Dolgorukiy tepeyi ahşap bir surla çevirdi. Şehrin bu ahşap "
   "kaleden büyümesini izleyin — Moğol yangını, önce beyaz taş sonra kırmızı tuğla Kremlin, Kızıl Meydan ve Aziz Vasil, "
   "1571 yangını, üç sur halkası, başkentin St. Petersburg'a taşınması, Napolyon ve 1812 yangını, Bahçe Halkası ve "
   "Bolşoy, demiryolları, Sovyet başkenti, metro, Moskova Muharebesi, Yedi Kız Kardeş, çevre yolu, Ostankino, 1980 "
   "Olimpiyatları, yeniden yapılan Kurtarıcı İsa Katedrali, Yeni Moskova ve Moskova City — bugünkü yaklaşık 13,3 milyon "
   "kişiye kadar; yıl ve nüfus ekranda."),
  "tags": ["moscow history", "history of moscow", "moscow kremlin", "3d timelapse", "city evolution", "how moscow grew",
           "moscow timelapse", "russia history", "red square", "fire of moscow 1812", "garden ring", "urban history"],
  "hashtags": ["#Moscow", "#History", "#Timelapse"],
  "playlist": T("Cities of Europe", "Avrupa Şehirleri"),
  "thumb": {"line1": T("Moscow", "Moskova"), "line2": T("1147 → TODAY", "1147 → BUGÜN"),
            "line3": T("From a timber fort to a megacity", "Ahşap bir kaleden megakente"),
            "extra": "&pitch=30&az=0&cam=55.7520,37.6200,3.5", "style": "v2"},
 },
 "sources": [],
}
total = sum(s_["seconds"] for s_ in S) + city["cold_open"]["seconds"]
mins = round(total / 60)
city["intro"] = T(f"880 Years in {mins} Minutes", f"{mins} Dakikada 880 Yıl")
city["youtube"]["title"] = T(f"Moscow: 880 Years in {mins} Minutes (3D Timelapse)",
                             f"Moskova: {mins} Dakikada 880 Yıl (3D Timelapse)")
city["sources"] = json.load(open(os.path.join(HERE, "_sources.json")))
json.dump(city, open(os.path.join(HERE, "city.json"), "w"), ensure_ascii=False, indent=1)
print("segments", len(S), "duration", total, "s =", f"{int(total) // 60}:{int(total) % 60:02d}")
