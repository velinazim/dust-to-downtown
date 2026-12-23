"""Builds cities/las-vegas/city.json. Every date/figure is from research.md (sources listed there).
Run: python3 cities/las-vegas/_build.py
Footprints of growth are simplified reconstructions (marked ≈); landmark points are Wikipedia/Wikiwand infobox
coordinates where research.md says so, otherwise ≈ placements next to a sourced point."""
import json, math, os

T = lambda en, tr: {"en": en, "tr": tr}
HERE = os.path.dirname(os.path.abspath(__file__))
LAT0 = 36.15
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


# ------------------------------------------------------------------ sourced points (research.md "Coordinates")
SPRINGS = (36.1728, -115.1894)        # Las Vegas Springs (Wikiwand)
FORT = (36.18056, -115.13361)         # Old Las Vegas Mormon Fort (WP)
GOLDEN_GATE = (36.1714, -115.1459)    # ≈ 1 Fremont St, corner of Fremont and Main (address only, WP has no coords)
DEPOT = (36.17236, -115.14711)        # Plaza / Union Plaza station (WP) = railroad depot site
EL_CORTEZ = (36.169369, -115.138628)  # WP
NUGGET = (36.170833, -115.144722)     # WP
MOB = (36.172823, -115.141252)        # Mob Museum (federal courthouse 1933), WP
SMITH = (36.16861, -115.15222)        # WP
WESTSIDE = (36.1775, -115.1530)       # ≈ around the Moulin Rouge / F Street (Westside timeline)
MOULIN = (36.17833, -115.15361)       # WP
HUNTRIDGE_TH = (36.15811, -115.13627) # Huntridge Theater (WP)
HUNTRIDGE = (36.1560, -115.1370)      # ≈ neighbourhood (Charleston–Oakey, 9th–15th)
EL_RANCHO = (36.14139, -115.16056)    # WP
FLAMINGO = (36.1161, -115.1706)
DESERT_INN = (36.12861, -115.16639)
SAHARA = (36.14222, -115.15639)
SANDS = (36.12139, -115.16889)        # = Venetian
RIVIERA = (36.135, -115.162)
STARDUST = (36.13361, -115.16583)     # 36°8′1″N 115°9′57″W
CAESARS = (36.11778, -115.17500)
INTERNATIONAL = (36.1355, -115.1520)  # ≈ 3000 Paradise Rd, north of the Convention Center (no WP coords)
LVCC = (36.131516, -115.151507)
MGM73 = (36.11389, -115.16944)
MIRAGE = (36.12111, -115.17528)
EXCALIBUR = (36.09889, -115.17556)
LUXOR = (36.09556, -115.17583)
MGM93 = (36.1022, -115.1695)
STRAT = (36.147386, -115.155389)
BELLAGIO = (36.11306, -115.17639)
WYNN = (36.1286, -115.1664)
CITYCENTER = (36.107725, -115.17574)
FONTAINEBLEAU = (36.1375, -115.15889)
SPHERE = (36.12056, -115.16139)
ALLEGIANT = (36.09056, -115.18389)
TMOBILE = (36.10278, -115.17833)
SIGN = (36.082056, -115.17278)
AIRPORT = (36.0800, -115.1522)
NELLIS = (36.24917, -114.99611)
UNLV = (36.10779, -115.14376)
HENDERSON = (36.033, -114.983)
NLV = (36.22861, -115.14667)
SUMMERLIN = (36.183, -115.333)
PARADISE = (36.08194, -115.12472)
SPRING_VALLEY = (36.1125, -115.25028)
ENTERPRISE = (36.03139, -115.19806)

# downtown grid: Fremont St runs from Golden Gate (Main St) to El Cortez (6th St) ≈ 18.6° south of east
_dx, _dn = (EL_CORTEZ[1] - GOLDEN_GATE[1]) * KX, (EL_CORTEZ[0] - GOLDEN_GATE[0]) * KY
ANG = math.atan2(_dn, _dx)                      # ≈ -0.325 rad
GRID = round(math.degrees(ANG))
UE, UN = math.cos(ANG), math.sin(ANG)           # unit along Fremont (east-south-east)
VE, VN = -UN, UE                                # unit across (north-north-east, along Main St and the tracks)


def uv(u, v):   # km along Fremont / across, from Main & Fremont
    e, n = u * UE + v * VE, u * UN + v * VN
    return (GOLDEN_GATE[0] + n / KY, GOLDEN_GATE[1] + e / KX)


# Clark's Las Vegas Townsite: Main–Fifth Streets, Stewart–Garces Avenues (SHPO report). Stewart passes the Mob Museum
# (300 Stewart Ave) ≈ 0.28 km north of Fremont; Garces is five blocks south (≈ 0.70 km); Fifth ≈ five blocks east.
TOWNSITE = [uv(-0.02, 0.29), uv(0.60, 0.29), uv(0.60, -0.70), uv(-0.02, -0.70)]
BLOCK16 = [uv(0.115, 0.15), uv(0.235, 0.15), uv(0.235, 0.285), uv(0.115, 0.285)]   # First–Second, Ogden–Stewart
CITY_1940 = [uv(-0.9, 1.6), uv(1.9, 1.6), uv(2.3, -1.2), uv(1.4, -2.4), uv(-0.3, -2.0), uv(-1.1, 0.0)]
FIRE_1905 = oval(WESTSIDE, 380, 330, n=12)

TRACKS = [(36.32, -115.085), (36.24, -115.118), uv(-0.05, 2.0), uv(-0.05, 0.0), uv(-0.05, -0.9),
          (36.150, -115.1650), (36.138, -115.1760), (36.115, -115.1860), (36.09, -115.1920), (36.05, -115.205), (35.95, -115.222)]
STRIP_RD = [uv(0.62, 0.0), (36.160, -115.1470), (36.150, -115.1530), (36.1422, -115.1580), (36.1350, -115.1640),
            (36.1286, -115.1690), (36.1200, -115.1717), (36.1100, -115.1728), (36.1000, -115.1730), (36.0821, -115.1728),
            (36.04, -115.178), (35.95, -115.18)]
STRIP = [(36.1500, -115.1590), (36.1500, -115.1500), (36.1350, -115.1555), (36.1100, -115.1655), (36.0880, -115.1660),
         (36.0880, -115.1810), (36.1100, -115.1810), (36.1300, -115.1735), (36.1440, -115.1640)]

# ------------------------------------------------------------------ timeline
def seg(frm, to, sec, era, city, title=None, sub=None, pop=None, cam=None, chapter=None):
    d = {"from": frm, "to": to, "seconds": sec, "era": era, "city_name": city}
    if title: d["title"] = title; d["sub"] = sub
    if pop is not None: d["population"] = pop
    if cam: d["camera"] = {"center": [cam[0], cam[1]], "dist_km": cam[2]}
    if chapter: d["chapter"] = chapter
    return d


