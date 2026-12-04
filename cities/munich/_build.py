"""Builds cities/munich/city.json. Every date/figure is from research.md (sources listed there).
Run: python3 cities/munich/_build.py
Footprints of growth are simplified reconstructions (marked ≈); landmark points are Wikipedia infobox coordinates where
research.md says so, otherwise ≈ placements."""
import json, math, os

T = lambda en, tr: {"en": en, "tr": tr}
HERE = os.path.dirname(os.path.abspath(__file__))
LAT0 = 48.14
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


def grow(pts, f):
    """scale a ring around its centroid"""
    cy = sum(p[0] for p in pts) / len(pts); cx = sum(p[1] for p in pts) / len(pts)
    return [(cy + (a - cy) * f, cx + (b - cx) * f) for a, b in pts]


# ------------------------------------------------------------------ points (research.md "Coordinates")
MARIEN = (48.1373, 11.5755)        # WP Marienplatz 48.1373, 11.5755
FRAUEN = (48.13861, 11.57389)      # WP Frauenkirche
KARLSTOR = (48.13901, 11.56677)    # WP Karlstor
ODEON = (48.1422, 11.5775)         # WP Odeonsplatz
NYMPH = (48.158056, 11.503611)     # WP Nymphenburg Palace
HBF = (48.14083, 11.55500)         # WP München Hauptbahnhof
NEUP = (48.1000, 11.6500)          # WP Neuperlach
OLYP = (48.1700, 11.5500)          # Wikiwand Olympiapark 48.17, 11.55 (low precision)
LUDBR = (48.1314, 11.5858)         # muenchen.de Ludwigsbrücke (map pin)
# ≈ placements (no infobox point opened)
PETER = (48.1364, 11.5757)         # ≈ St Peter's, just south of Marienplatz (Petersbergl)
ALTERHOF = (48.1386, 11.5781)      # ≈ Alter Hof, north-east of Marienplatz
ISARTOR = (48.1352, 11.5822)       # ≈ Isartor, east end of the Tal
SENDTOR = (48.1340, 11.5673)       # ≈ Sendlinger Tor
NEUVESTE = (48.1416, 11.5812)      # ≈ Neuveste, NE corner of the Residenz
RESIDENZ = (48.1410, 11.5795)      # ≈ Residenz
VIKTUALIEN = (48.1351, 11.5762)    # ≈ Viktualienmarkt
FELD = (48.1418, 11.5774)          # ≈ Feldherrnhalle, south side of Odeonsplatz
SIEG = (48.1524, 11.5822)          # ≈ Siegestor, north end of Ludwigstraße (≈1 km, munich.travel)
MAXEUM = (48.1365, 11.5948)        # ≈ Maximilianeum, east bank of the Isar
THERESE = (48.1316, 11.5497)       # ≈ Theresienwiese (Ludwigsvorstadt)
HACKER = (48.1420, 11.5482)        # ≈ Hackerbrücke (first station 1839, "Marsfeld")
OTOWER = (48.1743, 11.5537)        # ≈ Olympiaturm
OSTAD = (48.1731, 11.5466)         # ≈ Olympic stadium
ARENA = (48.2188, 11.6247)         # ≈ Allianz Arena, Fröttmaning
ENGL = (48.1600, 11.5950)          # ≈ English Garden (middle)
HAID = (48.1290, 11.5970)          # ≈ Haidhausen
AU = (48.1250, 11.5840)            # ≈ Au
GIES = (48.1110, 11.5800)          # ≈ Giesing
SCHWAB = (48.1640, 11.5830)        # ≈ Schwabing
NEUH = (48.1550, 11.5350)          # ≈ Neuhausen
SENDL = (48.1170, 11.5450)         # ≈ Sendling
BOGEN = (48.1500, 11.6150)         # ≈ Bogenhausen
LAIM = (48.1380, 11.5050)          # ≈ Laim
PASING = (48.1500, 11.4620)        # ≈ Pasing
MOOS = (48.1800, 11.5150)          # ≈ Moosach
MILB = (48.1850, 11.5700)          # ≈ Milbertshofen
BERG = (48.1240, 11.6300)          # ≈ Berg am Laim
RAMERS = (48.1120, 11.6150)        # ≈ Ramersdorf
THALK = (48.1000, 11.5450)         # ≈ Thalkirchen
PERLACH = (48.0920, 11.6400)       # ≈ (old) Perlach
TRUD = (48.1250, 11.6650)          # ≈ Trudering
SOLLN = (48.0780, 11.5250)         # ≈ Solln
ALLACH = (48.1900, 11.4650)        # ≈ Allach
AUBING = (48.1550, 11.4150)        # ≈ Aubing
FOEHR = (48.1630, 11.6200)         # ≈ Oberföhring (Föhring, by the Isar)
MAXV = (48.1480, 11.5700)          # ≈ Maxvorstadt
LUDV = (48.1330, 11.5560)          # ≈ Ludwigsvorstadt


# ------------------------------------------------------------------ timeline
def seg(frm, to, sec, era, city, title=None, sub=None, pop=None, cam=None, chapter=None):
    d = {"from": frm, "to": to, "seconds": sec, "era": era, "city_name": city}
    if title: d["title"] = title; d["sub"] = sub
    if pop is not None: d["population"] = pop
    if cam: d["camera"] = {"center": [cam[0], cam[1]], "dist_km": cam[2]}
    if chapter: d["chapter"] = chapter
    return d


FOUND = T("Founding", "Kuruluş"); DUC = T("Ducal Munich", "Dükalık Münih'i"); EMP = T("The Emperor's City", "İmparatorun Şehri")
CAP = T("Capital of Bavaria", "Bavyera'nın Başkenti"); BAR = T("Baroque Munich", "Barok Münih")
ROY = T("Royal Capital", "Krallık Başkenti"); IND = T("Industrial Age", "Sanayi Çağı")
WAR = T("Revolution & War", "Devrim ve Savaş"); MOD = T("Modern Munich", "Modern Münih"); TODAY = T("Today", "Bugün")
MU = T("Munich", "Münih")

# sourced anchors (year, people) — research.md; log-interpolated between them. No sourced figure before 1369.
ANCH = [(1369, 10810), (1396, 11267), (1440, 9488), (1462, 12614), (1500, 13447), (1600, 18000), (1630, 20000),
        (1700, 24000), (1722, 29097), (1750, 32000), (1771, 31000), (1781, 37840), (1794, 34277), (1801, 40450),
        (1810, 40638), (1813, 51396), (1824, 62290), (1830, 71375), (1840, 82736), (1846, 94830), (1852, 106715),
        (1855, 132112), (1861, 148201), (1871, 169693), (1880, 230023), (1890, 349024), (1900, 499959),
        (1910, 596467), (1913, 640000), (1916, 594096), (1919, 630711), (1925, 680704), (1933, 735388),
        (1939, 829318), (1940, 834500), (1945.35, 550000), (1945.99, 674154), (1946.8, 751967), (1950, 823892),
        (1955, 929808), (1957.96, 1000000), (1960, 1055457), (1970, 1311978), (1972, 1338924), (1980, 1298941),
        (1990, 1229026), (2000, 1210223), (2015.35, 1500000), (2024.99, 1603776), (2026.83, 1608040)]


