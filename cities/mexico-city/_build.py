"""Builds cities/mexico-city/city.json. Every date/figure is from research.md (sources listed there).
Run: python3 cities/mexico-city/_build.py   (needs shapely)
The lake shore of 1519, the island of Tenochtitlan and the stages in which the lake dried are simplified
reconstructions (marked ≈ in research.md). The lake is drawn as timed_water "fill" sheets (water from the start,
buildable land after "to"), because the modern map has no lake left."""
import json, math, os
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union

T = lambda en, tr: {"en": en, "tr": tr}
HERE = os.path.dirname(os.path.abspath(__file__))
LAT0 = 19.43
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
CATHEDRAL = (19.4344, -99.1331)      # MC
ZOCALO = (19.43278, -99.13306)       # ZO
TLATELOLCO = (19.45111, -99.13722)   # TC (Plaza de las Tres Culturas)
BELLAS = (19.4353, -99.1414)         # BA
ALAMEDA = (19.43556, -99.14389)      # AC
TORRELAT = (19.43389, -99.14056)     # TL
ANGEL = (19.42700, -99.16771)        # AI
TREFORMA = (19.424639, -99.174333)   # TR
BASILICA = (19.4840, -99.1170)       # BG
AZTECA = (19.30306, -99.15056)       # EA
COYOACAN = (19.3500, -99.16222)      # CY (borough infobox point)
NEZA = (19.40806, -99.01861)         # NZ
SANTAFE = (19.367596, -99.259275)    # SF
AIRPORT = (19.43611, -99.07194)      # AICM
# ≈ placements (research.md)
TEMPLO = (19.4351, -99.1315)         # ≈ NE of the cathedral (TM infobox point falls on the Zócalo; see research.md)
PALACE = (19.4326, -99.1314)         # ≈ east side of the Zócalo (ZO: Moctezuma's palace → National Palace)
CHURCH1 = (19.4336, -99.1338)        # ≈ SW of the temple, in front of today's cathedral (MC)
CASTLE = (19.4205, -99.1815)         # ≈ top of Chapultepec hill
CHAP_SPRING = (19.4215, -99.1770)    # ≈ east foot of Chapultepec hill (aqueduct start)
SALTO = (19.4268, -99.1425)          # ≈ Salto del Agua (aqueduct end)
REVOLUCION = (19.4361, -99.1546)     # ≈ Plaza de la República
CABALLITO = (19.4367, -99.1475)      # ≈ Bucareli / Juárez, start of Reforma (PR)
CU = (19.3334, -99.1871)             # ≈ Ciudad Universitaria central campus
ROMA = (19.4170, -99.1600)           # ≈ centre of Colonia Roma
CONDESA = (19.4120, -99.1730)        # ≈
JUAREZ = (19.4285, -99.1570)         # ≈
IZTAPALAPA = (19.3570, -99.0930)     # ≈ old town of Iztapalapa at the causeway's end
TLACOPAN = (19.4590, -99.1870)       # ≈ Tacuba
GAM = (19.4900, -99.1100)            # ≈ Gustavo A. Madero, around the Basilica
XOCHIMILCO = (19.2600, -99.1050)     # ≈
TEPEYAC = (19.4870, -99.1180)        # ≈ foot of Tepeyac hill (Basilica BG)
CENTRO = (19.4330, -99.1360)

# ------------------------------------------------------------------ the lake (≈ reconstruction, research.md "Lake")
LAKE1519 = [(19.495, -99.125), (19.500, -99.090), (19.530, -99.062), (19.580, -99.042), (19.615, -99.010),
            (19.600, -98.960), (19.560, -98.925), (19.510, -98.905), (19.460, -98.925), (19.430, -98.960),
            (19.400, -98.972), (19.370, -98.990), (19.355, -99.025), (19.362, -99.075), (19.356, -99.100),
            (19.350, -99.130), (19.345, -99.155), (19.370, -99.166), (19.395, -99.172), (19.420, -99.173),
            (19.440, -99.172), (19.458, -99.178), (19.478, -99.168), (19.494, -99.148)]
ISL1325 = oval(TEMPLO, 520, 430, n=14)
ISLTLAT = oval(TLATELOLCO, 320, 270, n=12)
ISL1400 = [(19.4440, -99.1450), (19.4450, -99.1270), (19.4380, -99.1220), (19.4270, -99.1240), (19.4240, -99.1360),
           (19.4290, -99.1470)]
TLAT1400 = [(19.4580, -99.1450), (19.4585, -99.1310), (19.4470, -99.1300), (19.4460, -99.1440)]
ISL1470 = [(19.4620, -99.1420), (19.4600, -99.1220), (19.4500, -99.1170), (19.4350, -99.1150), (19.4190, -99.1200),
           (19.4120, -99.1350), (19.4150, -99.1500), (19.4300, -99.1555), (19.4460, -99.1545), (19.4560, -99.1510)]
# causeways (CH, TN): north to Tepeyac, west to Tlacopan, south to Iztapalapa (≈ traced on the streets that follow them)
CW_TEPEYAC = [(19.4560, -99.1350), (19.4700, -99.1270), (19.4860, -99.1185)]
CW_TLACOPAN = [(19.4380, -99.1530), (19.4395, -99.1600), (19.4410, -99.1660), (19.4500, -99.1770), TLACOPAN]
CW_IZTA = [(19.4140, -99.1340), (19.3980, -99.1370), (19.3720, -99.1410), (19.3620, -99.1180), IZTAPALAPA]
CW_COYO = [(19.3720, -99.1410), (19.3560, -99.1560)]
DIKE = [(19.4880, -99.1040), (19.4600, -99.1000), (19.4300, -99.0975), (19.3950, -99.0950), (19.3620, -99.0935)]


def SP(pts):
    return Polygon([(b, a) for a, b in pts]).buffer(0)


def SL(pts):
    return LineString([(b, a) for a, b in pts])


def no_holes(geom):
    """Split polygons with holes (a ring round an island) by a north–south line through the hole, until none is left."""
    parts = [geom] if geom.geom_type == 'Polygon' else list(getattr(geom, 'geoms', []))
    out = []
    for p in parts:
        if p.geom_type != 'Polygon': continue
        if not p.interiors:
            out.append(p); continue
        cx = Polygon(p.interiors[0]).centroid.x
        mnx, mny, mxx, mxy = p.bounds
        for half in (box(mnx - 1, mny - 1, cx, mxy + 1), box(cx, mny - 1, mxx + 1, mxy + 1)):
            out += no_holes(p.intersection(half))
    return out


def rings_of(geom):
    out = []
    for p in no_holes(geom):
        if p.area < 3e-7: continue
        p = p.simplify(0.00004)
        out.append([(round(y, 5), round(x, 5)) for x, y in p.exterior.coords][:-1])
    return out