MEAD = T("The Meadows", "Çayırlar"); RAIL = T("Railroad Town", "Demiryolu Kasabası"); DAM = T("Dam and Dice", "Baraj ve Zar")
STRIPE = T("The Strip", "Strip"); CORP = T("Corporate Vegas", "Şirketler Dönemi"); MEGA = T("Megaresorts", "Dev Oteller")
TODAY = T("Today", "Bugün")
LV = T("Las Vegas", "Las Vegas")

# Population counter = Clark County (= the census metro area since 1970, Valley article); research.md "Population".
# Anchors are sourced; values between them are log-interpolated. 1900 (22) and 1904 (≈1,500) are Las Vegas only.
ANCH = [(1904, 1500), (1910, 3321), (1920, 4859), (1930, 8532), (1940, 16414), (1950, 48289), (1960, 127016),
        (1970, 273288), (1980, 463087), (1990, 741459), (2000, 1375765), (2010, 1951269), (2020, 2266452), (2024, 2398871),
        (2026, 2398871)]


def P(y):
    for (y0, p0), (y1, p1) in zip(ANCH, ANCH[1:]):
        if y0 <= y <= y1:
            u = (y - y0) / (y1 - y0); v = math.exp(math.log(p0) + (math.log(p1) - math.log(p0)) * u)
            return int(round(v, -1 if v < 10000 else (-2 if v < 100000 else -3)))
    raise ValueError(y)