def P(y):
    if y > ANCH[-1][0]: y = ANCH[-1][0]
    for (y0, p0), (y1, p1) in zip(ANCH, ANCH[1:]):
        if y0 <= y <= y1:
            u = (y - y0) / (y1 - y0); v = math.exp(math.log(p0) + (math.log(p1) - math.log(p0)) * u)
            return int(round(v, -2 if v < 100000 else -3))
    raise ValueError(y)


PI = lambda a, b: [P(a), P(b)]
C0 = (48.1372, 11.5765)   # old town
S = [
 seg(1100, 1157, 11, FOUND, MU, T("The Monks' Hill", "Keşişlerin Tepesi"),
     T("Before 1158: monks live around a small church on a low hill, the Petersbergl",
       "1158'den önce: keşişler alçak bir tepedeki küçük bir kilisenin çevresinde yaşar: Petersbergl"),
     cam=(48.1368, 11.5770, 2.0), chapter=T("A Bridge for Salt", "Tuz İçin Bir Köprü")),
 seg(1158, 1174, 11, FOUND, MU, T("Henry the Lion's Bridge", "Aslan Henry'nin Köprüsü"),
     T("1158: Duke Henry the Lion burns the Föhring bridge and builds his own here, with a market",
       "1158: Dük Aslan Henry, Föhring köprüsünü yakar ve kendi köprüsünü pazarıyla buraya kurar"),
     cam=(48.1350, 11.5800, 2.4)),
 seg(1175, 1179, 11, FOUND, MU, T("A Walled Town", "Surlu Bir Kasaba"),
     T("1175: Munich becomes a city and gets a wall, about 1.5 km around",
       "1175: Münih şehir olur ve yaklaşık 1,5 km'lik bir sur kazanır"),
     cam=(48.1372, 11.5765, 1.8)),
 seg(1180, 1254, 11, DUC, MU, T("The Wittelsbachs", "Wittelsbach Hanedanı"),
     T("1180: Otto I Wittelsbach becomes Duke of Bavaria; his family rules until 1918",
       "1180: I. Otto Wittelsbach Bavyera Dükü olur; ailesi 1918'e dek hüküm sürer"),
     cam=(48.1372, 11.5765, 2.2), chapter=T("Ducal Munich", "Dükalık Münih'i")),
 seg(1255, 1284, 11, DUC, MU, T("A Duke Moves In", "Dük Şehre Yerleşiyor"),
     T("1255: Munich becomes the dukes' seat; they live in the Alter Hof",
       "1255: Münih dükalık merkezi olur; dükler Alter Hof'ta yaşar"),
     cam=(48.1380, 11.5775, 1.6)),
 seg(1285, 1301, 6, DUC, MU, cam=(48.1372, 11.5760, 2.6)),
 seg(1302, 1326, 11, DUC, MU, T("The Second Ring", "İkinci Sur"),
     T("1285–1337: a larger wall rises, with gates such as the Neuhauser Tor (1302)",
       "1285–1337: daha büyük bir sur yükselir; Neuhauser Kapısı (1302) gibi kapılarıyla"),
     cam=(48.1375, 11.5750, 2.8)),
 seg(1327, 1327.9, 11, EMP, MU, T("The Fire of 1327", "1327 Yangını"),
     T("13 February 1327: a fire destroys about a third of the town, St Peter's with it",
       "13 Şubat 1327: bir yangın kasabanın üçte birini, Aziz Petrus kilisesiyle birlikte yok eder"),
     cam=(48.1368, 11.5762, 1.8), chapter=T("The Emperor's City", "İmparatorun Şehri")),
 seg(1328, 1336, 11, EMP, MU, T("An Emperor in Munich", "Münih'te Bir İmparator"),
     T("1328: Duke Louis is crowned emperor; the Alter Hof becomes an imperial residence",
       "1328: Dük Louis imparator olarak taç giyer; Alter Hof imparatorluk sarayı olur"),
     cam=(48.1382, 11.5778, 1.6)),
 seg(1337, 1348, 11, EMP, MU, T("The Isartor", "Isartor"),
     T("1337: the Isartor, the gate on the road to the Isar bridge, completes the new wall",
       "1337: Isar köprüsüne giden yol üzerindeki Isartor, yeni suru tamamlar"),
     cam=(48.1355, 11.5810, 1.6)),
 seg(1349, 1384, 11, EMP, MU, T("The Black Death", "Kara Ölüm"),
     T("1349: the Black Death strikes Munich; by 1369 about 10,800 people live here",
       "1349: Kara Ölüm Münih'i vurur; 1369'da burada yaklaşık 10.800 kişi yaşar"),
     pop=P(1369), cam=(48.1372, 11.5760, 2.4)),
 seg(1385, 1467, 11, EMP, MU, T("The New Castle", "Yeni Kale"),
     T("1385: the dukes begin the Neuveste, a new castle that will grow into the Residenz",
       "1385: dükler Neuveste'ye başlar; bu yeni kale zamanla Residenz'e dönüşecek"),
     pop=PI(1385, 1467), cam=(48.1405, 11.5800, 1.8)),
 seg(1468, 1504, 11, EMP, MU, T("The Frauenkirche", "Frauenkirche"),
     T("1468–1488: the Frauenkirche rises in only 20 years; its towers reach 99 m",
       "1468–1488: Frauenkirche yalnızca 20 yılda yükselir; kuleleri 99 m'ye ulaşır"),
     pop=PI(1468, 1504), cam=(48.1386, 11.5739, 1.6)),
 seg(1505, 1596, 11, CAP, MU, T("Capital of Bavaria", "Bavyera'nın Başkenti"),
     T("1506: the reunited Duchy of Bavaria makes Munich its capital",
       "1506: yeniden birleşen Bavyera Dükalığı Münih'i başkent yapar"),
     pop=PI(1505, 1596), cam=(48.1380, 11.5770, 2.6), chapter=T("Capital of Bavaria", "Bavyera'nın Başkenti")),
 seg(1597, 1631, 11, CAP, MU, T("Bastions and a Moat", "Tabyalar ve Hendek"),
     T("1619–1640: Maximilian I rings the city with bastions and a moat up to 30 m wide",
       "1619–1640: I. Maximilian şehri tabyalarla ve 30 m'ye varan bir hendekle çevirir"),
     pop=PI(1597, 1631), cam=(48.1375, 11.5755, 3.0)),
 seg(1632, 1637, 11, CAP, MU, T("Swedes and Plague", "İsveçliler ve Veba"),
     T("1632: King Gustavus Adolphus of Sweden occupies Munich; plague follows in 1634–1635",
       "1632: İsveç Kralı Gustav Adolf Münih'i işgal eder; 1634–1635'te veba gelir"),
     pop=PI(1632, 1637), cam=(48.1375, 11.5760, 2.4)),
 seg(1638, 1663, 11, BAR, MU, T("Mary's Column", "Meryem Sütunu"),
     T("1638: the Mariensäule rises on the market square to mark the end of Swedish rule",
       "1638: İsveç işgalinin bitişini anmak için pazar meydanına Meryem Sütunu dikilir"),
     pop=PI(1638, 1663), cam=(48.1373, 11.5755, 1.4), chapter=T("Baroque Munich", "Barok Münih")),
 seg(1664, 1703, 11, BAR, MU, T("Nymphenburg Palace", "Nymphenburg Sarayı"),
     T("1664: a summer palace is begun west of town to celebrate the birth of the heir",
       "1664: veliahdın doğumunu kutlamak için şehrin batısında bir yazlık saraya başlanır"),
     pop=PI(1664, 1703), cam=(48.1500, 11.5300, 7.0)),
 seg(1704, 1788, 11, BAR, MU, T("Occupied Again", "Yeniden İşgal"),
     T("1704 and 1742: Austrian Habsburg troops occupy the city",
       "1704 ve 1742: Avusturya Habsburg birlikleri şehri işgal eder"),
     pop=PI(1704, 1788), cam=(48.1375, 11.5760, 3.0)),
 seg(1789, 1790, 11, BAR, MU, T("The English Garden", "İngiliz Bahçesi"),
     T("1789: Count Rumford begins a vast public park on the old royal hunting grounds",
       "1789: Kont Rumford eski kraliyet av alanında devasa bir halk parkına başlar"),
     pop=PI(1789, 1790), cam=(48.1520, 11.5900, 4.5)),
 seg(1791, 1805, 11, BAR, MU, T("The Walls Come Down", "Surlar Yıkılıyor"),
     T("From 1791 the walls are torn down; gates like the Isartor and Karlstor survive",
       "1791'den itibaren surlar yıkılır; Isartor ve Karlstor gibi kapılar ayakta kalır"),
     pop=PI(1791, 1805), cam=(48.1375, 11.5755, 2.6)),
 seg(1806, 1806.9, 11, ROY, MU, T("A Royal Capital", "Krallık Başkenti"),
     T("1806: Munich becomes the capital of the new Kingdom of Bavaria",
       "1806: Münih yeni Bavyera Krallığı'nın başkenti olur"),
     pop=PI(1806, 1806.9), cam=(48.1400, 11.5770, 3.4), chapter=T("Royal Capital", "Krallık Başkenti")),
 seg(1807, 1809, 11, ROY, MU, T("The Viktualienmarkt", "Viktualienmarkt"),
     T("2 May 1807: the king moves the food market off the main square to the Viktualienmarkt",
       "2 Mayıs 1807: kral gıda pazarını ana meydandan Viktualienmarkt'a taşır"),
     pop=PI(1807, 1809), cam=(48.1360, 11.5760, 1.6)),
 seg(1810, 1815, 11, ROY, MU, T("The First Oktoberfest", "İlk Oktoberfest"),
     T("17 October 1810: a horse race for a royal wedding becomes the first Oktoberfest",
       "17 Ekim 1810: bir kraliyet düğünü için yapılan at yarışı ilk Oktoberfest olur"),
     pop=PI(1810, 1815), cam=(48.1340, 11.5560, 2.6)),
 seg(1816, 1838, 11, ROY, MU, T("Ludwigstraße", "Ludwigstraße"),
     T("From 1816 Klenze lays out a grand avenue north for Crown Prince Ludwig",
       "1816'dan itibaren Klenze, Veliaht Ludwig için kuzeye görkemli bir cadde çizer"),
     pop=PI(1816, 1838), cam=(48.1430, 11.5775, 3.0)),
 seg(1839, 1843, 11, ROY, MU, T("The Railway", "Demiryolu"),
     T("1 September 1839: the first station opens, a wooden shed on the Marsfeld",
       "1 Eylül 1839: ilk istasyon açılır; Marsfeld'de ahşap bir baraka"),
     pop=PI(1839, 1843), cam=(48.1410, 11.5600, 3.4)),
 seg(1844, 1847, 11, ROY, MU, T("The Feldherrnhalle", "Feldherrnhalle"),
     T("1841–1844: Gärtner builds the Feldherrnhalle at the southern end of Ludwigstraße",
       "1841–1844: Gärtner, Ludwigstraße'nin güney ucuna Feldherrnhalle'yi inşa eder"),
     pop=PI(1844, 1847), cam=(48.1430, 11.5780, 1.8)),
 seg(1848, 1849, 11, ROY, MU, T("Central Station", "Merkez İstasyonu"),
     T("1 October 1849: the new Central Station building opens; its hall came a year earlier",
       "1 Ekim 1849: yeni Merkez İstasyonu binası açılır; hangarı bir yıl önce açılmıştı"),
     pop=PI(1848, 1849), cam=(48.1410, 11.5560, 2.4)),
 seg(1850, 1853, 11, ROY, MU, T("Maximilianstraße", "Maximilianstraße"),
     T("1850: King Maximilian II begins a new avenue that runs east to the Isar",
       "1850: Kral II. Maximilian doğuya, Isar'a uzanan yeni bir caddeye başlar"),
     pop=PI(1850, 1853), cam=(48.1380, 11.5860, 2.2)),
 seg(1854, 1866, 11, IND, MU, T("Across the Isar", "Isar'ın Ötesi"),
     T("1 October 1854: Au, Haidhausen and Giesing join; the square is named Marienplatz",
       "1 Ekim 1854: Au, Haidhausen ve Giesing katılır; meydanın adı Marienplatz olur"),
     pop=PI(1854, 1866), cam=(48.1290, 11.5860, 4.5), chapter=T("The Growing City", "Büyüyen Şehir")),
 seg(1867, 1889, 6, IND, MU, pop=PI(1867, 1889), cam=(48.1360, 11.5700, 6.0)),
 seg(1890, 1899, 11, IND, MU, T("Schwabing Joins", "Schwabing Katılıyor"),
     T("20 November 1890: the village of Schwabing joins; Munich nears 350,000 people",
       "20 Kasım 1890: Schwabing köyü katılır; Münih 350.000 kişiye yaklaşır"),
     pop=PI(1890, 1899), cam=(48.1500, 11.5800, 6.0)),
 seg(1900, 1912, 11, IND, MU, T("Half a Million", "Yarım Milyon"),
     T("1900: Laim and Thalkirchen join, and about 500,000 people live in Munich",
       "1900: Laim ve Thalkirchen katılır; Münih'te yaklaşık 500.000 kişi yaşar"),
     pop=PI(1900, 1912), cam=(48.1380, 11.5600, 8.0)),
 seg(1913, 1917, 6, IND, MU, pop=PI(1913, 1917), cam=(48.1450, 11.5600, 9.0)),
 seg(1918, 1922, 11, WAR, MU, T("Revolution", "Devrim"),
     T("November 1918: a revolution ends the rule of the Wittelsbachs in Bavaria",
       "Kasım 1918: bir devrim Bavyera'da Wittelsbach yönetimini sona erdirir"),
     pop=PI(1918, 1922), cam=(48.1405, 11.5790, 2.4), chapter=T("Revolution and War", "Devrim ve Savaş")),
 seg(1923, 1937, 11, WAR, MU, T("The Beer Hall Putsch", "Birahane Darbesi"),
     T("9 November 1923: Bavarian police stop a Nazi coup attempt at Odeonsplatz",
       "9 Kasım 1923: Bavyera polisi bir Nazi darbe girişimini Odeonsplatz'da durdurur"),
     pop=PI(1923, 1937), cam=(48.1418, 11.5775, 1.6)),
 seg(1938, 1938.9, 11, WAR, MU, T("Pasing Joins", "Pasing Katılıyor"),
     T("1 April 1938: the town of Pasing joins Munich; in September the Munich Agreement is signed",
       "1 Nisan 1938: Pasing kasabası Münih'e katılır; eylülde Münih Anlaşması imzalanır"),
     pop=PI(1938, 1938.9), cam=(48.1450, 11.5100, 12.0)),
 seg(1939, 1943, 6, WAR, MU, pop=PI(1939, 1943), cam=(48.1400, 11.5600, 10.0)),
 seg(1944, 1945.3, 11, WAR, MU, T("The Bombing", "Bombardıman"),
     T("74 air raids; on 16 July 1944 alone 1,453 people are killed",
       "74 hava saldırısı; yalnızca 16 Temmuz 1944'te 1.453 kişi ölür"),
     pop=PI(1944, 1945.3), cam=(48.1385, 11.5720, 3.0)),
 seg(1945.4, 1956, 11, WAR, MU, T("Rebuilding", "Yeniden İnşa"),
     T("30 April 1945: US troops arrive; the old town is rebuilt on its old street plan",
       "30 Nisan 1945: ABD birlikleri gelir; eski şehir eski sokak planı üzerine yeniden kurulur"),
     pop=PI(1945.4, 1956), cam=(48.1380, 11.5740, 3.4)),
 seg(1957, 1966, 11, MOD, MU, T("One Million", "Bir Milyon"),
     T("15 December 1957: Munich's population reaches one million",
       "15 Aralık 1957: Münih'in nüfusu bir milyona ulaşır"),
     pop=PI(1957, 1966), cam=(48.1400, 11.5700, 14.0), chapter=T("Modern Munich", "Modern Münih")),
 seg(1967, 1971, 11, MOD, MU, T("Neuperlach and the U-Bahn", "Neuperlach ve Metro"),
     T("1967: work begins on Neuperlach; 19 October 1971: the first U-Bahn line opens",
       "1967: Neuperlach'ın inşasına başlanır; 19 Ekim 1971: ilk metro hattı açılır"),
     pop=PI(1967, 1971), cam=(48.1200, 11.6200, 9.0)),
 seg(1972, 1991, 11, MOD, MU, T("The Olympic Games", "Olimpiyat Oyunları"),
     T("1972: the Olympics fill a new park on an old airfield and a hill of war rubble",
       "1972: Olimpiyatlar eski bir havaalanı ve savaş molozundan bir tepe üstündeki yeni parkta"),
     pop=PI(1972, 1991), cam=(48.1720, 11.5500, 3.0)),
 seg(1992, 2004, 6, TODAY, MU, pop=PI(1992, 2004), cam=(48.1500, 11.5800, 14.0)),
 seg(2005, 2014, 11, TODAY, MU, T("The Allianz Arena", "Allianz Arena"),
     T("30 May 2005: the Allianz Arena opens on the Fröttmaning heath",
       "30 Mayıs 2005: Allianz Arena, Fröttmaning fundalığında açılır"),
     pop=PI(2005, 2014), cam=(48.2170, 11.6230, 2.6), chapter=T("Munich Today", "Bugünün Münih'i")),
 seg(2015, 2025, 11, TODAY, MU, T("1.5 Million", "1,5 Milyon"),
     T("8 May 2015: Munich passes 1.5 million inhabitants",
       "8 Mayıs 2015: Münih 1,5 milyon nüfusu geçer"),
     pop=PI(2015, 2025), cam=(48.1400, 11.5700, 16.0)),
 seg(2026, 2026, 16, TODAY, MU, T("Munich Today", "Bugünün Münih'i"),
     T("From a bridge and a market in 1158 to about 1.61 million people today",
       "1158'de bir köprü ve bir pazardan bugün yaklaşık 1,61 milyon kişiye"),
     pop=[1603776, 1608040], cam=(48.1400, 11.5750, 18.0)),
]
for s_ in S:   # pacing
    if s_.get("title"): s_["seconds"] = 16 if s_["to"] == 2026 else 11.4