def build_lake():
    lake = SP(LAKE1519)
    cuts = unary_union([SL(c).buffer(0.00028) for c in (CW_TEPEYAC, CW_TLACOPAN, CW_IZTA, CW_COYO, DIKE)])
    i25 = unary_union([SP(ISL1325), SP(ISLTLAT)]); i14 = unary_union([SP(ISL1400), SP(TLAT1400)]); i70 = SP(ISL1470)
    zones = [  # (name, to, geometry) — lon/lat bands, west→east (≈ stages, research.md)
     ("Island grows (chinampas)", 1395, i14.difference(i25)),
     ("Island grows (chinampas)", 1468, i70.difference(i14)),
     ("West lake", 1700, box(-99.20, 19.39, -99.140, 19.475)),
     ("North lake", 1790, box(-99.20, 19.475, -99.100, 19.70)),
     ("East lake by the city", 1800, box(-99.140, 19.39, -99.100, 19.475)),
     ("South lake", 1850, box(-99.20, 19.30, -99.095, 19.39)),
     ("Lake Texcoco, west", 1900, box(-99.100, 19.30, -99.045, 19.50)),
     ("Lake Texcoco, middle", 1950, box(-99.045, 19.30, -98.985, 19.50)),
     ("Lake Texcoco, north", 1962, box(-99.100, 19.50, -98.80, 19.70)),
     ("Lake Texcoco, east", 1975, box(-98.985, 19.30, -98.80, 19.50)),
    ]
    out = []
    for name, to, z in zones:
        g = z if name.startswith("Island") else lake.intersection(z).difference(i70)
        g = g.difference(cuts)
        for i, r in enumerate(rings_of(g)):
            out.append({"name": f"{name} (≈ dry by {to}) #{i + 1}", "fill": True, "from": 1300, "to": to, "poly": L(r)})
    return out


FILL = build_lake()


# ------------------------------------------------------------------ timeline
def seg(frm, to, sec, era, city, title=None, sub=None, pop=None, cam=None, chapter=None):
    d = {"from": frm, "to": to, "seconds": sec, "era": era, "city_name": city}
    if title: d["title"] = title; d["sub"] = sub
    if pop is not None: d["population"] = pop
    if cam: d["camera"] = {"center": [cam[0], cam[1]], "dist_km": cam[2]}
    if chapter: d["chapter"] = chapter
    return d


AZT = T("Mexica Tenochtitlan", "Mexica Tenochtitlan"); CONQ = T("Spanish Conquest", "İspanyol Fethi")
NSP = T("New Spain", "Yeni İspanya"); REP = T("Independent Mexico", "Bağımsız Meksika")
POR = T("Porfiriato", "Porfirio Díaz Dönemi"); MOD = T("20th Century", "20. Yüzyıl"); TODAY = T("Today", "Bugün")
LAKE = T("The Lake", "Göl"); TEN = T("Tenochtitlan", "Tenochtitlan"); MX = T("Mexico City", "Meksiko")

# sourced anchors (year, people) — research.md "Population"; log-interpolated between them.
# 1519 Tenochtitlan (common estimate); 1525 Indigenous residents only (an undercount); city counts to 1950;
# from 1950 the metropolitan area (UN estimates); 2026 holds the 2024 estimate.
ANCH = [(1519, 200000), (1521.7, 200000), (1521.75, 22000), (1525, 22000), (1689, 57000), (1753, 70000), (1790, 112926), (1811, 168811),
        (1813, 123907), (1900, 344721), (1910, 471066), (1921, 615367), (1930, 1029068), (1940, 1448422),
        (1950, 2234795), (1950.01, 3365000), (1960, 5479000), (1970, 8831000), (1980, 13028000), (1985, 14278000),
        (1990, 15642000), (2000, 18457000), (2010, 20137000), (2020, 21782000), (2024, 22505000), (2026, 22505000)]


def P(y):
    for (y0, p0), (y1, p1) in zip(ANCH, ANCH[1:]):
        if y0 <= y <= y1:
            u = (y - y0) / (y1 - y0) if y1 > y0 else 0
            v = math.exp(math.log(p0) + (math.log(p1) - math.log(p0)) * u)
            return int(round(v, -2 if v < 100000 else -3))
    raise ValueError(y)