PI = lambda a, b: [P(a), P(b)]
DT = uv(0.25, -0.1)
S = [
 seg(1829, 1843.9, 12, MEAD, LV, T("The Meadows", "Çayırlar"),
     T("1829: traders on the Old Spanish Trail name the Nuwuvi springs and meadows Las Vegas",
       "1829: Eski İspanyol Yolu'ndaki tüccarlar Nuwuvi pınarlarına ve çayırlarına Las Vegas der"),
     cam=(36.176, -115.165, 7.0), chapter=T("The Meadows", "Çayırlar")),
 seg(1844, 1854.9, 11, MEAD, LV, T("Frémont Camps Here", "Frémont Burada Konaklar"),
     T("May 1844: John C. Frémont's US expedition camps at the springs and maps the trail",
       "Mayıs 1844: John C. Frémont'un ABD seferi pınarlarda konaklar ve yolu haritaya geçirir"),
     cam=(36.175, -115.180, 5.0)),
 seg(1855, 1856.9, 11, MEAD, LV, T("The Mormon Fort", "Mormon Kalesi"),
     T("June 1855: 30 Mormon settlers led by William Bringhurst build an adobe fort by the creek",
       "Haziran 1855: Bringhurst önderliğindeki 30 Mormon yerleşimci derenin yanına kerpiç kale yapar"),
     cam=(36.1800, -115.1350, 2.6), chapter=T("Fort and Ranch", "Kale ve Çiftlik")),
 seg(1857, 1864.9, 11, MEAD, LV, T("The Fort Is Abandoned", "Kale Terk Ediliyor"),
     T("March 1857: crop failures and disputes send the settlers home; the fort stands empty",
       "Mart 1857: kötü hasat ve anlaşmazlıklar yerleşimcileri geri gönderir; kale boş kalır"),
     cam=(36.1800, -115.1380, 3.0)),
 seg(1865, 1880.9, 11, MEAD, LV, T("Las Vegas Rancho", "Las Vegas Çiftliği"),
     T("1865: Octavius Gass takes over the old fort and turns it into the Las Vegas Rancho",
       "1865: Octavius Gass eski kaleyi devralır ve Las Vegas Çiftliği'ne dönüştürür"),
     cam=(36.1790, -115.1450, 3.6)),
 seg(1881, 1901.9, 11, MEAD, LV, T("Helen Stewart's Ranch", "Helen Stewart'ın Çiftliği"),
     T("1881: Archibald Stewart takes the ranch; after his death in 1884 Helen Stewart runs it",
       "1881: Archibald Stewart çiftliği alır; 1884'te ölümünden sonra çiftliği Helen Stewart yönetir"),
     pop=22, cam=(36.1780, -115.1550, 4.5)),
 seg(1902, 1903.9, 11, MEAD, LV, T("Sold to the Railroad", "Demiryoluna Satılıyor"),
     T("1902: Helen Stewart sells the ranch and its spring water to Senator William Clark's railroad",
       "1902: Helen Stewart çiftliği ve pınar suyunu Senatör William Clark'ın demiryoluna satar"),
     cam=(36.1760, -115.1600, 6.0)),
 seg(1904, 1905.3, 11, RAIL, LV, T("McWilliams Townsite", "McWilliams Kasabası"),
     T("1904: surveyor J. T. McWilliams lays out a town west of the coming railroad tracks",
       "1904: haritacı J. T. McWilliams, gelecek demiryolu hattının batısında bir kasaba planlar"),
     pop=PI(1904, 1905.3), cam=(36.1745, -115.1500, 2.6), chapter=T("Railroad Town", "Demiryolu Kasabası")),
 seg(1905.37, 1905.65, 12, RAIL, LV, T("The Land Auction", "Arsa Müzayedesi"),
     T("15 May 1905: the railroad auctions lots east of the tracks — the birthday of Las Vegas",
       "15 Mayıs 1905: demiryolu hattın doğusundaki arsaları satışa çıkarır — Las Vegas'ın doğum günü"),
     pop=PI(1905.37, 1905.65), cam=(DT[0], DT[1], 2.0)),
 seg(1905.67, 1905.99, 11, RAIL, LV, T("Fire in the Old Town", "Eski Kasabada Yangın"),
     T("5 September 1905: fire sweeps through the McWilliams Townsite west of the tracks",
       "5 Eylül 1905: hattın batısındaki McWilliams Kasabası'nı yangın kasıp kavurur"),
     pop=PI(1905.67, 1905.99), cam=(36.1750, -115.1495, 2.2)),
 seg(1906, 1908.9, 11, RAIL, LV, T("Hotel Nevada", "Hotel Nevada"),
     T("1906: the Hotel Nevada opens at Fremont and Main; it still runs today as the Golden Gate",
       "1906: Fremont ile Main'in köşesinde Hotel Nevada açılır; bugün hâlâ Golden Gate adıyla çalışır"),
     pop=PI(1906, 1908.9), cam=(36.1715, -115.1455, 1.6)),
 seg(1909, 1910.9, 11, RAIL, LV, T("Block 16", "16. Blok"),
     T("Liquor may be sold only on Blocks 16 and 17, and Block 16 becomes the saloon district",
       "İçki yalnızca 16 ve 17. bloklarda satılabilir; 16. Blok meyhaneler bölgesi olur"),
     pop=PI(1909, 1910.9), cam=(36.1720, -115.1440, 1.6)),
 seg(1911, 1918.9, 11, RAIL, LV, T("Las Vegas Becomes a City", "Las Vegas Şehir Oluyor"),
     T("1911: voters choose 168 to 57 to incorporate; Peter Buol becomes the first mayor",
       "1911: seçmenler 57'ye karşı 168 oyla şehir olmayı seçer; Peter Buol ilk belediye başkanı olur"),
     pop=PI(1911, 1918.9), cam=(36.1700, -115.1450, 3.0)),
 seg(1919, 1930.9, 6, RAIL, LV, pop=PI(1919, 1930.9), cam=(36.1700, -115.1480, 4.0)),
 seg(1931, 1931.9, 11, DAM, LV, T("Gambling Is Legal", "Kumar Serbest"),
     T("1931: Nevada legalizes gambling; the Northern Club gets the county's first license",
       "1931: Nevada kumarı yasallaştırır; ilçenin ilk ruhsatını Northern Club alır"),
     pop=PI(1931, 1931.9), cam=(36.1705, -115.1440, 1.8), chapter=T("Dam and Dice", "Baraj ve Zar")),
 seg(1932, 1935.9, 11, DAM, LV, T("Hoover Dam", "Hoover Barajı"),
     T("1931–1935: thousands come to build the dam 30 miles southeast; it is dedicated in 1935",
       "1931–1935: binlerce kişi 50 km güneydoğudaki barajı yapmaya gelir; baraj 1935'te açılır"),
     pop=PI(1932, 1935.9), cam=(36.1200, -115.1000, 24.0)),
 seg(1936, 1940.9, 11, DAM, LV, T("Power from the Dam", "Barajdan Elektrik"),
     T("1937: Las Vegas becomes the first customer for power from Hoover Dam",
       "1937: Las Vegas, Hoover Barajı'nın elektriğini alan ilk müşteri olur"),
     pop=PI(1936, 1940.9), cam=(36.1680, -115.1450, 4.5)),
 seg(1941, 1941.9, 11, DAM, LV, T("El Rancho Vegas", "El Rancho Vegas"),
     T("3 April 1941: El Rancho Vegas opens on the highway south of town — the first Strip resort",
       "3 Nisan 1941: El Rancho Vegas kasabanın güneyindeki yolda açılır — Strip'in ilk oteli"),
     pop=PI(1941, 1941.9), cam=(36.1500, -115.1550, 3.6), chapter=T("The Strip Is Born", "Strip Doğuyor")),
 seg(1942, 1943.9, 11, DAM, LV, T("The Gunnery School", "Nişancılık Okulu"),
     T("1942–1945: the Army's air field north-east of town trains some 55,000 B-17 gunners",
       "1942–1945: kasabanın kuzeydoğusundaki ordu hava alanı yaklaşık 55.000 B-17 nişancısı yetiştirir"),
     pop=PI(1942, 1943.9), cam=(36.2350, -115.0200, 9.0)),
 seg(1944, 1945.9, 11, DAM, LV, T("Henderson", "Henderson"),
     T("1941: work begins on a huge magnesium plant to the south-east; Henderson grows around it",
       "1941: güneydoğuda dev bir magnezyum fabrikasının yapımı başlar; Henderson onun çevresinde büyür"),
     pop=PI(1944, 1945.9), cam=(36.0400, -114.9950, 8.0)),
 seg(1946, 1946.99, 11, STRIPE, LV, T("The Flamingo", "Flamingo"),
     T("26 December 1946: Bugsy Siegel's Flamingo opens; the Golden Nugget opened downtown in August",
       "26 Aralık 1946: Bugsy Siegel'in Flamingo'su açılır; Golden Nugget ağustosta merkezde açılmıştı"),
     pop=PI(1946, 1946.99), cam=(36.1250, -115.1650, 4.5), chapter=T("The Strip", "Strip")),
 seg(1947, 1949.9, 11, STRIPE, LV, T("McCarran Field", "McCarran Havaalanı"),
     T("December 1948: the airfield south of town is renamed McCarran Field",
       "Aralık 1948: kasabanın güneyindeki havaalanının adı McCarran Field olur"),
     pop=PI(1947, 1949.9), cam=(36.1000, -115.1600, 6.5)),
 seg(1950, 1950.9, 11, STRIPE, LV, T("The Desert Inn", "Desert Inn"),
     T("24 April 1950: the Desert Inn opens; about 48,000 people now live in Clark County",
       "24 Nisan 1950: Desert Inn açılır; Clark County'de artık yaklaşık 48.000 kişi yaşar"),
     pop=PI(1950, 1950.9), cam=(36.1300, -115.1640, 3.4)),
 seg(1951, 1951.9, 11, STRIPE, LV, T("The Atomic Years", "Atom Yılları"),
     T("27 January 1951: the first atomic test at the Nevada Test Site, 65 miles away",
       "27 Ocak 1951: 105 km ötedeki Nevada Test Sahası'nda ilk atom denemesi yapılır"),
     pop=PI(1951, 1951.9), cam=(36.1500, -115.1500, 16.0)),
 seg(1952, 1954.9, 11, STRIPE, LV, T("Sahara and Sands", "Sahara ve Sands"),
     T("October and December 1952: the Sahara and the Sands open on the Strip",
       "Ekim ve Aralık 1952: Sahara ile Sands Strip üzerinde açılır"),
     pop=PI(1952, 1954.9), cam=(36.1320, -115.1630, 3.6)),
 seg(1955, 1957.9, 11, STRIPE, LV, T("The Moulin Rouge", "Moulin Rouge"),
     T("24 May 1955: the Moulin Rouge opens on the Westside as an integrated hotel-casino",
       "24 Mayıs 1955: Moulin Rouge, Westside'da herkese açık bir otel-kumarhane olarak açılır"),
     pop=PI(1955, 1957.9), cam=(36.1760, -115.1520, 2.4)),
 seg(1958, 1958.9, 11, STRIPE, LV, T("The Stardust", "Stardust"),
     T("July 1958: the Stardust opens; the Riviera had opened in April 1955",
       "Temmuz 1958: Stardust açılır; Riviera Nisan 1955'te açılmıştı"),
     pop=PI(1958, 1958.9), cam=(36.1340, -115.1630, 3.0)),
 seg(1959, 1959.9, 11, STRIPE, LV, T("Welcome to Fabulous Las Vegas", "Muhteşem Las Vegas'a Hoş Geldiniz"),
     T("1959: the famous sign goes up, the Convention Center opens, Fifth Street becomes Las Vegas Blvd",
       "1959: ünlü tabela dikilir, Kongre Merkezi açılır, Beşinci Sokak Las Vegas Bulvarı olur"),
     pop=PI(1959, 1959.9), cam=(36.1050, -115.1650, 6.0)),
 seg(1960, 1965.9, 11, STRIPE, LV, T("Segregation Ends", "Ayrımcılık Bitiyor"),
     T("March 1960: an agreement made at the Moulin Rouge ends segregation in the casinos",
       "Mart 1960: Moulin Rouge'da yapılan bir anlaşma kumarhanelerdeki ırk ayrımını sona erdirir"),
     pop=PI(1960, 1965.9), cam=(36.1500, -115.1550, 9.0)),
 seg(1966, 1968.9, 11, CORP, LV, T("Caesars Palace", "Caesars Palace"),
     T("5 August 1966: Caesars Palace opens; that November Howard Hughes moves to Las Vegas",
       "5 Ağustos 1966: Caesars Palace açılır; o kasımda Howard Hughes Las Vegas'a taşınır"),
     pop=PI(1966, 1968.9), cam=(36.1180, -115.1720, 3.0), chapter=T("Corporate Vegas", "Şirketler Dönemi")),
 seg(1969, 1972.9, 11, CORP, LV, T("The International", "International"),
     T("2 July 1969: the International opens with 1,512 rooms; in 1971 the Plaza replaces the depot",
       "2 Temmuz 1969: International 1.512 odayla açılır; 1971'de Plaza eski garın yerini alır"),
     pop=PI(1969, 1972.9), cam=(36.1450, -115.1520, 5.0)),
 seg(1973, 1979.9, 11, CORP, LV, T("MGM Grand", "MGM Grand"),
     T("4 December 1973: the first MGM Grand opens with 2,100 rooms on 26 floors",
       "4 Aralık 1973: ilk MGM Grand 26 katta 2.100 odayla açılır"),
     pop=PI(1973, 1979.9), cam=(36.1150, -115.1690, 3.4)),
 seg(1980, 1988.9, 11, CORP, LV, T("Half a Million", "Yarım Milyon"),
     T("1980: 463,087 people live in Clark County; in November a fire at the MGM Grand kills 85",
       "1980: Clark County'de 463.087 kişi yaşar; kasımda MGM Grand'daki yangında 85 kişi ölür"),
     pop=PI(1980, 1988.9), cam=(36.1400, -115.1500, 22.0)),
 seg(1989, 1989.99, 11, MEGA, LV, T("The Mirage", "Mirage"),
     T("22 November 1989: the Mirage opens with 3,044 rooms and a volcano out front",
       "22 Kasım 1989: Mirage 3.044 odası ve önündeki yanardağıyla açılır"),
     pop=PI(1989, 1989.99), cam=(36.1200, -115.1720, 2.8), chapter=T("Megaresorts", "Dev Oteller")),
 seg(1990, 1992.9, 11, MEGA, LV, T("Summerlin", "Summerlin"),
     T("1990: Excalibur opens on the Strip, and the first homes of Summerlin rise in the west",
       "1990: Strip'te Excalibur açılır, batıda Summerlin'in ilk evleri yükselir"),
     pop=PI(1990, 1992.9), cam=(36.1500, -115.2400, 20.0)),
 seg(1993, 1994.9, 11, MEGA, LV, T("Luxor and MGM Grand", "Luxor ve MGM Grand"),
     T("1993: the Luxor pyramid opens in October, the new MGM Grand with 5,000+ rooms in December",
       "1993: Luxor piramidi ekimde, 5.000'i aşkın odalı yeni MGM Grand aralıkta açılır"),
     pop=PI(1993, 1994.9), cam=(36.0990, -115.1730, 2.8)),
 seg(1995, 1995.99, 11, MEGA, LV, T("Fremont Street Experience", "Fremont Street Experience"),
     T("14 December 1995: a 90-foot canopy of lights opens over four blocks of Fremont Street",
       "14 Aralık 1995: Fremont Caddesi'nin dört bloğu üzerinde 27 m yükseklikte ışıklı tavan açılır"),
     pop=PI(1995, 1995.99), cam=(36.1705, -115.1430, 1.6)),
 seg(1996, 1997.9, 11, MEGA, LV, T("The Stratosphere", "Stratosphere"),
     T("30 April 1996: the 350 m Stratosphere Tower opens; in November the Sands is imploded",
       "30 Nisan 1996: 350 m'lik Stratosphere Kulesi açılır; kasımda Sands yıkılır"),
     pop=PI(1996, 1997.9), cam=(36.1400, -115.1600, 4.5)),
 seg(1998, 1998.99, 11, MEGA, LV, T("Bellagio", "Bellagio"),
     T("15 October 1998: Bellagio opens behind an 8.5-acre lake, at a cost of $1.6 billion",
       "15 Ekim 1998: Bellagio 3,4 hektarlık bir gölün ardında açılır; maliyeti 1,6 milyar dolar"),
     pop=PI(1998, 1998.99), cam=(36.1130, -115.1730, 2.4)),
 seg(1999, 2004.9, 11, MEGA, LV, T("The Venetian", "Venetian"),
     T("4 May 1999: the Venetian opens on the site of the Sands; 1.38 million live here in 2000",
       "4 Mayıs 1999: Venetian, Sands'in yerinde açılır; 2000'de burada 1,38 milyon kişi yaşar"),
     pop=PI(1999, 2004.9), cam=(36.1220, -115.1680, 3.0)),
 seg(2005, 2008.9, 11, MEGA, LV, T("Wynn Las Vegas", "Wynn Las Vegas"),
     T("28 April 2005: Wynn opens on the Desert Inn site; the Stardust is imploded in March 2007",
       "28 Nisan 2005: Wynn, Desert Inn'in yerinde açılır; Stardust Mart 2007'de yıkılır"),
     pop=PI(2005, 2008.9), cam=(36.1300, -115.1650, 3.2)),
 seg(2009, 2015.9, 11, TODAY, LV, T("CityCenter", "CityCenter"),
     T("December 2009: CityCenter opens at a cost of $8.5 billion; the Smith Center follows in 2012",
       "Aralık 2009: CityCenter 8,5 milyar dolara açılır; 2012'de Smith Center onu izler"),
     pop=PI(2009, 2015.9), cam=(36.1080, -115.1740, 2.6), chapter=T("Las Vegas Today", "Bugünün Las Vegas'ı")),
 seg(2016, 2019.9, 11, TODAY, LV, T("A Major-League City", "Büyük Lig Şehri"),
     T("2016: T-Mobile Arena opens; in 2017 the Golden Knights become the first major-league team",
       "2016: T-Mobile Arena açılır; 2017'de Golden Knights şehrin ilk büyük lig takımı olur"),
     pop=PI(2016, 2019.9), cam=(36.1030, -115.1770, 2.4)),
 seg(2020, 2022.9, 11, TODAY, LV, T("Allegiant Stadium", "Allegiant Stadyumu"),
     T("2020: Allegiant Stadium is finished; in 2021 Resorts World opens on the old Stardust site",
       "2020: Allegiant Stadyumu tamamlanır; 2021'de Resorts World eski Stardust arsasında açılır"),
     pop=PI(2020, 2022.9), cam=(36.1000, -115.1780, 4.5)),
 seg(2023, 2023.99, 11, TODAY, LV, T("The Sphere", "Sphere"),
     T("29 September 2023: the Sphere opens, 112 m tall and 157 m wide; Fontainebleau opens in December",
       "29 Eylül 2023: 112 m yüksek, 157 m geniş Sphere açılır; aralıkta Fontainebleau açılır"),
     pop=PI(2023, 2023.99), cam=(36.1250, -115.1600, 3.4)),
 seg(2024, 2026, 16, TODAY, LV, T("Las Vegas Today", "Bugünün Las Vegas'ı"),
     T("From a desert spring to about 2.4 million people in Clark County (2024 estimate)",
       "Çöldeki bir pınardan Clark County'de yaklaşık 2,4 milyon kişiye (2024 tahmini)"),
     pop=[2398871, 2398871], cam=(36.1300, -115.1700, 34.0)),
]