# ------------------------------------------------------------------ geography of growth (≈ reconstructions, research.md)
RING1 = oval((48.1374, 11.5758), 270, 210, n=18)          # first wall 1175, ≈1.5 km (munich.travel); Hofgraben/Färbergraben
RING2 = [KARLSTOR, (48.1408, 11.5672), (48.1424, 11.5700), (48.1428, 11.5760), (48.1427, 11.5815), (48.1408, 11.5842),
         (48.1385, 11.5850), (48.1365, 11.5843), ISARTOR, (48.1336, 11.5792), (48.1328, 11.5745), (48.1331, 11.5700),
         SENDTOR, (48.1365, 11.5662)]
BASTION = grow(RING2, 1.13)
MARKET_SQ = oval(MARIEN, 70, 40, n=10)
VIKT_SQ = oval(VIKTUALIEN, 70, 45, n=10)
LEHEL = [(48.1408, 11.5845), (48.1430, 11.5835), (48.1440, 11.5870), (48.1400, 11.5905), (48.1350, 11.5875),
         (48.1345, 11.5840), (48.1365, 11.5848)]
AU_P = [(48.1300, 11.5880), (48.1282, 11.5822), (48.1250, 11.5790), (48.1200, 11.5760), (48.1185, 11.5850), (48.1250, 11.5900)]   # east bank (≈)
HAID_P = [(48.1360, 11.5920), (48.1340, 11.6080), (48.1250, 11.6080), (48.1230, 11.5930), (48.1290, 11.5895)]
GIES_P = [(48.1180, 11.5800), (48.1170, 11.5960), (48.1020, 11.5980), (48.0980, 11.5780), (48.1080, 11.5720)]
MAXV_P = [(48.1430, 11.5600), (48.1528, 11.5600), (48.1530, 11.5800), (48.1440, 11.5800), (48.1430, 11.5700)]
LUDV_P = [(48.1405, 11.5470), (48.1400, 11.5640), (48.1340, 11.5660), (48.1280, 11.5590), (48.1300, 11.5460)]
ISARV_P = [(48.1330, 11.5690), (48.1328, 11.5785), (48.1300, 11.5805), (48.1265, 11.5770), (48.1225, 11.5705), (48.1240, 11.5650), (48.1290, 11.5620)]   # west bank (≈)
SCHWAB_P = [(48.1530, 11.5650), (48.1720, 11.5650), (48.1740, 11.5900), (48.1560, 11.5880)]
NEUH_P = [(48.1430, 11.5280), (48.1620, 11.5250), (48.1630, 11.5580), (48.1440, 11.5590)]
SENDL_P = [(48.1260, 11.5300), (48.1270, 11.5560), (48.1150, 11.5580), (48.1050, 11.5400), (48.1150, 11.5250)]
BOGEN_P = [(48.1380, 11.6000), (48.1600, 11.6050), (48.1600, 11.6300), (48.1400, 11.6300)]
NYMPHV_P = [(48.1500, 11.5020), (48.1690, 11.5060), (48.1680, 11.5250), (48.1500, 11.5260)]
LAIM_P = [(48.1300, 11.4900), (48.1460, 11.4900), (48.1450, 11.5250), (48.1300, 11.5250)]
PASING_P = oval(PASING, 1500, 1100, n=14)
MOOS_P = oval(MOOS, 1500, 1000, n=14)
MILB_P = oval(MILB, 1400, 900, n=14)
BERG_P = [(48.1300, 11.6080), (48.1300, 11.6450), (48.1100, 11.6450), (48.1100, 11.6080)]
OLYV_P = oval((48.1800, 11.5470), 450, 300, n=12)
NEUP_P = oval(NEUP, 1500, 1100, rot_deg=20, n=16)
VILLAGES = [oval(HAID, 160, 120, n=10), oval(GIES, 160, 120, n=10), oval(SCHWAB, 160, 120, n=10),
            oval(FOEHR, 160, 120, n=10), oval(SENDL, 150, 110, n=10), oval(PASING, 180, 130, n=10)]