PI = lambda a, b: [P(a), P(b)]
S = [
 seg(1300, 1324.9, 10, LAKE, TEN, T("A Lake in the Valley", "Vadideki Göl"),
     T("Before 1325: a shallow lake fills the floor of the Valley of Mexico",
       "1325'ten önce: Meksika Vadisi'nin tabanını sığ bir göl kaplar"),
     cam=(19.4300, -99.1000, 18.0)),
 seg(1325, 1336.9, 13, AZT, TEN, T("Tenochtitlan Is Founded", "Tenochtitlan Kuruluyor"),
     T("c. 1325: the Mexica found Tenochtitlan on a small island in Lake Texcoco",
       "y. 1325: Mexicalar Texcoco Gölü'ndeki küçük bir adada Tenochtitlan'ı kurar"),
     cam=(19.4370, -99.1330, 3.8), chapter=T("Tenochtitlan", "Tenochtitlan")),
 seg(1337, 1374.9, 12, AZT, TEN, T("Tlatelolco", "Tlatelolco"),
     T("1337: a breakaway group of Mexica founds Tlatelolco on the island to the north",
       "1337: Mexicalardan ayrılan bir grup kuzeydeki adada Tlatelolco'yu kurar"),
     cam=(19.4430, -99.1350, 4.2)),
 seg(1375, 1417.9, 12, AZT, TEN, T("The Island Grows", "Ada Büyüyor"),
     T("1375–1427: a second, larger Templo Mayor is built over the first",
       "1375–1427: ilkinin üzerine ikinci, daha büyük Templo Mayor inşa edilir"),
     cam=(19.4380, -99.1360, 4.8)),
 seg(1418, 1452.9, 13, AZT, TEN, T("Water from Chapultepec", "Chapultepec'ten Su"),
     T("1418: work begins on an aqueduct bringing spring water from Chapultepec",
       "1418: Chapultepec'teki kaynaklardan su getiren bir su kemerinin yapımı başlar"),
     cam=(19.4320, -99.1550, 6.5)),
 seg(1453, 1472.9, 13, AZT, TEN, T("The Great Dike", "Büyük Set"),
     T("c. 1453: the Dike of Nezahualcoyotl, 12 to 16 km long, is finished across the lake",
       "y. 1453: 12–16 km uzunluğundaki Nezahualcoyotl Seti gölün ortasında tamamlanır"),
     cam=(19.4250, -99.1150, 12.0)),
 seg(1473, 1486.9, 13, AZT, TEN, T("Twin Cities", "İkiz Şehirler"),
     T("1473: Tenochtitlan defeats Tlatelolco, whose market draws 60,000 people a day",
       "1473: Tenochtitlan, pazarına günde 60.000 kişi gelen Tlatelolco'yu yener"),
     cam=(19.4450, -99.1350, 4.5)),
 seg(1487, 1518.9, 13, AZT, TEN, T("The Great Temple", "Büyük Tapınak"),
     T("19 December 1487: the sixth Templo Mayor is dedicated; its shrines stand about 60 m high",
       "19 Aralık 1487: altıncı Templo Mayor açılır; tapınakları yaklaşık 60 m yükseklikte"),
     cam=(19.4350, -99.1320, 2.8)),
 seg(1519, 1519.95, 13, CONQ, TEN, T("The Spaniards Arrive", "İspanyollar Geliyor"),
     T("8 November 1519: Cortés first sees a city of 200,000 people or more",
       "8 Kasım 1519: Cortés 200.000 ya da daha fazla kişinin yaşadığı şehri ilk kez görür"),
     pop=200000, cam=(19.4250, -99.1400, 9.0), chapter=T("The Conquest", "Fetih")),
 seg(1520, 1521.7, 14, CONQ, TEN, T("The Siege of 1521", "1521 Kuşatması"),
     T("22 May – 13 August 1521: after a siege of over 90 days, the city falls and is destroyed",
       "22 Mayıs – 13 Ağustos 1521: 90 günü aşan kuşatmanın ardından şehir düşer ve yıkılır"),
     pop=PI(1520, 1521.7), cam=(19.4370, -99.1350, 6.5)),
 seg(1521.75, 1523.9, 13, NSP, MX, T("A Spanish City", "Bir İspanyol Şehri"),
     T("1521–1523: a grid of 100 blocks and a main square are laid out over the ruins",
       "1521–1523: yıkıntıların üzerine 100 bloklu bir ızgara ve bir ana meydan çizilir"),
     pop=PI(1521.75, 1523.9), cam=(19.4335, -99.1340, 3.6), chapter=T("New Spain", "Yeni İspanya")),
 seg(1524, 1550.9, 12, NSP, MX, T("Palace and Church", "Saray ve Kilise"),
     T("1522: work starts on today's National Palace; the first church follows in 1524–1532",
       "1522: bugünkü Ulusal Saray'ın yapımı başlar; ilk kilise 1524–1532'de yapılır"),
     pop=PI(1524, 1550.9), cam=(19.4335, -99.1330, 2.8)),
 seg(1551, 1572.9, 8, NSP, MX, pop=PI(1551, 1572.9), cam=(19.4340, -99.1360, 4.5)),
 seg(1573, 1591.9, 13, NSP, MX, T("The Cathedral Begins", "Katedral Başlıyor"),
     T("1573: work begins on the Metropolitan Cathedral; it will take 240 years to finish",
       "1573: Metropolitan Katedrali'nin yapımı başlar; bitmesi 240 yıl sürecek"),
     pop=PI(1573, 1591.9), cam=(19.4340, -99.1330, 2.6)),
 seg(1592, 1606.9, 12, NSP, MX, T("The Alameda", "Alameda"),
     T("11 January 1592: the viceroy orders a public park on the site of an Aztec market",
       "11 Ocak 1592: genel vali eski bir Aztek pazarının yerinde halk parkı yapılmasını emreder"),
     pop=PI(1592, 1606.9), cam=(19.4350, -99.1410, 3.2)),
 seg(1607, 1628.9, 13, NSP, MX, T("Draining the Lakes", "Göller Kurutuluyor"),
     T("28 November 1607: work starts on a tunnel to carry the lakes' floodwater out of the valley",
       "28 Kasım 1607: göllerin taşkın suyunu vadi dışına taşıyacak tünelin yapımı başlar"),
     pop=PI(1607, 1628.9), cam=(19.4300, -99.1150, 14.0)),
 seg(1629, 1634.9, 13, NSP, MX, T("The Great Flood", "Büyük Sel"),
     T("1629: rains flood the capital; scholars estimate more than 30,000 people died",
       "1629: yağmurlar başkenti su altında bırakır; 30.000'den fazla kişinin öldüğü tahmin edilir"),
     pop=PI(1629, 1634.9), cam=(19.4340, -99.1340, 6.5)),
 seg(1635, 1694.9, 8, NSP, MX, pop=PI(1635, 1694.9), cam=(19.4350, -99.1350, 7.5)),
 seg(1695, 1710.9, 12, NSP, MX, T("The Basilica at Tepeyac", "Tepeyac'taki Bazilika"),
     T("1695–1709: a basilica for Our Lady of Guadalupe rises at Tepeyac, north of the city",
       "1695–1709: şehrin kuzeyinde, Tepeyac'ta Guadalupe Meryemi için bir bazilika yükselir"),
     pop=PI(1695, 1710.9), cam=(19.4650, -99.1250, 6.0)),
 seg(1711, 1784.9, 13, NSP, MX, T("The Arches of Chapultepec", "Chapultepec Kemerleri"),
     T("From 1711: a new aqueduct of 904 arches carries water about 4 km into the city",
       "1711'den itibaren: 904 kemerli yeni bir su yolu suyu yaklaşık 4 km öteden şehre taşır"),
     pop=PI(1711, 1784.9), cam=(19.4260, -99.1600, 5.0)),
 seg(1785, 1812.9, 13, NSP, MX, T("Chapultepec Castle", "Chapultepec Şatosu"),
     T("August 1785: a castle is begun on Chapultepec hill; in 1790 the city has 112,926 people",
       "Ağustos 1785: Chapultepec tepesinde şato inşaatı başlar; 1790'da şehirde 112.926 kişi yaşar"),
     pop=PI(1785, 1812.9), cam=(19.4250, -99.1650, 6.0)),
 seg(1813, 1823.9, 12, NSP, MX, T("The Cathedral Is Finished", "Katedral Tamamlanıyor"),
     T("1813: Manuel Tolsá completes the cathedral, 240 years after work began",
       "1813: Manuel Tolsá katedrali, yapımı başladıktan 240 yıl sonra tamamlar"),
     pop=PI(1813, 1823.9), cam=(19.4340, -99.1330, 2.8)),
 seg(1824, 1842.9, 12, REP, MX, T("A Federal Capital", "Federal Başkent"),
     T("1824: the Federal District is created around the capital of independent Mexico",
       "1824: bağımsız Meksika'nın başkenti çevresinde Federal Bölge kurulur"),
     pop=PI(1824, 1842.9), cam=(19.4320, -99.1400, 7.0), chapter=T("Independent Mexico", "Bağımsız Meksika")),
 seg(1843, 1846.9, 12, REP, MX, T("The Zócalo", "Zócalo"),
     T("1843: the Parián market is demolished; a monument's lone base later names the square",
       "1843: Parián çarşısı yıkılır; yalnız kalan bir anıt kaidesi meydana sonradan adını verir"),
     pop=PI(1843, 1846.9), cam=(19.4330, -99.1330, 2.6)),
 seg(1847, 1847.9, 13, REP, MX, T("The US Army Takes the City", "ABD Ordusu Şehri Alıyor"),
     T("13 September 1847: US forces storm Chapultepec Castle; the city falls two days later",
       "13 Eylül 1847: ABD kuvvetleri Chapultepec Şatosu'na saldırır; şehir iki gün sonra düşer"),
     pop=PI(1847, 1847.9), cam=(19.4260, -99.1600, 7.0)),
 seg(1848, 1863.9, 7, REP, MX, pop=PI(1848, 1863.9), cam=(19.4300, -99.1450, 7.5)),
 seg(1864, 1871.9, 13, REP, MX, T("The Empress's Avenue", "İmparatoriçe Bulvarı"),
     T("1864–1867: Emperor Maximilian builds an avenue from the castle towards the city",
       "1864–1867: İmparator Maximilian şatodan şehre doğru bir bulvar yaptırır"),
     pop=PI(1864, 1871.9), cam=(19.4290, -99.1620, 5.0)),
 seg(1872, 1899.9, 12, POR, MX, T("Paseo de la Reforma", "Paseo de la Reforma"),
     T("1872: the avenue is renamed Paseo de la Reforma; a Columbus monument follows in 1877",
       "1872: bulvarın adı Paseo de la Reforma olur; 1877'de bir Kolomb anıtı eklenir"),
     pop=PI(1872, 1899.9), cam=(19.4300, -99.1580, 6.0), chapter=T("Reforma and the Porfiriato", "Reforma ve Porfiriato")),
 seg(1900, 1901.9, 12, POR, MX, T("Won from the Lake", "Gölden Kazanılan"),
     T("By 1900 a new canal and tunnel drain the lakebed; the city has 344,721 people",
       "1900'e kadar yeni bir kanal ve tünel göl yatağını kurutur; şehirde 344.721 kişi yaşar"),
     pop=PI(1900, 1901.9), cam=(19.4300, -99.1000, 16.0)),
 seg(1902, 1909.9, 13, POR, MX, T("Colonia Roma", "Roma Mahallesi"),
     T("1902–1903: Colonia Roma is laid out on the old Romita pastures, west of the centre",
       "1902–1903: Roma Mahallesi, merkezin batısındaki eski Romita meralarında kurulur"),
     pop=PI(1902, 1909.9), cam=(19.4200, -99.1580, 4.2)),
 seg(1910, 1912.9, 13, POR, MX, T("The Angel", "Melek"),
     T("16 September 1910: the Angel of Independence is unveiled for the centenary",
       "16 Eylül 1910: Bağımsızlık Meleği, yüzüncü yıl için açılır"),
     pop=PI(1910, 1912.9), cam=(19.4270, -99.1650, 3.4)),
 seg(1913, 1929.9, 12, MOD, MX, T("The Revolution", "Devrim"),
     T("9–22 February 1913: ten days of fighting in the capital, the Decena Trágica",
       "9–22 Şubat 1913: başkentte on gün süren çatışmalar, Decena Trágica"),
     pop=PI(1913, 1929.9), cam=(19.4320, -99.1450, 5.0), chapter=T("Revolution and Growth", "Devrim ve Büyüme")),
 seg(1930, 1933.9, 12, MOD, MX, T("A Million People", "Bir Milyon İnsan"),
     T("1930: the census counts 1,029,068 people in Mexico City",
       "1930: nüfus sayımı Meksiko'da 1.029.068 kişi sayar"),
     pop=PI(1930, 1933.9), cam=(19.4200, -99.1400, 12.0)),
 seg(1934, 1937.9, 13, MOD, MX, T("Palacio de Bellas Artes", "Bellas Artes Sarayı"),
     T("29 November 1934: the palace opens 30 years after work began; it has sunk about 4 m since",
       "29 Kasım 1934: saray, yapımından 30 yıl sonra açılır; o günden beri yaklaşık 4 m çöktü"),
     pop=PI(1934, 1937.9), cam=(19.4350, -99.1420, 2.6)),
 seg(1938, 1951.9, 12, MOD, MX, T("Monument to the Revolution", "Devrim Anıtı"),
     T("1938: the frame of an unfinished parliament becomes the Monument to the Revolution",
       "1938: yarım kalmış bir meclis binasının iskeleti Devrim Anıtı'na dönüşür"),
     pop=PI(1938, 1951.9), cam=(19.4350, -99.1530, 3.2)),
 seg(1952, 1955.9, 13, MOD, MX, T("Ciudad Universitaria", "Ciudad Universitaria"),
     T("20 November 1952: the new university city is dedicated on the Pedregal lava field",
       "20 Kasım 1952: yeni üniversite kenti Pedregal lav sahasında açılır"),
     pop=PI(1952, 1955.9), cam=(19.3500, -99.1750, 11.0), chapter=T("The Megacity", "Megakent")),
 seg(1956, 1962.9, 13, MOD, MX, T("The First Skyscraper", "İlk Gökdelen"),
     T("30 April 1956: the 44-floor Torre Latinoamericana opens; it rides out the 1957 earthquake",
       "30 Nisan 1956: 44 katlı Torre Latinoamericana açılır; 1957 depremini atlatır"),
     pop=PI(1956, 1962.9), cam=(19.4340, -99.1410, 3.0)),
 seg(1963, 1963.9, 13, MOD, MX, T("A City on the Lakebed", "Göl Yatağında Bir Şehir"),
     T("1963: Ciudad Nezahualcóyotl, built on the dry bed of Lake Texcoco, becomes a municipality",
       "1963: Texcoco Gölü'nün kuru yatağındaki Ciudad Nezahualcóyotl belediye olur"),
     pop=PI(1963, 1963.9), cam=(19.4150, -99.0400, 13.0)),
 seg(1964, 1965.9, 12, MOD, MX, T("Tlatelolco Rebuilt", "Tlatelolco Yeniden"),
     T("1964: a vast housing complex rises around the ruins of Tlatelolco",
       "1964: Tlatelolco kalıntılarının çevresinde dev bir konut sitesi yükselir"),
     pop=PI(1964, 1965.9), cam=(19.4510, -99.1380, 3.6)),
 seg(1966, 1967.9, 12, MOD, MX, T("Estadio Azteca", "Azteca Stadyumu"),
     T("29 May 1966: the Azteca stadium opens; it hosts World Cup finals in 1970 and 1986",
       "29 Mayıs 1966: Azteca stadyumu açılır; 1970 ve 1986 Dünya Kupası finallerine ev sahipliği yapar"),
     pop=PI(1966, 1967.9), cam=(19.3060, -99.1510, 5.0)),
 seg(1968, 1968.95, 13, MOD, MX, T("1968", "1968"),
     T("October 1968: the Tlatelolco massacre of 2 October, then the Summer Olympic Games",
       "Ekim 1968: 2 Ekim'deki Tlatelolco katliamı, ardından Yaz Olimpiyat Oyunları"),
     pop=PI(1968, 1968.95), cam=(19.4450, -99.1400, 5.5)),
 seg(1969, 1975.9, 12, MOD, MX, T("The Metro", "Metro"),
     T("4 September 1969: the first Metro line opens, from Chapultepec to Zaragoza",
       "4 Eylül 1969: ilk metro hattı Chapultepec ile Zaragoza arasında açılır"),
     pop=PI(1969, 1975.9), cam=(19.4250, -99.1300, 12.0)),
 seg(1976, 1984.9, 12, MOD, MX, T("The New Basilica", "Yeni Bazilika"),
     T("12 October 1976: the image of Guadalupe moves into a new basilica seating 10,000",
       "12 Ekim 1976: Guadalupe tasviri 10.000 kişilik yeni bazilikaya taşınır"),
     pop=PI(1976, 1984.9), cam=(19.4820, -99.1180, 4.0)),
 seg(1985, 1985.9, 14, MOD, MX, T("The Earthquake of 1985", "1985 Depremi"),
     T("19 September 1985: a magnitude 8.0 quake; 412 buildings collapse, about 10,000 die",
       "19 Eylül 1985: 8,0 büyüklüğünde deprem; 412 bina çöker, yaklaşık 10.000 kişi ölür"),
     pop=PI(1985, 1985.9), cam=(19.4300, -99.1450, 7.0), chapter=T("Mexico City Today", "Bugünün Meksiko'su")),
 seg(1986, 2015.9, 12, TODAY, MX, T("Santa Fe", "Santa Fe"),
     T("From the 1980s: towers rise on old sand mines and landfills at Santa Fe, in the west",
       "1980'lerden: batıdaki Santa Fe'de eski kum ocakları ve çöplükler üzerinde kuleler yükselir"),
     pop=PI(1986, 2015.9), cam=(19.3690, -99.2550, 6.5)),
 seg(2016, 2019.9, 12, TODAY, MX, T("CDMX", "CDMX"),
     T("2016: the Federal District becomes Mexico City, CDMX; the 246 m Torre Reforma is finished",
       "2016: Federal Bölge Meksiko (CDMX) olur; 246 m'lik Torre Reforma tamamlanır"),
     pop=PI(2016, 2019.9), cam=(19.4260, -99.1700, 4.0)),
 seg(2020, 2026, 18, TODAY, MX, T("Mexico City Today", "Bugünün Meksiko'su"),
     T("9.2 million people in the city (2020) and about 22.5 million in the metro area",
       "Şehirde 9,2 milyon (2020), metropol alanında yaklaşık 22,5 milyon kişi"),
     pop=[21782000, 22505000], cam=(19.4200, -99.1200, 30.0)),
]