# ------------------------------------------------------------------ geography of growth (≈ reconstructions, research.md)
POSTWAR = [(36.215, -115.215), (36.215, -115.10), (36.190, -115.065), (36.120, -115.065), (36.080, -115.110),
           (36.080, -115.200), (36.140, -115.230)]                       # ≈ 58 sq mi developed in 1973 (USGS)
GROWTH92 = [(36.275, -115.275), (36.275, -115.070), (36.215, -115.060), (36.150, -115.050), (36.080, -115.045),
            (36.020, -115.045), (36.015, -115.130), (36.050, -115.265), (36.150, -115.290)]   # ≈ 170 sq mi in 1992 (USGS)
OUTER = [(36.340, -115.345), (36.335, -115.090), (36.285, -115.040), (36.215, -115.035), (36.120, -115.030),
         (36.060, -114.955), (35.985, -114.960), (35.975, -115.060), (35.985, -115.220), (36.040, -115.320),
         (36.120, -115.355), (36.230, -115.365)]
AIRPORT_POLY = [(36.0960, -115.1690), (36.0960, -115.1330), (36.0640, -115.1330), (36.0640, -115.1690)]
NELLIS_POLY = oval(NELLIS, 2200, 1600)
SPRINGS_POLY = oval(SPRINGS, 550, 420)
UNLV_POLY = oval(UNLV, 500, 400, n=10)
HOLES_COMMON = [L(AIRPORT_POLY), L(NELLIS_POLY), L(SPRINGS_POLY)]