ENGL_P = [(48.1445, 11.5850), (48.1452, 11.5910), (48.1560, 11.5975), (48.1680, 11.6030), (48.1800, 11.6080),
          (48.1850, 11.6070), (48.1820, 11.5990), (48.1680, 11.5920), (48.1560, 11.5870), (48.1470, 11.5840)]
HOFGARTEN_P = [(48.1433, 11.5778), (48.1448, 11.5778), (48.1448, 11.5832), (48.1433, 11.5832)]
THERESE_P = oval(THERESE, 360, 330, n=14)
OLY_PARK = oval(OLYP, 900, 600, n=16)
NYMPH_PARK = [(48.1520, 11.4780), (48.1640, 11.4780), (48.1640, 11.4990), (48.1520, 11.4990)]
INNER = [L(RING2), L(LEHEL), L(AU_P), L(HAID_P), L(GIES_P), L(MAXV_P), L(LUDV_P), L(ISARV_P), L(SCHWAB_P), L(NEUH_P),
         L(SENDL_P), L(BOGEN_P), L(NYMPHV_P), L(LAIM_P), L(PASING_P), L(MOOS_P), L(MILB_P), L(BERG_P)]
GREEN = [L(ENGL_P), L(HOFGARTEN_P), L(THERESE_P), L(OLY_PARK), L(NYMPH_PARK)]
GREATER = [(48.2150, 11.4600), (48.2200, 11.5800), (48.2000, 11.6600), (48.1500, 11.6900), (48.0950, 11.6700),
           (48.0700, 11.6000), (48.0750, 11.5000), (48.1100, 11.4400), (48.1700, 11.4200)]