for s_ in S: s_["seconds"] = round(s_["seconds"] * 0.93 * 2) / 2   # pace to ~9 min

# ------------------------------------------------------------------ geography of growth (≈ reconstructions, research.md)
ZOC_SQ = rect(ZOCALO[0] - 0.00108, ZOCALO[1] - 0.00114, ZOCALO[0] + 0.00108, ZOCALO[1] + 0.00114)   # 240 × 240 m (ZO)
PRECINCT = oval((19.4350, -99.1322), 230, 200, n=12)
ALAMEDA_P = rect(19.4345, -99.1470, 19.4367, -99.1408)
CHAPULTEPEC = [(19.4250, -99.1780), (19.4230, -99.1900), (19.4180, -99.2020), (19.4080, -99.2050), (19.4060, -99.1920),
               (19.4140, -99.1800)]
TRAZA = rect(19.4265, -99.1420, 19.4400, -99.1250)
COL1700 = [(19.4500, -99.1480), (19.4490, -99.1220), (19.4380, -99.1170), (19.4220, -99.1200), (19.4170, -99.1330),
           (19.4200, -99.1480), (19.4350, -99.1530)]
COL1850 = [(19.4560, -99.1600), (19.4540, -99.1200), (19.4400, -99.1100), (19.4160, -99.1150), (19.4110, -99.1350),
           (19.4150, -99.1540), (19.4330, -99.1620)]