def D(name, style, poly, frm, to, dens, grain, grow, **kw):
    d = {"name": name, "style": style, "poly": L(poly), "from": frm, "to": to, "density": dens, "grain_m": grain,
         "grow_from": list(grow)}
    d.update(kw); return d


districts = [
 D("Nuwuvi camp at the springs (≈)", "celtic", oval(SPRINGS, 260, 180, n=12), 1829, 1830, 0.25, 55, SPRINGS, fade=[1865, 1880, 0.0]),
 D("Las Vegas Rancho (≈)", "celtic", oval(FORT, 180, 140, n=12), 1865, 1882, 0.35, 40, FORT),
 D("McWilliams Townsite (≈)", "victorian", oval(WESTSIDE, 330, 290, n=14), 1904, 1905.3, 0.45, 50, WESTSIDE),
 D("Westside rebuilt (≈)", "victorian", oval(WESTSIDE, 420, 360, n=14), 1906, 1945, 0.45, 60, WESTSIDE),
 D("Clark's Las Vegas Townsite", "victorian", TOWNSITE, 1905.45, 1912, 0.7, 50, uv(0.1, 0.0), grid_deg=GRID),
 D("Early city (≈)", "victorian", CITY_1940, 1912, 1941, 0.45, 70, uv(0.3, -0.2), grid_deg=GRID,
   holes=[L(TOWNSITE), L(oval(WESTSIDE, 420, 360, n=14)), L(oval(FORT, 180, 140, n=12))]),
 D("Huntridge (≈)", "suburb", oval(HUNTRIDGE, 480, 360, n=12), 1941.95, 1946, 0.75, 60, HUNTRIDGE),
 D("Henderson (≈)", "suburb", oval(HENDERSON, 2200, 1600), 1941.7, 1962, 0.45, 110, HENDERSON),
 D("North Las Vegas (≈)", "suburb", oval(NLV, 2600, 2000), 1946, 1975, 0.45, 120, NLV),
 D("Strip resorts (≈)", "modern", STRIP, 1941.25, 1988, 0.30, 150, EL_RANCHO),
 D("Postwar valley (≈)", "suburb", POSTWAR, 1946, 1973, 0.6, 120, uv(0.3, -1.5),
   holes=HOLES_COMMON + [L(TOWNSITE), L(CITY_1940), L(STRIP), L(oval(HUNTRIDGE, 480, 360, n=12)),
                         L(oval(WESTSIDE, 420, 360, n=14)), L(oval(NLV, 2600, 2000)), L(UNLV_POLY)]),
 D("Valley 1973–1992 (≈)", "suburb", GROWTH92, 1974, 1992, 0.6, 150, (36.150, -115.180),
   holes=HOLES_COMMON + [L(POSTWAR), L(STRIP), L(oval(HENDERSON, 2200, 1600))]),
 D("Summerlin and the outer valley (≈)", "suburb", OUTER, 1990, 2015, 0.55, 180, SUMMERLIN,
   holes=HOLES_COMMON + [L(GROWTH92)]),
 D("Megaresort towers (≈)", "highrise", STRIP, 1989, 2023, 0.35, 160, MIRAGE),
 D("Downtown towers (≈)", "highrise", TOWNSITE, 1971, 2020, 0.25, 110, DEPOT),
]


def lm(t, en, tr, at, built, size, removed=None, **kw):
    d = {"type": t, "name": T(en, tr), "at": list(at), "built": built, "size_m": size, "rise_s": kw.pop("rise_s", 5)}
    if removed is not None: d["removed"] = removed
    d.update(kw); return d