OUTER = [(48.2450, 11.4100), (48.2480, 11.5600), (48.2300, 11.6800), (48.1700, 11.7300), (48.0800, 11.7200),
         (48.0500, 11.6200), (48.0550, 11.4800), (48.1100, 11.3800), (48.1900, 11.3700)]


def D(name, style, poly, frm, to, dens, grain, grow_, **kw):
    d = {"name": name, "style": style, "poly": L(poly), "from": frm, "to": to, "density": dens, "grain_m": grain,
         "grow_from": list(grow_)}
    d.update(kw); return d


SQ = [L(MARKET_SQ)]
districts = [
 D("Monks' settlement on the Petersbergl (≈)", "celtic", oval(PETER, 90, 70, n=10), 1100, 1150, 0.4, 35, PETER),
 D("Haidhausen village (≈)", "celtic", VILLAGES[0], 1100, 1140, 0.35, 45, HAID),
 D("Giesing village (≈)", "celtic", VILLAGES[1], 1100, 1140, 0.35, 45, GIES),
 D("Schwabing village (≈)", "celtic", VILLAGES[2], 1100, 1140, 0.35, 45, SCHWAB),
 D("Föhring (≈)", "celtic", VILLAGES[3], 1100, 1140, 0.35, 45, FOEHR),
 D("Sendling village (≈)", "celtic", VILLAGES[4], 1100, 1140, 0.3, 45, SENDL),
 D("Pasing village (≈)", "celtic", VILLAGES[5], 1100, 1140, 0.3, 45, PASING),
 D("Market settlement (≈)", "medieval", oval((48.1372, 11.5762), 220, 170, n=14), 1158, 1174, 0.6, 40, MARIEN, holes=SQ),
 D("First walled town (≈)", "medieval", RING1, 1175, 1250, 0.75, 42, MARIEN, holes=SQ),
 D("Town of the second ring (≈)", "medieval", RING2, 1285, 1345, 0.65, 48, (48.1370, 11.5720), holes=[L(RING1)] + SQ),
 D("Town rebuilt after 1327 (≈)", "medieval", RING1, 1328, 1345, 0.78, 42, PETER, holes=SQ),
 D("Renaissance and Baroque town (≈)", "stone", RING2, 1500, 1660, 0.8, 50, MARIEN, holes=SQ + [L(VIKT_SQ)]),
 D("Au suburb (≈)", "medieval", AU_P, 1600, 1750, 0.45, 55, (48.1280, 11.5830)),
 D("Lehel (≈)", "stone", LEHEL, 1700, 1820, 0.6, 55, (48.1380, 11.5860)),
 D("Haidhausen (≈)", "medieval", HAID_P, 1700, 1800, 0.35, 60, HAID),
 D("Maxvorstadt (≈)", "georgian", MAXV_P, 1808, 1870, 0.7, 65, (48.1440, 11.5720), grid_deg=0),
 D("Ludwigsvorstadt (≈)", "victorian", LUDV_P, 1840, 1890, 0.65, 70, (48.1390, 11.5620), holes=[L(THERESE_P)]),
 D("Isarvorstadt (≈)", "victorian", ISARV_P, 1850, 1895, 0.7, 70, (48.1320, 11.5700)),
 D("Au grows (≈)", "industrial", AU_P, 1854, 1890, 0.7, 70, (48.1280, 11.5850)),
 D("Haidhausen grows (≈)", "victorian", HAID_P, 1854, 1900, 0.7, 70, (48.1320, 11.5920)),
 D("Giesing grows (≈)", "industrial", GIES_P, 1854, 1905, 0.6, 75, (48.1170, 11.5820)),
 D("Sendling (≈)", "industrial", SENDL_P, 1877, 1910, 0.6, 80, SENDL),
 D("Schwabing (≈)", "victorian", SCHWAB_P, 1890, 1915, 0.75, 70, (48.1540, 11.5780), grid_deg=0),
 D("Neuhausen (≈)", "victorian", NEUH_P, 1890, 1915, 0.7, 75, (48.1440, 11.5550)),
 D("Bogenhausen (≈)", "suburb", BOGEN_P, 1892, 1930, 0.55, 90, (48.1400, 11.6020)),
 D("Nymphenburg and Gern (≈)", "suburb", NYMPHV_P, 1899, 1930, 0.5, 95, (48.1580, 11.5250)),
 D("Laim (≈)", "suburb", LAIM_P, 1900, 1935, 0.5, 100, (48.1400, 11.5240)),
 D("Pasing (≈)", "suburb", PASING_P, 1890, 1950, 0.45, 110, PASING),
 D("Moosach (≈)", "suburb", MOOS_P, 1913, 1955, 0.45, 110, MOOS),
 D("Milbertshofen (≈)", "suburb", MILB_P, 1913, 1955, 0.45, 110, MILB, holes=[L(OLY_PARK)]),
 D("Berg am Laim and Ramersdorf (≈)", "suburb", BERG_P, 1913, 1955, 0.45, 110, (48.1250, 11.6090)),
 D("Old town rebuilt (≈)", "stone", RING2, 1946, 1962, 0.8, 52, MARIEN, holes=SQ + [L(VIKT_SQ)]),
 D("Post-war city (≈)", "suburb", GREATER, 1948, 1975, 0.5, 130, (48.1400, 11.5700),
   holes=INNER + GREEN + [L(NEUP_P), L(OLYV_P)]),
 D("Olympic Village (≈)", "modern", OLYV_P, 1969, 1972, 0.6, 90, (48.1800, 11.5470)),
 D("Neuperlach (≈)", "modern", NEUP_P, 1967, 1990, 0.5, 130, NEUP),
 D("Outer suburbs (≈)", "suburb", OUTER, 1960, 2024, 0.55, 160, (48.1400, 11.5700),
   holes=[L(GREATER), L(NEUP_P)]),
]