WEST1900 = [(19.4560, -99.1720), (19.4560, -99.1550), (19.4330, -99.1560), (19.4230, -99.1520), (19.4250, -99.1700)]
ROMA_P = [(19.4250, -99.1700), (19.4235, -99.1520), (19.4060, -99.1500), (19.4060, -99.1690)]
CONDESA_P = [(19.4200, -99.1820), (19.4180, -99.1690), (19.4060, -99.1690), (19.4040, -99.1820)]
INNER = [(19.4950, -99.2000), (19.4950, -99.1000), (19.4500, -99.0950), (19.3950, -99.1000), (19.3700, -99.1150),
         (19.3700, -99.2000), (19.4300, -99.2100)]
MID = [(19.5600, -99.2600), (19.5600, -99.0300), (19.4700, -98.9900), (19.3700, -99.0000), (19.3000, -99.0500),
       (19.2900, -99.2200), (19.3600, -99.2700)]
OUTER = [(19.6600, -99.3200), (19.6600, -98.9500), (19.5400, -98.9000), (19.4000, -98.9100), (19.2800, -98.9600),
         (19.2200, -99.0500), (19.2300, -99.2400), (19.3300, -99.3300)]
# hills, parks, the lake remnant (never built on, ≈)
GUADALUPE = [(19.5250, -99.1600), (19.5450, -99.1150), (19.5800, -99.0700), (19.6100, -99.0800), (19.5900, -99.1450),
             (19.5500, -99.1750)]
ESTRELLA = oval((19.3430, -99.0880), 1100, 800, n=12)
CATARINA = oval((19.3150, -99.0150), 4200, 1500, rot_deg=10, n=14)
AJUSCO = [(19.2650, -99.3300), (19.2900, -99.2300), (19.2650, -99.1500), (19.2350, -99.0800), (19.2000, -99.0800),
          (19.2000, -99.3300)]
WESTHILLS = [(19.4500, -99.3400), (19.4000, -99.2950), (19.3300, -99.2900), (19.2800, -99.3000), (19.2800, -99.3400)]
PEDREGAL = oval((19.3150, -99.1950), 1300, 900, n=12)
AIRPORT_P = [(19.4520, -99.0820), (19.4450, -99.0560), (19.4230, -99.0600), (19.4200, -99.0900), (19.4360, -99.0960)]
TEXCOCO_REM = oval((19.4750, -99.0000), 3800, 3400, n=14)
XOCHI_P = oval((19.2750, -99.0850), 2600, 1400, n=12)
OPEN = [CHAPULTEPEC, GUADALUPE, ESTRELLA, CATARINA, AJUSCO, WESTHILLS, PEDREGAL, AIRPORT_P, TEXCOCO_REM, XOCHI_P]
HOLES = [L(p) for p in OPEN]
REFORMA_TOWERS = [(19.4300, -99.1610), (19.4290, -99.1560), (19.4230, -99.1700), (19.4220, -99.1780), (19.4245, -99.1785)]
SANTAFE_P = oval(SANTAFE, 1300, 900, rot_deg=20, n=12)
TLAT_HOUSING = oval((19.4520, -99.1430), 650, 330, rot_deg=-10, n=12)


def D(name, style, poly, frm, to, dens, grain, grow, **kw):
    d = {"name": name, "style": style, "poly": L(poly), "from": frm, "to": to, "density": dens, "grain_m": grain,
         "grow_from": list(grow)}
    d.update(kw); return d


H_CORE = [L(ZOC_SQ), L(PRECINCT)]
districts = [
 D("Tenochtitlan, first island (≈)", "ancient", ISL1325, 1325.5, 1345, 0.5, 40, TEMPLO, holes=[L(PRECINCT)]),
 D("Tlatelolco, first island (≈)", "ancient", ISLTLAT, 1337.5, 1355, 0.5, 40, TLATELOLCO),
 D("Tenochtitlan c.1400 (≈)", "ancient", ISL1400, 1396, 1430, 0.6, 45, TEMPLO, holes=[L(PRECINCT), L(ISL1325)]),
 D("Tlatelolco c.1400 (≈)", "ancient", TLAT1400, 1396, 1430, 0.6, 45, TLATELOLCO, holes=[L(ISLTLAT)]),
 D("Tenochtitlan 1519 (≈)", "ancient", ISL1470, 1469, 1505, 0.72, 45, TEMPLO,
   holes=[L(PRECINCT), L(ISL1400), L(TLAT1400), L(ISL1325), L(ISLTLAT)]),
 D("Tlacopan (≈)", "ancient", oval(TLACOPAN, 450, 350, n=10), 1340, 1420, 0.4, 50, TLACOPAN),
 D("Coyoacán (≈)", "ancient", oval(COYOACAN, 550, 420, n=10), 1340, 1420, 0.4, 50, COYOACAN),
 D("Iztapalapa (≈)", "ancient", oval(IZTAPALAPA, 450, 350, n=10), 1340, 1420, 0.4, 50, IZTAPALAPA),
 D("Spanish traza, 100 blocks (≈)", "roman", TRAZA, 1521.8, 1560, 0.75, 50, ZOCALO, grid_deg=0, holes=H_CORE),
 D("Indigenous barrios (≈)", "ancient", ISL1470, 1522, 1545, 0.45, 55, (19.4300, -99.1450),
   holes=[L(TRAZA), L(PRECINCT)], fade=[1560, 1600, 0.5]),
 D("Colonial city c.1700 (≈)", "roman", COL1700, 1600, 1700, 0.7, 55, ZOCALO, grid_deg=0,
   holes=[L(TRAZA), L(ALAMEDA_P)]),
 D("Colonial city c.1800 (≈)", "roman", COL1850, 1700, 1820, 0.7, 55, ZOCALO, grid_deg=0,
   holes=[L(COL1700), L(ALAMEDA_P)]),
 D("Western colonias, 19th century (≈)", "stone", WEST1900, 1850, 1900, 0.7, 60, (19.4400, -99.1560), grid_deg=0),
 D("Colonia Roma (≈)", "stone", ROMA_P, 1903, 1925, 0.75, 60, ROMA, grid_deg=0),
 D("Condesa (≈)", "stone", CONDESA_P, 1910, 1935, 0.7, 60, CONDESA),
 D("Inner city 1910–1950 (≈)", "suburb", INNER, 1905, 1950, 0.65, 95, CENTRO,
   holes=[L(COL1850), L(WEST1900), L(ROMA_P), L(CONDESA_P), L(CHAPULTEPEC), L(ALAMEDA_P)]),
 D("Metropolis 1945–1980 (≈)", "suburb", MID, 1945, 1980, 0.7, 140, CENTRO, holes=[L(INNER)] + HOLES),
 D("Metropolis 1970–2010 (≈)", "suburb", OUTER, 1970, 2010, 0.45, 230, CENTRO, holes=[L(MID)] + HOLES),
 D("Tlatelolco housing (≈)", "modern", TLAT_HOUSING, 1964, 1965.5, 0.6, 80, TLATELOLCO,
   holes=[L(oval(TLATELOLCO, 120, 100, n=8))]),
 D("Reforma towers (≈)", "highrise", REFORMA_TOWERS, 1990, 2020, 0.35, 90, ANGEL),
 D("Santa Fe (≈)", "highrise", SANTAFE_P, 1988, 2015, 0.35, 110, SANTAFE),
]