landmarks = [
 lm("fort", "Mormon Fort", "Mormon Kalesi", FORT, 1855.5, [46, 46, 6], scale=2.2, colors={"wall": "#b89a74"}),
 lm("station", "Railroad depot", "Demiryolu garı", DEPOT, 1906, [80, 22, 10], removed=1970.5, rot_deg=GRID + 90,
    colors={"wall": "#e6d7bb", "roof": "#a5543a"}),
 lm("box", "Hotel Nevada", "Hotel Nevada", GOLDEN_GATE, 1906.05, [30, 24, 12], rot_deg=GRID, scale=1.3,
    colors={"wall": "#d9c7a3", "roof": "#6e5a44"}),
 lm("box", "Federal courthouse", "Federal adliye", MOB, 1933, [50, 40, 14], rot_deg=GRID, colors={"wall": "#e8e0cf"}),
 lm("box", "El Cortez", "El Cortez", EL_CORTEZ, 1941.85, [50, 40, 14], rot_deg=GRID, colors={"wall": "#dccbb0", "roof": "#a5543a"}),
 lm("box", "Golden Nugget", "Golden Nugget", NUGGET, 1946.66, [60, 40, 16], rot_deg=GRID, colors={"wall": "#e9d38a"}),
 lm("box", "El Rancho Vegas", "El Rancho Vegas", EL_RANCHO, 1941.25, [90, 60, 10], removed=1960.46, scale=1.5,
    colors={"wall": "#efe6d2", "roof": "#8a5a3a"}),
 lm("box", "Las Vegas Army Air Field", "Las Vegas Ordu Hava Alanı", NELLIS, 1941.8, [900, 60, 12], rot_deg=30,
    colors={"wall": "#c9c4b8"}),
 lm("box", "Basic Magnesium plant", "Basic Magnesium fabrikası", (36.045, -114.995), 1941.7, [700, 180, 20],
    colors={"wall": "#a9a29a"}),
 lm("box", "Flamingo", "Flamingo", FLAMINGO, 1946.98, [120, 50, 25], scale=1.4, colors={"wall": "#f3b6c4", "roof": "#e8e3dc"}),
 lm("box", "McCarran Field", "McCarran Havaalanı", AIRPORT, 1948.9, [1400, 70, 10], rot_deg=0, colors={"wall": "#d8d6cf"}),
 lm("box", "Desert Inn", "Desert Inn", DESERT_INN, 1950.3, [110, 50, 20], removed=2001.8, scale=1.4, colors={"wall": "#e9dfc9"}),
 lm("box", "Sahara", "Sahara", SAHARA, 1952.77, [110, 60, 24], scale=1.4, colors={"wall": "#efe2c4"}),
 lm("box", "Sands", "Sands", SANDS, 1952.95, [100, 60, 20], removed=1996.9, scale=1.4, colors={"wall": "#f0ead9"}),
 lm("skyscraper", "Riviera", "Riviera", RIVIERA, 1955.3, [50, 40, 40], removed=2016.5, colors={"wall": "#e9e4d8"}),
 lm("box", "Moulin Rouge", "Moulin Rouge", MOULIN, 1955.4, [70, 40, 12], removed=2017.8, colors={"wall": "#e7c9b5", "roof": "#9c3b3b"}),
 lm("box", "Stardust", "Stardust", STARDUST, 1958.5, [140, 60, 30], removed=2007.2, scale=1.3, colors={"wall": "#d8dde8"}),
 lm("dome_arena", "Convention Center", "Kongre Merkezi", LVCC, 1959.28, [160, 140, 18], colors={"wall": "#d9dde0", "roof": "#e6e9eb"}),
 lm("box", "Welcome sign", "Hoş geldiniz tabelası", SIGN, 1959.4, [10, 2, 8], scale=3.0, colors={"wall": "#f2e6a6", "roof": "#d94b4b"}),
 lm("box", "UNLV", "UNLV", UNLV, 1957.7, [300, 200, 12], colors={"wall": "#d8c7b0"}),
 lm("skyscraper", "Caesars Palace", "Caesars Palace", CAESARS, 1966.6, [90, 35, 60], rot_deg=60, colors={"wall": "#eeeae0"}),
 lm("skyscraper", "International", "International", INTERNATIONAL, 1969.5, [80, 60, 114], rot_deg=0, colors={"wall": "#f0ede6"}),
 lm("skyscraper", "Plaza", "Plaza", DEPOT, 1971.5, [90, 35, 90], rot_deg=GRID + 90, colors={"wall": "#e8e2d6"}),
 lm("skyscraper", "MGM Grand (1973)", "MGM Grand (1973)", MGM73, 1973.92, [110, 40, 85], rot_deg=90, colors={"wall": "#e6e2d6"}),
 lm("skyscraper", "Mirage", "Mirage", MIRAGE, 1989.9, [130, 40, 95], rot_deg=30, colors={"wall": "#d9b765"}),
 lm("castle", "Excalibur", "Excalibur", EXCALIBUR, 1990.46, [160, 120, 80], colors={"wall": "#f0ece2", "roof": "#c0392b"}),
 lm("spire_tower", "Luxor", "Luxor", LUXOR, 1993.79, [180, 180, 109], colors={"wall": "#2b2f36"}),
 lm("skyscraper", "MGM Grand", "MGM Grand", MGM93, 1993.96, [150, 50, 90], rot_deg=45, colors={"wall": "#5fa37a"}),
 lm("tower", "Stratosphere", "Stratosphere", STRAT, 1996.33, [30, 30, 350], rise_s=8, colors={"wall": "#e9e9e6"}),
 lm("skyscraper", "Bellagio", "Bellagio", BELLAGIO, 1998.79, [160, 40, 155], rot_deg=-30, colors={"wall": "#efe3cf"}),
 lm("skyscraper", "Venetian", "Venetian", SANDS, 1999.34, [140, 40, 145], rot_deg=60, colors={"wall": "#efe2c8"}),
 lm("skyscraper", "Wynn", "Wynn", WYNN, 2005.32, [130, 40, 187], rot_deg=-20, colors={"wall": "#c9a25e"}),
 lm("skyscraper", "Aria (CityCenter)", "Aria (CityCenter)", CITYCENTER, 2009.92, [120, 45, 183], rot_deg=30, colors={"wall": "#9fb3c4"}),
 lm("box", "Smith Center", "Smith Center", SMITH, 2012.19, [90, 70, 30], colors={"wall": "#e9e1cf"}),
 lm("dome_arena", "T-Mobile Arena", "T-Mobile Arena", TMOBILE, 2016.26, [180, 150, 35], colors={"wall": "#c9ced4"}),
 lm("stadium", "Allegiant Stadium", "Allegiant Stadyumu", ALLEGIANT, 2020.58, [300, 260, 60], rise_s=6, colors={"wall": "#1f2227"}),
 lm("skyscraper", "Resorts World", "Resorts World", STARDUST, 2021.5, [130, 45, 180], rot_deg=60, colors={"wall": "#c23b3b"}),
 lm("dome_arena", "Sphere", "Sphere", SPHERE, 2023.74, [157, 157, 112], rise_s=6, colors={"wall": "#3c5a8c", "roof": "#4f79b8"}),
 lm("skyscraper", "Fontainebleau", "Fontainebleau", FONTAINEBLEAU, 2023.95, [70, 45, 225], rot_deg=-30, colors={"wall": "#5d7d95"}),
]