landmarks = [
 {"type": "church", "name": T("St Peter's (first church)", "Aziz Petrus (ilk kilise)"), "at": list(PETER), "built": 1100,
  "removed": 1327.12, "rise_s": 3, "size_m": [30, 14, 12], "scale": 1.5, "colors": {"wall": "#e9e1d2", "roof": "#6b5a4a"}},
 {"type": "church", "name": T("St Peter's Church", "Aziz Petrus Kilisesi"), "at": list(PETER), "built": 1368, "rise_s": 5,
  "size_m": [60, 26, 42], "scale": 1.2, "colors": {"wall": "#ece4d4", "roof": "#7a4a3a"}},
 {"type": "castle", "name": T("Alter Hof", "Alter Hof"), "at": list(ALTERHOF), "built": 1255, "rise_s": 4,
  "size_m": [70, 50, 16], "colors": {"wall": "#ddd3c0", "roof": "#8a4b37"}},
 {"type": "tower", "name": T("Neuhauser Tor", "Neuhauser Kapısı"), "at": list(KARLSTOR), "built": 1302, "rise_s": 4,
  "size_m": [16, 16, 32], "scale": 1.4, "colors": {"wall": "#d9cdb3", "roof": "#7a4a3a"}},
 {"type": "tower", "name": T("Sendlinger Tor", "Sendlinger Kapısı"), "at": list(SENDTOR), "built": 1318, "rise_s": 4,
  "size_m": [16, 16, 30], "scale": 1.4, "colors": {"wall": "#d9cdb3", "roof": "#7a4a3a"}},
 {"type": "tower", "name": T("Isartor", "Isartor"), "at": list(ISARTOR), "built": 1337, "rise_s": 4,
  "size_m": [18, 18, 40], "scale": 1.4, "colors": {"wall": "#d9cdb3", "roof": "#7a4a3a"}},
 {"type": "castle", "name": T("Neuveste", "Neuveste"), "at": list(NEUVESTE), "built": 1385, "removed": 1550, "rise_s": 5,
  "size_m": [90, 70, 16], "colors": {"wall": "#d6cdb9", "roof": "#7c4a36"}},
 {"type": "palace", "name": T("Residenz", "Residenz"), "at": list(RESIDENZ), "built": 1550, "rise_s": 8,
  "size_m": [220, 160, 24], "colors": {"wall": "#e8dfc9", "roof": "#5f6b66"}},
 {"type": "cathedral", "name": T("Frauenkirche", "Frauenkirche"), "at": list(FRAUEN), "built": 1468, "rise_s": 12,
  "size_m": [109, 40, 40], "scale": 1.25, "colors": {"wall": "#b8664a", "roof": "#6a4b3e"}},
 {"type": "column", "name": T("Mariensäule", "Meryem Sütunu"), "at": list(MARIEN), "built": 1638, "rise_s": 3,
  "size_m": [3, 3, 11], "scale": 1.6, "colors": {"wall": "#d6b45a"}},
 {"type": "palace", "name": T("Nymphenburg Palace", "Nymphenburg Sarayı"), "at": list(NYMPH), "built": 1664, "rise_s": 6,
  "size_m": [110, 60, 24], "rot_deg": 90, "colors": {"wall": "#efe7d6", "roof": "#7d5a44"}},
 {"type": "box", "name": T("Nymphenburg wings", "Nymphenburg kanatları"), "at": list(NYMPH), "built": 1701, "rise_s": 8,
  "size_m": [560, 36, 14], "rot_deg": 90, "colors": {"wall": "#efe7d6", "roof": "#7d5a44"}},
 {"type": "station", "name": T("First station (Marsfeld)", "İlk istasyon (Marsfeld)"), "at": list(HACKER), "built": 1839.67,
  "removed": 1848.5, "rise_s": 3, "size_m": [90, 22, 8], "rot_deg": 0, "colors": {"wall": "#b48a62", "roof": "#6d4c38"}},
 {"type": "station", "name": T("Central Station", "Merkez İstasyonu"), "at": list(HBF), "built": 1848.5, "rise_s": 5,
  "size_m": [200, 90, 20], "rot_deg": 0, "colors": {"wall": "#e2d6be", "roof": "#7d5a44"}},
 {"type": "box", "name": T("Feldherrnhalle", "Feldherrnhalle"), "at": list(FELD), "built": 1844, "rise_s": 4,
  "size_m": [36, 20, 20], "scale": 1.3, "colors": {"wall": "#e3d8c0", "roof": "#8a8f92"}},
 {"type": "box", "name": T("Siegestor", "Zafer Takı"), "at": list(SIEG), "built": 1850, "rise_s": 4,
  "size_m": [24, 12, 21], "scale": 1.4, "rot_deg": 0, "colors": {"wall": "#e3d8c0", "roof": "#8a8f92"}},
 {"type": "palace", "name": T("Maximilianeum", "Maximilianeum"), "at": list(MAXEUM), "built": 1857, "rise_s": 14,
  "size_m": [170, 50, 28], "rot_deg": 90, "colors": {"wall": "#d8b98f", "roof": "#5f6b66"}},
 {"type": "tower", "name": T("Olympic Tower", "Olimpiyat Kulesi"), "at": list(OTOWER), "built": 1965, "rise_s": 10,
  "size_m": [24, 24, 291], "colors": {"wall": "#d4d6d8", "roof": "#9aa1a8"}},
 {"type": "stadium", "name": T("Olympic Stadium", "Olimpiyat Stadı"), "at": list(OSTAD), "built": 1969, "rise_s": 8,
  "size_m": [300, 240, 35], "colors": {"wall": "#dfe6ea"}},
 {"type": "dome_arena", "name": T("Allianz Arena", "Allianz Arena"), "at": list(ARENA), "built": 2002.8, "rise_s": 8,
  "size_m": [130], "colors": {"wall": "#e9edf0"}},
]