TM_C = "#e8ddc6"


def tm_box(name, at, size, built, removed, wall="#e8ddc6", roof="#d7c6a4"):
    return {"type": "box", "name": name, "at": list(at), "built": built, "removed": removed, "rise_s": 4,
            "size_m": size, "scale": 1.6, "colors": {"wall": wall, "roof": roof}}


def latoff(p, m):
    return (p[0] + m / 1000 / KY, p[1])


landmarks = [
 # Templo Mayor as nested boxes (a stepped pyramid), early (1325–1454) and late (1454/1487–1521) forms (TM)
 tm_box(T("Templo Mayor (early)", "Templo Mayor (erken)"), TEMPLO, [40, 34, 10], 1326, 1454.5),
 tm_box(T("Templo Mayor (early, top)", "Templo Mayor (erken, üst)"), TEMPLO, [24, 20, 18], 1326, 1454.5),
 tm_box(T("Templo Mayor", "Templo Mayor"), TEMPLO, [100, 80, 12], 1454.5, 1521.6),
 tm_box(T("Templo Mayor tier 2", "Templo Mayor 2. kat"), TEMPLO, [82, 64, 24], 1454.5, 1521.6),
 tm_box(T("Templo Mayor tier 3", "Templo Mayor 3. kat"), TEMPLO, [64, 50, 36], 1454.5, 1521.6),
 tm_box(T("Templo Mayor tier 4", "Templo Mayor 4. kat"), TEMPLO, [46, 38, 46], 1487, 1521.6),
 tm_box(T("Shrine of Huitzilopochtli", "Huitzilopochtli tapınağı"), latoff(TEMPLO, -10), [14, 12, 60], 1487, 1521.6,
        wall="#efe7d6", roof="#a8473a"),
 tm_box(T("Shrine of Tlaloc", "Tlaloc tapınağı"), latoff(TEMPLO, 10), [14, 12, 60], 1487, 1521.6,
        wall="#efe7d6", roof="#3f6f99"),
 {"type": "palace", "name": T("National Palace", "Ulusal Saray"), "at": list(PALACE), "built": 1522.5, "rise_s": 6,
  "size_m": [200, 170, 18], "rot_deg": 90, "colors": {"wall": "#9c4a3c", "roof": "#7d6c5d"}},
 {"type": "church", "name": T("First cathedral", "İlk katedral"), "at": list(CHURCH1), "built": 1524.5, "removed": 1645,
  "rise_s": 4, "size_m": [60, 20, 16], "scale": 1.4, "rot_deg": 90, "colors": {"wall": "#d9cdb5", "roof": "#8a6f62"}},
 {"type": "cathedral", "name": T("Metropolitan Cathedral", "Metropolitan Katedrali"), "at": list(CATHEDRAL),
  "built": 1573.5, "rise_s": 30, "size_m": [128, 59, 67], "rot_deg": 90, "scale": 1.2,
  "colors": {"wall": "#c9b89a", "roof": "#8d8f92"}},
 {"type": "aqueduct", "name": T("Aztec aqueduct (≈ route)", "Aztek su yolu (≈ güzergâh)"),
  "at": [round((CHAP_SPRING[0] + 19.4375) / 2, 5), round((CHAP_SPRING[1] - 99.1530) / 2, 5)], "built": 1418.3,
  "removed": 1521.6, "rise_s": 5, "size_m": [2700, 8, 12], "rot_deg": -15, "colors": {"wall": "#cbb393"}},
 {"type": "aqueduct", "name": T("Chapultepec aqueduct, 904 arches", "Chapultepec su kemeri, 904 kemer"),
  "at": [round((CHAP_SPRING[0] + SALTO[0]) / 2, 5), round((CHAP_SPRING[1] + SALTO[1]) / 2, 5)], "built": 1711.3,
  "removed": 1890, "rise_s": 8, "size_m": [3700, 12, 22], "rot_deg": -9, "colors": {"wall": "#d8c7a4"}},
 {"type": "domechurch", "name": T("Old Basilica of Guadalupe", "Eski Guadalupe Bazilikası"), "at": [19.4843, -99.1182],
  "built": 1695.3, "rise_s": 8, "size_m": [70, 40, 38], "scale": 1.5, "colors": {"wall": "#d8c4a4", "roof": "#c7a14a", "towers": True}},
 {"type": "castle", "name": T("Chapultepec Castle", "Chapultepec Şatosu"), "at": list(CASTLE), "built": 1785.7,
  "rise_s": 8, "size_m": [130, 60, 20], "scale": 1.3, "colors": {"wall": "#e6dccb", "roof": "#8a6f62"}},
 {"type": "column", "name": T("Angel of Independence", "Bağımsızlık Meleği"), "at": list(ANGEL), "built": 1902.0,
  "rise_s": 10, "size_m": [10, 10, 45], "scale": 3.0, "colors": {"wall": "#e9e3d4", "roof": "#d4af37"}},
 {"type": "domechurch", "name": T("Palacio de Bellas Artes", "Bellas Artes Sarayı"), "at": list(BELLAS), "built": 1904.8,
  "rise_s": 22, "size_m": [110, 80, 50], "scale": 1.3, "colors": {"wall": "#efeae0", "roof": "#d98a3c"}},
 {"type": "domechurch", "name": T("Monument to the Revolution", "Devrim Anıtı"), "at": list(REVOLUCION), "built": 1937.6,
  "rise_s": 5, "size_m": [45, 45, 67], "scale": 1.4, "colors": {"wall": "#9b8f80", "roof": "#3f5a4a", "lantern": True}},
 {"type": "box", "name": T("Ciudad Universitaria library", "Ciudad Universitaria kütüphanesi"), "at": list(CU),
  "built": 1952.2, "rise_s": 5, "size_m": [60, 40, 50], "scale": 1.6, "colors": {"wall": "#b98a52", "roof": "#8a8f92"}},
 {"type": "skyscraper", "name": T("Torre Latinoamericana", "Torre Latinoamericana"), "at": list(TORRELAT),
  "built": 1955.2, "rise_s": 8, "size_m": [40, 40, 166], "scale": 1.3, "colors": {"wall": "#9fb0b8"}},
 {"type": "stadium", "name": T("Estadio Azteca", "Azteca Stadyumu"), "at": list(AZTECA), "built": 1965.0, "rise_s": 4,
  "size_m": [290, 250, 45], "scale": 1.5, "colors": {"wall": "#d9d6cf", "roof": "#8f9497"}},
 {"type": "dome_arena", "name": T("New Basilica of Guadalupe", "Yeni Guadalupe Bazilikası"), "at": [19.4836, -99.1163],
  "built": 1975.6, "rise_s": 6, "size_m": [100, 100, 42], "colors": {"wall": "#d9d6cf", "roof": "#3f6f62"}},
 {"type": "box", "name": T("Airport terminal", "Havalimanı terminali"), "at": list(AIRPORT), "built": 1952.8,
  "rise_s": 5, "size_m": [400, 90, 20], "rot_deg": -40, "colors": {"wall": "#d9d9d6", "roof": "#9a9c9e"}},
 {"type": "skyscraper", "name": T("Torre Reforma", "Torre Reforma"), "at": list(TREFORMA), "built": 2015.4, "rise_s": 8,
  "size_m": [50, 50, 246], "scale": 1.2, "colors": {"wall": "#b7a58c"}},
]