roads = [
 {"name": "San Pedro, Los Angeles & Salt Lake Railroad (≈)", "path": L(TRACKS), "from": 1905.0, "kind": "rail", "width_m": 12},
 {"name": "Los Angeles Highway / Highway 91 → Las Vegas Boulevard (≈)", "path": L(STRIP_RD), "from": 1925, "kind": "avenue", "width_m": 28},
 {"name": "Fremont Street", "path": L([uv(-0.02, 0.0), uv(0.75, 0.0), uv(2.2, 0.0)]), "from": 1905.4, "kind": "road", "width_m": 18},
]


def lab(en, tr, at, frm=None, to=None, kind="place", now=None, lift=None):
    d = {"text": T(en, tr), "at": list(at), "kind": kind}
    if frm is not None: d["from"] = frm
    if to is not None: d["to"] = to
    if now: d["now"] = T(*now)
    if lift: d["lift_m"] = lift
    return d


labels = [
 lab("LAS VEGAS VALLEY", "LAS VEGAS VADİSİ", (36.200, -115.250), kind="region", to=1854.9),
 lab("Las Vegas Springs", "Las Vegas Pınarları", SPRINGS, 1829, 1854.9, now=("Springs Preserve", "Springs Preserve")),
 lab("Mormon Fort", "Mormon Kalesi", FORT, 1855, 1864.9, now=("Old Mormon Fort State Park", "Old Mormon Fort Eyalet Parkı"), lift=15),
 lab("Las Vegas Rancho", "Las Vegas Çiftliği", FORT, 1865, 1903.9, lift=15),
 lab("Las Vegas Springs", "Las Vegas Pınarları", SPRINGS, 1902, 1903.9),
 lab("McWilliams Townsite", "McWilliams Kasabası", WESTSIDE, 1904, 1905.99, now=("Historic Westside", "Tarihi Westside")),
 lab("Clark's Townsite", "Clark Kasabası", uv(0.3, -0.35), 1905.37, 1905.65),
 lab("Railroad depot", "Demiryolu garı", DEPOT, 1906, 1908.9, now=("Plaza Hotel", "Plaza Oteli"), lift=20),
 lab("Hotel Nevada", "Hotel Nevada", GOLDEN_GATE, 1906, 1908.9, now=("Golden Gate", "Golden Gate"), lift=20),
 lab("Block 16", "16. Blok", uv(0.175, 0.22), 1909, 1910.9, now=("Binion's parking garage", "Binion's otoparkı"), lift=15),
 lab("Fremont Street", "Fremont Caddesi", uv(0.35, 0.0), 1911, 1918.9, lift=15),
 lab("Northern Club", "Northern Club", uv(0.12, 0.0), 1931, 1931.9, lift=15),
 lab("Los Angeles Highway", "Los Angeles Yolu", (36.128, -115.1690), 1936, 1941.9, now=("Las Vegas Blvd — the Strip", "Las Vegas Bulvarı — Strip")),
 lab("El Rancho Vegas", "El Rancho Vegas", EL_RANCHO, 1941, 1941.9, lift=30),
 lab("Las Vegas Army Air Field", "Las Vegas Ordu Hava Alanı", NELLIS, 1942, 1943.9, now=("Nellis Air Force Base", "Nellis Hava Üssü")),
 lab("Huntridge", "Huntridge", HUNTRIDGE, 1942, 1943.9),
 lab("Henderson", "Henderson", HENDERSON, 1944, 1945.9),
 lab("Flamingo", "Flamingo", FLAMINGO, 1946, 1946.99, lift=40),
 lab("Golden Nugget", "Golden Nugget", NUGGET, 1946, 1946.99, lift=25),
 lab("McCarran Field", "McCarran Havaalanı", AIRPORT, 1947, 1949.9, now=("Harry Reid International", "Harry Reid Havalimanı")),
 lab("North Las Vegas", "North Las Vegas", NLV, 1947, 1949.9),
 lab("Desert Inn", "Desert Inn", DESERT_INN, 1950, 1950.9, lift=30),
 lab("Sahara", "Sahara", SAHARA, 1952, 1954.9, lift=35),
 lab("Sands", "Sands", SANDS, 1952, 1954.9, now=("The Venetian", "Venetian"), lift=30),
 lab("Moulin Rouge", "Moulin Rouge", MOULIN, 1955, 1957.9, lift=25),
 lab("Westside", "Westside", (36.1810, -115.1570), 1955, 1957.9),
 lab("Stardust", "Stardust", STARDUST, 1958, 1958.9, now=("Resorts World", "Resorts World"), lift=40),
 lab("Riviera", "Riviera", RIVIERA, 1958, 1958.9, lift=60),
 lab("Welcome sign", "Hoş geldiniz tabelası", SIGN, 1959, 1959.9, lift=30),
 lab("Convention Center", "Kongre Merkezi", LVCC, 1959, 1959.9, lift=30),
 lab("Moulin Rouge", "Moulin Rouge", MOULIN, 1960, 1965.9, lift=25),
 lab("Caesars Palace", "Caesars Palace", CAESARS, 1966, 1968.9, lift=80),
 lab("International", "International", INTERNATIONAL, 1969, 1972.9, lift=140),
 lab("Plaza", "Plaza", DEPOT, 1971.5, 1972.9, lift=110),
 lab("MGM Grand", "MGM Grand", MGM73, 1973, 1979.9, lift=110),
 lab("Mirage", "Mirage", MIRAGE, 1989, 1989.99, lift=120),
 lab("Summerlin", "Summerlin", SUMMERLIN, 1990, 1992.9),
 lab("Excalibur", "Excalibur", EXCALIBUR, 1990, 1992.9),
 lab("Luxor", "Luxor", LUXOR, 1993, 1994.9, lift=130),
 lab("MGM Grand", "MGM Grand", MGM93, 1993, 1994.9, lift=110),
 lab("Fremont Street", "Fremont Caddesi", uv(0.25, 0.0), 1995, 1995.99, lift=40),
 lab("Federal courthouse", "Federal adliye", MOB, 1995, 1995.99, now=("The Mob Museum", "Mafya Müzesi"), lift=25),
 lab("Stratosphere", "Stratosphere", STRAT, 1996, 1997.9, lift=380),
 lab("Bellagio", "Bellagio", BELLAGIO, 1998, 1998.99, lift=180),
 lab("Venetian", "Venetian", SANDS, 1999, 2004.9, lift=170),
 lab("Wynn", "Wynn", WYNN, 2005, 2008.9, lift=210),
 lab("CityCenter", "CityCenter", CITYCENTER, 2009, 2015.9, lift=210),
 lab("T-Mobile Arena", "T-Mobile Arena", TMOBILE, 2016, 2019.9, lift=50),
 lab("Allegiant Stadium", "Allegiant Stadyumu", ALLEGIANT, 2020, 2022.9, lift=80),
 lab("Resorts World", "Resorts World", STARDUST, 2020, 2022.9, lift=200),
 lab("Sphere", "Sphere", SPHERE, 2023, 2023.99, lift=130),
 lab("Fontainebleau", "Fontainebleau", FONTAINEBLEAU, 2023, 2023.99, lift=250),
 lab("Downtown", "Downtown", uv(0.3, -0.2), 2024),
 lab("The Strip", "Strip", (36.1150, -115.1720), 2024),
 lab("Historic Westside", "Tarihi Westside", WESTSIDE, 2024),
 lab("Huntridge", "Huntridge", HUNTRIDGE, 2024),
 lab("North Las Vegas", "North Las Vegas", NLV, 2024),
 lab("Henderson", "Henderson", HENDERSON, 2024),
 lab("Summerlin", "Summerlin", SUMMERLIN, 2024),
 lab("Paradise", "Paradise", PARADISE, 2024),
 lab("Spring Valley", "Spring Valley", SPRING_VALLEY, 2024),
 lab("Enterprise", "Enterprise", ENTERPRISE, 2024),
]