def wall(name, path, built, removed, height="mid", towers=80, **kw):
    d = {"name": name, "path": L(path), "built": built, "height": height, "towers_m": towers}
    if removed is not None: d["removed"] = removed
    d.update(kw); return d


walls = [
 wall("First town wall (≈)", RING1 + [RING1[0]], 1175, 1560, height="mid", towers=70, moat=True),
 wall("Second ring (≈)", RING2 + [RING2[0]], 1285, 1791, height="mid", towers=80, moat=True, double_side=1),
 wall("Baroque bastions (≈)", BASTION + [BASTION[0]], 1619, 1791, height="low", towers=0, moat=True),
]

BR = [(48.13225, 11.58250), (48.13055, 11.58930)]   # ≈ Ludwigsbrücke line over Museum Island (map pin 48.1314, 11.5858)
bridges = [
 {"name": "Isar bridge (wood)", "path": L(BR), "built": 1158, "removed": 1772, "style": "wood", "width_m": 8},
 {"name": "Isar bridge (stone)", "path": L(BR), "built": 1772, "removed": 1934.5, "style": "stone", "width_m": 14},
 {"name": "Ludwigsbrücke", "path": L(BR), "built": 1935, "style": "modern", "width_m": 26},
]

roads = [
 {"name": "Railway to Augsburg (≈)", "path": L([HACKER, (48.1435, 11.5300), (48.1450, 11.5050), (48.1497, 11.4615),
  (48.1570, 11.4250), (48.1700, 11.3950)]), "from": 1839.67, "kind": "rail", "width_m": 14},
 {"name": "Ludwigstraße", "path": L([ODEON, (48.1470, 11.5798), SIEG]), "from": 1817, "kind": "avenue", "width_m": 34},
 {"name": "Maximilianstraße (≈)", "path": L([(48.1395, 11.5800), (48.1384, 11.5850), (48.1372, 11.5900)]), "from": 1850.3,
  "kind": "avenue", "width_m": 30},
]

fires = [
 {"year": 1327.12, "poly": L(oval((48.1366, 11.5755), 200, 130, n=12)), "duration_s": 6, "plumes": 6},
 {"year": 1944.54, "poly": L(RING2), "duration_s": 6, "plumes": 9},
]
smoke = [
 {"at": list(FRAUEN), "from": 1944.5, "to": 1945.2, "scale": 0.35},
 {"at": list(HBF), "from": 1944.3, "to": 1945.2, "scale": 0.35},
 {"at": list(RESIDENZ), "from": 1944.5, "to": 1945.2, "scale": 0.3},
]


def lab(en, tr, at, frm=None, to=None, kind="place", now=None, lift=None):
    d = {"text": T(en, tr), "at": list(at), "kind": kind}
    if frm is not None: d["from"] = frm
    if to is not None: d["to"] = to
    if now: d["now"] = T(*now)
    if lift: d["lift_m"] = lift
    return d


labels = [
 lab("ISAR", "ISAR", (48.1250, 11.5800), kind="water", to=1388),
 lab("ISAR", "ISAR", (48.1480, 11.6000), kind="water", frm=1806, to=1853),
 lab("Petersbergl", "Petersbergl", PETER, 1100, 1157, now=("St Peter's Church", "Aziz Petrus Kilisesi")),
 lab("Haidhusir", "Haidhusir", HAID, 1100, 1157, now=("Haidhausen", "Haidhausen")),
 lab("Kyesinga", "Kyesinga", GIES, 1100, 1157, now=("Giesing", "Giesing")),
 lab("Föhring", "Föhring", FOEHR, 1158, 1174),
 lab("Isar bridge", "Isar köprüsü", LUDBR, 1158, 1174, now=("Ludwigsbrücke, by the Deutsches Museum", "Ludwigsbrücke, Deutsches Museum yanı")),
 lab("Market", "Pazar", MARIEN, 1175, 1179, now=("Marienplatz", "Marienplatz")),
 lab("Town moat", "Kasaba hendeği", (48.1393, 11.5765), 1180, 1254, now=("Hofgraben, Färbergraben", "Hofgraben, Färbergraben")),
 lab("Alter Hof", "Alter Hof", ALTERHOF, 1255, 1284, lift=30),
 lab("Neuhauser Tor", "Neuhauser Kapısı", KARLSTOR, 1302, 1326, now=("Karlstor", "Karlstor"), lift=40),
 lab("St Peter's", "Aziz Petrus", PETER, 1327, 1327.9, lift=20),
 lab("Alter Hof", "Alter Hof", ALTERHOF, 1328, 1348, lift=30),
 lab("Neuveste", "Neuveste", NEUVESTE, 1385, 1467, now=("Residenz", "Residenz"), lift=30),
 lab("Frauenkirche", "Frauenkirche", FRAUEN, 1468, 1504, lift=110),
 lab("Residenz", "Residenz", RESIDENZ, 1597, 1631, lift=30),
 lab("Schranne", "Schranne", MARIEN, 1638, 1663, now=("Marienplatz", "Marienplatz")),
 lab("Nymphenburg", "Nymphenburg", NYMPH, 1664, 1703, lift=40),
 lab("Royal hunting grounds", "Kraliyet av alanı", ENGL, 1789, 1790, now=("English Garden", "İngiliz Bahçesi")),
 lab("Schwabinger Tor", "Schwabing Kapısı", ODEON, 1791, 1805, now=("Odeonsplatz", "Odeonsplatz"), lift=20),
 lab("Isartor", "Isartor", ISARTOR, 1791, 1805, lift=50),
 lab("Theresiens Wiese", "Theresiens Wiese", THERESE, 1810, 1815, now=("Theresienwiese, the 'Wiesn'", "Theresienwiese, 'Wiesn'")),
 lab("Ludwigstraße", "Ludwigstraße", (48.1470, 11.5798), 1816, 1838),
 lab("Maxvorstadt", "Maxvorstadt", MAXV, 1839),
 lab("Marsfeld station", "Marsfeld istasyonu", HACKER, 1839.6, 1843, now=("Hackerbrücke", "Hackerbrücke"), lift=20),
 lab("Feldherrnhalle", "Feldherrnhalle", FELD, 1844, 1847, lift=30),
 lab("Central Station", "Merkez İstasyonu", HBF, 1848, 1849, lift=25),
 lab("Viktualienmarkt", "Viktualienmarkt", VIKTUALIEN, 1807, 1809),
 lab("Isartor", "Isartor", ISARTOR, 1337, 1348, lift=50),
 lab("Maximilianstraße", "Maximilianstraße", (48.1384, 11.5850), 1850, 1853),
 lab("Ludwigsvorstadt", "Ludwigsvorstadt", LUDV, 1854),
 lab("Au", "Au", AU, 1854),
 lab("Haidhausen", "Haidhausen", HAID, 1854),
 lab("Giesing", "Giesing", GIES, 1854),
 lab("Sendling", "Sendling", SENDL, 1877),
 lab("Schwabing", "Schwabing", SCHWAB, 1890.9),
 lab("Neuhausen", "Neuhausen", NEUH, 1890),
 lab("Bogenhausen", "Bogenhausen", BOGEN, 1892),
 lab("Nymphenburg", "Nymphenburg", (48.1600, 11.5150), 1899),
 lab("Laim", "Laim", LAIM, 1900),
 lab("Thalkirchen", "Thalkirchen", THALK, 1900),
 lab("Moosach", "Moosach", MOOS, 1913),
 lab("Milbertshofen", "Milbertshofen", MILB, 1913, 1966),
 lab("Berg am Laim", "Berg am Laim", BERG, 1913),
 lab("Feldherrnhalle", "Feldherrnhalle", FELD, 1923, 1937, lift=30),
 lab("Perlach", "Perlach", PERLACH, 1930, 1966),
 lab("Trudering", "Trudering", TRUD, 1932),
 lab("Pasing", "Pasing", PASING, 1938),
 lab("Solln", "Solln", SOLLN, 1938.9),
 lab("Allach", "Allach", ALLACH, 1938.9),
 lab("Aubing", "Aubing", AUBING, 1942.25),
 lab("Frauenkirche", "Frauenkirche", FRAUEN, 1944, 1945.3, lift=110),
 lab("Neuperlach", "Neuperlach", NEUP, 1967),
 lab("Oberwiesenfeld airfield", "Oberwiesenfeld havaalanı", OLYP, 1957, 1971, now=("Olympiapark", "Olympiapark")),
 lab("Olympic Tower", "Olimpiyat Kulesi", OTOWER, 1972, 1991, lift=320),
 lab("Fröttmaning heath", "Fröttmaning fundalığı", ARENA, 1992, 2004, now=("Allianz Arena", "Allianz Arena")),
 lab("Allianz Arena", "Allianz Arena", ARENA, 2005, 2014, lift=60),
]