roads = [
 {"name": "Causeway to Tepeyac (≈) → Calzada de los Misterios", "path": L(CW_TEPEYAC), "from": 1430, "kind": "road",
  "width_m": 14},
 {"name": "Causeway to Tlacopan (≈) → Calzada México-Tacuba", "path": L(CW_TLACOPAN), "from": 1430, "kind": "road",
  "width_m": 14},
 {"name": "Causeway to Iztapalapa (≈) → San Antonio Abad / Tlalpan", "path": L(CW_IZTA), "from": 1430, "kind": "road",
  "width_m": 14},
 {"name": "Causeway branch to Coyoacán (≈)", "path": L(CW_COYO), "from": 1430, "kind": "road", "width_m": 12},
 {"name": "Paseo de la Reforma (≈)", "path": L([CABALLITO, (19.4330, -99.1550), (19.4270, -99.1677), (19.4240, -99.1740),
  (19.4215, -99.1785)]), "from": 1864.5, "kind": "avenue", "width_m": 40},
 {"name": "Airport runway (≈)", "path": L([(19.4250, -99.0860), (19.4470, -99.0600)]), "from": 1931.4, "kind": "motorway",
  "width_m": 50},
]
walls = [
 {"name": "Dike of Nezahualcoyotl (≈ line)", "path": L(DIKE), "built": 1453, "removed": 1650, "height": "low",
  "towers_m": 0, "double": False, "moat": False},
]

fires = [
 {"year": 1521.45, "poly": L(ISL1470), "duration_s": 9, "plumes": 12},
]
smoke = [
 {"at": list(TEMPLO), "from": 1521.45, "to": 1521.7, "scale": 1.6},
 {"at": list(TLATELOLCO), "from": 1521.45, "to": 1521.7, "scale": 1.3},
]


def lab(en, tr, at, frm=None, to=None, kind="place", now=None, lift=None):
    d = {"text": T(en, tr), "at": list(at), "kind": kind}
    if frm is not None: d["from"] = frm
    if to is not None: d["to"] = to
    if now: d["now"] = T(*now)
    if lift: d["lift_m"] = lift
    return d


labels = [
 lab("LAKE TEXCOCO", "TEXCOCO GÖLÜ", (19.4400, -99.0300), kind="water", to=1453),
 lab("Tenochtitlan", "Tenochtitlan", TEMPLO, 1325, 1336.9, lift=30),
 lab("Tlatelolco", "Tlatelolco", TLATELOLCO, 1337, 1374.9, now=("Plaza de las Tres Culturas", "Üç Kültür Meydanı"), lift=20),
 lab("Templo Mayor", "Templo Mayor", TEMPLO, 1375, 1417.9, now=("Templo Mayor Museum", "Templo Mayor Müzesi"), lift=40),
 lab("Chapultepec springs", "Chapultepec kaynakları", CHAP_SPRING, 1418, 1452.9, lift=20),
 lab("Causeway to Tlacopan", "Tlacopan geçidi", (19.4460, -99.1720), 1418, 1452.9,
     now=("Calzada México-Tacuba", "Calzada México-Tacuba"), lift=10),
 lab("Dike of Nezahualcoyotl", "Nezahualcoyotl Seti", (19.4300, -99.0975), 1453, 1472.9, lift=10),
 lab("Causeway to Iztapalapa", "Iztapalapa geçidi", (19.3900, -99.1390), 1453, 1472.9,
     now=("Calzada San Antonio Abad", "Calzada San Antonio Abad"), lift=10),
 lab("Tlatelolco market", "Tlatelolco pazarı", TLATELOLCO, 1473, 1486.9, lift=20),
 lab("Templo Mayor", "Templo Mayor", TEMPLO, 1487, 1518.9, lift=80),
 lab("Causeway to Tepeyac", "Tepeyac geçidi", (19.4720, -99.1260), 1519, 1519.95,
     now=("Calzada de los Misterios", "Calzada de los Misterios"), lift=10),
 lab("Moctezuma's palace", "Moctezuma'nın sarayı", PALACE, 1519, 1519.95, now=("National Palace", "Ulusal Saray"), lift=20),
 lab("Plaza Mayor", "Plaza Mayor", ZOCALO, 1521.75, 1523.9, now=("the Zócalo", "Zócalo"), lift=10),
 lab("National Palace", "Ulusal Saray", PALACE, 1524, 1550.9, lift=30),
 lab("Metropolitan Cathedral", "Metropolitan Katedrali", CATHEDRAL, 1573, 1591.9, lift=60),
 lab("Old Aztec market", "Eski Aztek pazarı", ALAMEDA, 1592, 1606.9, now=("Alameda Central", "Alameda Central"), lift=10),
 lab("LAKE TEXCOCO", "TEXCOCO GÖLÜ", (19.4400, -99.0300), 1607, 1634.9, kind="water"),
 lab("Tepeyac", "Tepeyac", TEPEYAC, 1695, 1710.9, lift=60),
 lab("Chapultepec aqueduct", "Chapultepec su kemeri", (19.4240, -99.1600), 1711, 1784.9,
     now=("Avenida Chapultepec", "Chapultepec Caddesi"), lift=15),
 lab("Chapultepec Castle", "Chapultepec Şatosu", CASTLE, 1785, 1812.9, lift=40),
 lab("Plaza de la Constitución", "Anayasa Meydanı", ZOCALO, 1843, 1846.9, now=("the Zócalo", "Zócalo"), lift=10),
 lab("Chapultepec Castle", "Chapultepec Şatosu", CASTLE, 1847, 1847.9, lift=40),
 lab("Paseo de la Emperatriz", "İmparatoriçe Bulvarı", (19.4300, -99.1600), 1864, 1871.9,
     now=("Paseo de la Reforma", "Paseo de la Reforma"), lift=10),
 lab("Paseo de la Reforma", "Paseo de la Reforma", (19.4300, -99.1600), 1872, 1899.9, lift=10),
 lab("Llanos de Balbuena", "Balbuena Ovaları", AIRPORT, 1900, 1901.9, now=("Mexico City airport", "Meksiko havalimanı")),
 lab("LAKE TEXCOCO", "TEXCOCO GÖLÜ", (19.4500, -98.9700), 1900, 1901.9, kind="water"),
 lab("Romita pastures", "Romita meraları", ROMA, 1902, 1909.9, now=("Colonia Roma", "Roma Mahallesi"), lift=10),
 lab("Angel of Independence", "Bağımsızlık Meleği", ANGEL, 1910, 1912.9, lift=70),
 lab("Palacio de Bellas Artes", "Bellas Artes Sarayı", BELLAS, 1934, 1937.9, lift=70),
 lab("Unfinished parliament", "Yarım kalan meclis", REVOLUCION, 1938, 1951.9,
     now=("Monument to the Revolution", "Devrim Anıtı"), lift=90),
 lab("Ciudad Universitaria", "Ciudad Universitaria", CU, 1952, 1955.9, lift=60),
 lab("Torre Latinoamericana", "Torre Latinoamericana", TORRELAT, 1956, 1962.9, lift=230),
 lab("Old bed of Lake Texcoco", "Eski Texcoco Gölü yatağı", NEZA, 1963, 1963.9,
     now=("Ciudad Nezahualcóyotl", "Ciudad Nezahualcóyotl")),
 lab("Tlatelolco", "Tlatelolco", TLATELOLCO, 1964, 1965.9, lift=20),
 lab("Estadio Azteca", "Azteca Stadyumu", AZTECA, 1966, 1967.9, lift=60),
 lab("Tlatelolco", "Tlatelolco", TLATELOLCO, 1968, 1968.95, lift=20),
 lab("Basilica of Guadalupe", "Guadalupe Bazilikası", BASILICA, 1976, 1984.9, lift=60),
 lab("Centro Histórico", "Tarihî Merkez", CENTRO, 1985, 1985.9, lift=20),
 lab("Sand mines and landfills", "Kum ocakları ve çöplükler", SANTAFE, 1986, 2015.9,
     now=("Santa Fe business district", "Santa Fe iş merkezi"), lift=40),
 lab("Torre Reforma", "Torre Reforma", TREFORMA, 2016, 2019.9, lift=320),
 lab("Centro Histórico", "Tarihî Merkez", CENTRO, 2020, lift=20),
 lab("Roma", "Roma", ROMA, 2020),
 lab("Coyoacán", "Coyoacán", COYOACAN, 2020),
 lab("Iztapalapa", "Iztapalapa", (19.3600, -99.0600), 2020),
 lab("Gustavo A. Madero", "Gustavo A. Madero", GAM, 2020),
 lab("Ciudad Nezahualcóyotl", "Ciudad Nezahualcóyotl", NEZA, 2020),
 lab("Santa Fe", "Santa Fe", SANTAFE, 2020),
 lab("Xochimilco", "Xochimilco", XOCHIMILCO, 2020),
]