YEARS = 2026 - 1829
city = {
 "slug": "las-vegas", "seed": 1905, "long_ok": True,
 "name": T("Las Vegas", "Las Vegas"),
 "intro": T(f"{YEARS} Years in 9 Minutes", f"9 Dakikada {YEARS} Yıl"), "intro_seconds": 3,
 "cold_open": {"seconds": 7, "hold": 4.5, "kicker": T(f"{YEARS} years · from a desert spring to the Strip",
                                                       f"{YEARS} yıl · çöldeki bir pınardan Strip'e"),
               "camera": {"center": [36.1300, -115.1650], "dist_km": 14.0}},
 "people_notes": True,
 "closing_question": T("When did your family's story in Las Vegas begin?", "Ailenizin Las Vegas hikâyesi hangi yıl başladı?"),
 "music": {"style": "eras"},
 "geo": {"bbox": [35.88, -115.50, 36.42, -114.92], "cell_m": 120, "core_bbox": [36.07, -115.21, 36.20, -115.12],
         "core_cell_m": 30, "lakes_from": 1998, "rivers_keep": ["Colorado River"]},
 "view": {"azimuth_deg": 90, "pitch_deg": 46, "fov": 34},
 "render": {"vertical_exaggeration": 0.4, "ground": "desert", "hi_m": [850, 1500], "trees": 0.07},
 "segments": S,
 "districts": districts,
 "roads": roads, "landmarks": landmarks,
 "fires": [{"year": 1905.68, "poly": L(FIRE_1905), "duration_s": 6, "plumes": 5}],
 "smoke": [{"at": list(SANDS), "from": 1996.9, "to": 1997.1, "scale": 1.2},
           {"at": list(STARDUST), "from": 2007.2, "to": 2007.4, "scale": 1.2},
           {"at": list(EL_RANCHO), "from": 1960.46, "to": 1960.6, "scale": 0.8}],
 "open_spaces": [
  {"name": "Springs Preserve (≈)", "poly": L(SPRINGS_POLY)},
  {"name": "Airport (≈)", "poly": L(AIRPORT_POLY)},
  {"name": "Nellis Air Force Base (≈)", "poly": L(NELLIS_POLY)},
  {"name": "UNLV campus (≈)", "poly": L(UNLV_POLY)},
 ],
 "labels": labels,
 "youtube": {
  "title": T("How a Desert Spring Became Las Vegas (3D Timelapse)", "Çöldeki Bir Pınar Nasıl Las Vegas Oldu? (3D Timelapse)"),
  "description": T(
   "In 1829 traders on the Old Spanish Trail named the springs and meadows of a desert valley Las Vegas — 'the meadows'. "
   "Watch the Mormon fort of 1855 become a ranch, Helen Stewart sell it to the railroad, and the land auction of 15 May 1905 "
   "found the town. Then Block 16, legal gambling in 1931, Hoover Dam, El Rancho Vegas and the Flamingo; the atomic years, the "
   "Sahara, the Sands and the Moulin Rouge; Caesars Palace, the International and the MGM Grand; the Mirage, the Luxor pyramid, "
   "the Fremont Street canopy, the Stratosphere, Bellagio and the Venetian; CityCenter, Allegiant Stadium and the Sphere — up to "
   "about 2.4 million people in Clark County today, with the year and the population on screen.",
   "1829'da Eski İspanyol Yolu'ndaki tüccarlar bir çöl vadisindeki pınarlara ve çayırlara Las Vegas — 'çayırlar' — adını verdi. "
   "1855 Mormon kalesinin çiftliğe dönüşmesini, Helen Stewart'ın onu demiryoluna satmasını ve 15 Mayıs 1905 arsa müzayedesiyle "
   "kasabanın kuruluşunu izleyin. Ardından 16. Blok, 1931'de yasallaşan kumar, Hoover Barajı, El Rancho Vegas ve Flamingo; atom "
   "yılları, Sahara, Sands ve Moulin Rouge; Caesars Palace, International ve MGM Grand; Mirage, Luxor piramidi, Fremont Caddesi'nin "
   "ışıklı tavanı, Stratosphere, Bellagio ve Venetian; CityCenter, Allegiant Stadyumu ve Sphere — bugün Clark County'de yaşayan "
   "yaklaşık 2,4 milyon kişiye kadar; yıl ve nüfus ekranda."),
  "tags": ["las vegas history", "history of las vegas", "las vegas strip history", "3d timelapse", "city evolution",
           "how las vegas grew", "las vegas timelapse", "old las vegas", "fremont street", "hoover dam", "sin city",
           "urban history"],
  "hashtags": ["#LasVegas", "#History", "#Timelapse"],
  "playlist": T("Cities of North America", "Kuzey Amerika Şehirleri"),
  "playlist_desc": T("North American cities rebuilt in 3D, from the first house to the skyline.", "Kuzey Amerika şehirleri 3D olarak, ilk evden siluete."),
  "thumb": {"line1": T("Las Vegas", "Las Vegas"), "line2": T("1829 → TODAY", "1829 → BUGÜN"),
            "line3": T("From a desert spring to the Strip", "Çöldeki bir pınardan Strip'e"),
            "extra": "&pitch=34&az=90&cam=36.1350,-115.1600,5.5", "style": "v3", "before_year": 1906,
            "hook": T("From a desert spring", "Çöldeki bir pınardan")},
 },
 "sources": [],
}
total = sum(s_["seconds"] for s_ in S) + city["cold_open"]["seconds"]
mins = round(total / 60)
city["intro"] = T(f"{YEARS} Years in {mins} Minutes", f"{mins} Dakikada {YEARS} Yıl")
city["sources"] = json.load(open(os.path.join(HERE, "_sources.json")))
json.dump(city, open(os.path.join(HERE, "city.json"), "w"), ensure_ascii=False, indent=1)
print("segments", len(S), "duration", total, "s =", f"{int(total) // 60}:{int(total) % 60:02d}", "grid_deg", GRID)