city = {
 "slug": "munich", "seed": 1158, "long_ok": True,
 "name": T("Munich", "Münih"),
 "intro": T("870 Years in 9 Minutes", "9 Dakikada 870 Yıl"), "intro_seconds": 3,
 "cold_open": {"seconds": 7, "hold": 4.5, "kicker": T("870 years · from a salt bridge to a world city", "870 yıl · bir tuz köprüsünden dünya şehrine"),
               "camera": {"center": [48.1390, 11.5760], "dist_km": 6.0}},
 "people_notes": True,
 "closing_question": T("When did your family's story in Munich begin?", "Ailenizin Münih hikâyesi hangi yıl başladı?"),
 "music": {"style": "eras"},
 "geo": {"bbox": [47.98, 11.22, 48.32, 11.88], "cell_m": 100, "core_bbox": [48.110, 11.535, 48.170, 11.615], "core_cell_m": 30,
         "lakes_from": 1900},   # rivers_keep ["Isar"] gave no water (OSM river areas unnamed) → all area rivers
 "view": {"azimuth_deg": 90, "pitch_deg": 46, "fov": 34},
 "render": {"vertical_exaggeration": 0.15},   # Munich lies ~520 m up and is flat: low exaggeration keeps the camera above the ground
 "segments": S,
 "districts": districts,
 "walls": walls, "bridges": bridges, "roads": roads, "landmarks": landmarks,
 "fires": fires, "smoke": smoke,
 "open_spaces": [
  {"name": "English Garden (≈)", "poly": L(ENGL_P)},
  {"name": "Hofgarten (≈)", "poly": L(HOFGARTEN_P)},
  {"name": "Theresienwiese (≈)", "poly": L(THERESE_P)},
  {"name": "Olympiapark (≈)", "poly": L(OLY_PARK)},
  {"name": "Nymphenburg park (≈)", "poly": L(NYMPH_PARK)},
  {"name": "Marienplatz (≈)", "poly": L(MARKET_SQ)},
 ],
 "labels": labels,
 "youtube": {
  "title": T("Munich: 870 Years in 9 Minutes (3D Timelapse, No AI)", "Münih: 9 Dakikada 870 Yıl (3D Timelapse, Yapay Zekâ Yok)"),
  "description": T(
   "In 1158 Duke Henry the Lion burned the bridge at Föhring and built his own across the Isar, next to a hill where monks "
   "lived. Watch Munich grow from that bridge and market into a walled town, the seat of the Wittelsbach dukes and of an "
   "emperor, then the capital of Bavaria with the Frauenkirche, the Residenz and Nymphenburg. See the fire of 1327, the Swedes "
   "of 1632, the walls coming down from 1791, the first Oktoberfest in 1810, Ludwigstraße, the railway, the suburbs joining "
   "the city, revolution, the Beer Hall Putsch, the bombing of 1944, the rebuilding, the 1972 Olympics and the Allianz Arena "
   "— up to about 1.61 million people today, with the year and the population on screen.",
   "1158'de Dük Aslan Henry, Föhring'deki köprüyü yaktı ve keşişlerin yaşadığı bir tepenin yanında Isar üzerine kendi "
   "köprüsünü kurdu. Münih'in bu köprü ve pazardan surlu bir kasabaya, Wittelsbach düklerinin ve bir imparatorun merkezine, "
   "sonra Frauenkirche, Residenz ve Nymphenburg ile Bavyera'nın başkentine dönüşmesini izleyin. 1327 yangınını, 1632 "
   "İsveçlilerini, 1791'den itibaren yıkılan surları, 1810'daki ilk Oktoberfest'i, Ludwigstraße'yi, demiryolunu, şehre katılan "
   "banliyöleri, devrimi, Birahane Darbesi'ni, 1944 bombardımanını, yeniden inşayı, 1972 Olimpiyatları'nı ve Allianz Arena'yı "
   "görün — bugünkü yaklaşık 1,61 milyon kişiye kadar; yıl ve nüfus ekranda."),
  "tags": ["munich history", "history of munich", "münchen", "3d timelapse", "city evolution", "how munich grew",
           "munich timelapse", "bavaria history", "frauenkirche", "oktoberfest history", "henry the lion",
           "urban history", "no ai"],
  "hashtags": ["#Munich", "#History", "#Timelapse"],
  "playlist": T("Cities of Europe", "Avrupa Şehirleri"),
  "thumb": {"line1": T("Munich", "Münih"), "line2": T("1158 → TODAY", "1158 → BUGÜN"),
            "line3": T("From a salt bridge to a world city", "Tuz köprüsünden dünya şehrine"),
            "extra": "&pitch=30&az=90&cam=48.1375,11.5765,3.0", "style": "v2"},
 },
 "sources": [],
}
total = sum(s_["seconds"] for s_ in S) + city["cold_open"]["seconds"]
mins = round(total / 60)
city["intro"] = T(f"870 Years in {mins} Minutes", f"{mins} Dakikada 870 Yıl")
city["youtube"]["title"] = T(f"Munich: 870 Years in {mins} Minutes (3D Timelapse, No AI)",
                             f"Münih: {mins} Dakikada 870 Yıl (3D Timelapse, Yapay Zekâ Yok)")
city["sources"] = json.load(open(os.path.join(HERE, "_sources.json")))
json.dump(city, open(os.path.join(HERE, "city.json"), "w"), ensure_ascii=False, indent=1)
print("segments", len(S), "duration", total, "s =", f"{int(total) // 60}:{int(total) % 60:02d}")