N_YEARS = 700
city = {
 "slug": "mexico-city", "seed": 1325, "long_ok": True,
 "name": T("Mexico City", "Meksiko"),
 "intro": T("700 Years in 9 Minutes", "9 Dakikada 700 Yıl"), "intro_seconds": 3,
 "cold_open": {"seconds": 7, "hold": 4.5,
               "kicker": T("700 years · from an island in a lake to a megacity", "700 yıl · göldeki bir adadan megakente"),
               "camera": {"center": [19.4250, -99.1350], "dist_km": 16.0}},
 "people_notes": True,
 "closing_question": T("When did your family's story in Mexico City begin?", "Ailenizin Meksiko hikâyesi hangi yıl başladı?"),
 "music": {"style": "eras"},
 "geo": {"bbox": [19.10, -99.40, 19.75, -98.80], "cell_m": 120, "core_bbox": [19.33, -99.20, 19.49, -99.06],
         "core_cell_m": 30, "osm_water": False},
 "view": {"azimuth_deg": 270, "pitch_deg": 46, "fov": 34},
 "render": {"vertical_exaggeration": 0.08},
 "segments": S,
 "districts": districts,
 "walls": walls, "roads": roads, "landmarks": landmarks, "fires": fires, "smoke": smoke,
 "timed_water": FILL,
 "open_spaces": [{"name": n, "poly": L(p)} for n, p in [
  ("Chapultepec (≈)", CHAPULTEPEC), ("Sierra de Guadalupe (≈)", GUADALUPE), ("Cerro de la Estrella (≈)", ESTRELLA),
  ("Sierra de Santa Catarina (≈)", CATARINA), ("Ajusco foothills (≈)", AJUSCO), ("Western hills (≈)", WESTHILLS),
  ("Pedregal reserve (≈)", PEDREGAL), ("Airport (≈)", AIRPORT_P), ("Lake Texcoco remnant (≈)", TEXCOCO_REM),
  ("Xochimilco wetlands (≈)", XOCHI_P), ("Zócalo", ZOC_SQ), ("Alameda Central (≈)", ALAMEDA_P),
  ("Sacred precinct (≈)", PRECINCT)]],
 "labels": labels,
 "youtube": {
  "title": T("Mexico City: 700 Years in 9 Minutes (3D Timelapse)", "Meksiko: 9 Dakikada 700 Yıl (3D Timelapse)"),
  "description": T(
   "Around 1325 the Mexica founded Tenochtitlan on a small island in Lake Texcoco. Watch the island grow, Tlatelolco "
   "rise beside it, the causeways, the aqueduct from Chapultepec and the great dike, and the Templo Mayor reach its "
   "final form — a city of 200,000 or more when Cortés saw it in 1519. Then the siege of 1521, the Spanish grid on the "
   "ruins, the cathedral that took 240 years, the flood of 1629 and the long draining of the lake; Chapultepec Castle, "
   "Paseo de la Reforma, Colonia Roma, the Angel of Independence and Bellas Artes; Ciudad Universitaria, the Torre "
   "Latinoamericana, a city built on the dry lakebed, the Azteca, the Metro, the 1985 earthquake, Santa Fe and Torre "
   "Reforma — up to about 22.5 million people in the metro area today, with the year and the population on screen.",
   "1325 civarında Mexicalar Texcoco Gölü'ndeki küçük bir adada Tenochtitlan'ı kurdu. Adanın büyümesini, yanında "
   "Tlatelolco'nun yükselmesini, geçitleri, Chapultepec'ten gelen su yolunu ve büyük seti, Templo Mayor'un son halini "
   "alışını izleyin — Cortés 1519'da gördüğünde 200.000 ya da daha fazla kişinin yaşadığı bir şehir. Ardından 1521 "
   "kuşatması, yıkıntılar üzerine çizilen İspanyol ızgarası, 240 yılda biten katedral, 1629 seli ve gölün uzun süren "
   "kurutulması; Chapultepec Şatosu, Paseo de la Reforma, Roma Mahallesi, Bağımsızlık Meleği ve Bellas Artes; Ciudad "
   "Universitaria, Torre Latinoamericana, kurumuş göl yatağında kurulan bir şehir, Azteca, metro, 1985 depremi, Santa Fe "
   "ve Torre Reforma — bugün metropol alanında yaşayan yaklaşık 22,5 milyon kişiye kadar; yıl ve nüfus ekranda."),
  "tags": ["mexico city history", "history of mexico city", "tenochtitlan", "aztec capital", "3d timelapse",
           "city evolution", "how mexico city grew", "mexico city timelapse", "lake texcoco", "templo mayor",
           "cdmx", "urban history"],
  "hashtags": ["#MexicoCity", "#History", "#Timelapse"],
  "playlist": T("Cities of North America", "Kuzey Amerika Şehirleri"),
  "thumb": {"line1": T("Mexico City", "Meksiko"), "line2": T("1325 → TODAY", "1325 → BUGÜN"),
            "line3": T("From a lake island to a megacity", "Göldeki bir adadan megakente"),
            "extra": "&pitch=32&az=270&cam=19.4330,-99.1360,4.5", "style": "v2"},
 },
 "sources": [],
}
total = sum(s_["seconds"] for s_ in S) + city["cold_open"]["seconds"]
mins = round(total / 60)
city["intro"] = T(f"{N_YEARS} Years in {mins} Minutes", f"{mins} Dakikada {N_YEARS} Yıl")
city["youtube"]["title"] = T(f"Mexico City: {N_YEARS} Years in {mins} Minutes (3D Timelapse)",
                             f"Meksiko: {mins} Dakikada {N_YEARS} Yıl (3D Timelapse)")
city["sources"] = json.load(open(os.path.join(HERE, "_sources.json")))
json.dump(city, open(os.path.join(HERE, "city.json"), "w"), ensure_ascii=False, indent=1)
print("segments", len(S), "duration", total, "s =", f"{int(total) // 60}:{int(total) % 60:02d}", "| lake polys", len(FILL))
