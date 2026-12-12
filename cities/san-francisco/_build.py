"""Builds cities/san-francisco/city.json. Every date/figure is from research.md (sources listed there).
Run: python3 cities/san-francisco/_build.py
Footprints of growth are simplified reconstructions (marked ≈); landmark points are coordinates from the opened pages
where research.md says so, otherwise ≈ placements next to a sourced point.
Landfill (Yerba Buena Cove, Mission Bay, Marina) is drawn as timed_water fills clipped to the modern land in geo.json;
without geo.json (first preview) the fills are left out."""
import json, math, os

T = lambda en, tr: {"en": en, "tr": tr}
HERE = os.path.dirname(os.path.abspath(__file__))
LAT0 = 37.78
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
PRESIDIO = (37.7981, -122.4658)       # PRE
MISSION = (37.76439, -122.42703)      # MSF
PLAZA = (37.7947, -122.4053)          # PSQ (Portsmouth Square)
FERRY = (37.7955, -122.3937)          # FB
MARINA = (37.8030, -122.4360)         # MAR
TRANSAM = (37.7952, -122.4028)        # TAP
GGB_C = (37.8197, -122.4786)          # GGB centre
GGPARK = (37.7697, -122.4769)         # GGP
COVE = (37.79306, -122.39611)         # YBC
# ≈ placements (research.md)
PETLENUC = (37.8035, -122.4600)       # ≈ Crissy Field shore
CHUTCHUI = (37.7625, -122.4180)       # ≈ Mission Creek, Mission district
SITLINTAC = (37.7690, -122.4040)      # ≈ edge of Mission Bay
TUBSINTHE = (37.7150, -122.3880)      # ≈ Candlestick Point
AMUCTAC = (37.7165, -122.4060)        # ≈ Visitacion Valley
CASTILLO = (37.8104, -122.4770)       # ≈ point at the south end of the Golden Gate
NIANTIC = (37.7950, -122.4010)        # ≈ Clay & Sansome (NPS-SHIP)
CITYHALL = (37.7793, -122.4193)       # ≈ Civic Center
COIT = (37.8024, -122.4058)           # ≈ top of Telegraph Hill
ALCATRAZ = (37.8267, -122.4230)       # ≈ island centre
SALESFORCE = (37.7898, -122.3968)     # ≈ 415 Mission St
PFA = (37.8029, -122.4484)            # ≈ Palace of Fine Arts, west end of the Marina
RICHMOND = (37.7800, -122.4830)       # ≈ north of the park (OUT)
SUNSET = (37.7530, -122.4920)         # ≈ south of the park (OUT)
FIDI = (37.7930, -122.3990)           # ≈ over the filled cove
MISSIONBAY = (37.7710, -122.3920)     # ≈ UCSF Mission Bay
CHINATOWN = (37.7950, -122.4070)      # ≈ around Portsmouth Square
MISSIONDIST = (37.7600, -122.4150)    # ≈ around Mission Creek / Mission St
EMBARC = (37.7990, -122.3975)         # ≈ the waterfront north of the Ferry Building


# ------------------------------------------------------------------ timeline
def seg(frm, to, sec, era, city, title=None, sub=None, pop=None, cam=None, chapter=None):
    d = {"from": frm, "to": to, "seconds": sec, "era": era, "city_name": city}
    if title: d["title"] = title; d["sub"] = sub
    if pop is not None: d["population"] = pop
    if cam: d["camera"] = {"center": [cam[0], cam[1]], "dist_km": cam[2]}
    if chapter: d["chapter"] = chapter
    return d


YELE = T("Yelamu Land", "Yelamu Toprakları"); SPA = T("Spanish California", "İspanyol Kaliforniyası")
MEX = T("Mexican California", "Meksika Kaliforniyası"); GOLD = T("Gold Rush", "Altına Hücum")
VIC = T("Victorian City", "Viktorya Dönemi Şehri"); QUAKE = T("Earthquake and Rebirth", "Deprem ve Yeniden Doğuş")
MOD = T("20th Century", "20. Yüzyıl"); TODAY = T("Today", "Bugün")
YEL = T("Yelamu", "Yelamu"); SFA = T("San Francisco de Asís", "San Francisco de Asís")
YB = T("Yerba Buena", "Yerba Buena"); SF = T("San Francisco", "San Francisco")

# sourced anchors (year, people) — research.md; log-interpolated between them. 1760–1776 Yelamu midpoint, 1776–1834
# Presidio midpoint (held), 1834 → Jan 1848 interpolated.
ANCH = [(1760, 230), (1776.4, 230), (1776.5, 300), (1834, 300), (1848.0, 1000), (1849.95, 25000), (1850, 34000),
        (1860, 56802), (1870, 149473), (1880, 233959), (1890, 298997), (1900, 342782), (1906, 400000), (1910, 416912),
        (1920, 506676), (1930, 634394), (1940, 634536), (1950, 775357), (1960, 740316), (1970, 715674), (1980, 678974),
        (1990, 723959), (2000, 776733), (2010, 805235), (2020, 873965), (2025, 844394), (2026, 845658)]


def P(y):
    for (y0, p0), (y1, p1) in zip(ANCH, ANCH[1:]):
        if y0 <= y <= y1:
            u = (y - y0) / (y1 - y0) if y1 > y0 else 0
            v = math.exp(math.log(p0) + (math.log(p1) - math.log(p0)) * u)
            return int(round(v, -1 if v < 10000 else (-2 if v < 100000 else -3))) if v >= 100 else int(round(v))
    raise ValueError(y)


PI = lambda a, b: [P(a), P(b)]
S = [
 seg(1760, 1768.9, 12, YELE, YEL, T("Land of the Yelamu", "Yelamuların Toprağı"),
     T("160 to 300 Yelamu Ohlone people live here in small villages by the bay and the creeks",
       "160 ila 300 Yelamu Ohlone, koy ve dere kıyısındaki küçük köylerde yaşar"),
     pop=230, cam=(37.7600, -122.4300, 15.0), chapter=T("The Yelamu", "Yelamular")),
 seg(1769, 1776.4, 12, YELE, YEL, T("The Bay Is Sighted", "Koy Görülüyor"),
     T("2 November 1769: Portolá's Spanish expedition is the first recorded European group to see it",
       "2 Kasım 1769: Portolá'nın İspanyol seferi koyu gören ilk kayıtlı Avrupalı grup olur"),
     pop=230, cam=(37.7800, -122.4400, 13.0)),
 seg(1776.45, 1776.9, 13.5, SPA, SFA, T("The Presidio", "Presidio"),
     T("June 1776: Anza's 193 colonists and soldiers arrive; the Presidio is founded on 17 September",
       "Haziran 1776: Anza'nın 193 yerleşimci ve askeri gelir; Presidio 17 Eylül'de kurulur"),
     pop=300, cam=(37.7960, -122.4600, 4.0), chapter=T("Spanish San Francisco", "İspanyol San Francisco")),
 seg(1777, 1790.9, 13.5, SPA, SFA, T("Mission Dolores", "Dolores Misyonu"),
     T("1776: friars found a mission by a lagoon Anza had named for Our Lady of Sorrows, Dolores",
       "1776: rahipler, Anza'nın Acılar Meryemi (Dolores) adını verdiği gölün yanında bir misyon kurar"),
     pop=300, cam=(37.7660, -122.4250, 3.6)),
 seg(1791, 1793.9, 13.5, SPA, SFA, T("The Adobe Church", "Kerpiç Kilise"),
     T("1791: the mission's adobe church is finished, today the oldest intact building in the city",
       "1791: misyonun kerpiç kilisesi tamamlanır; bugün şehrin ayakta kalan en eski yapısı"),
     pop=300, cam=(37.7645, -122.4270, 2.6)),
 seg(1794, 1820.9, 13.5, SPA, SFA, T("Guns at the Golden Gate", "Golden Gate'te Toplar"),
     T("1794: Spain builds the Castillo de San Joaquín; six of its guns are still at the Presidio today",
       "1794: İspanya Castillo de San Joaquín'i kurar; altı topu bugün hâlâ Presidio'da"),
     pop=300, cam=(37.8040, -122.4700, 3.8)),
 seg(1821, 1832.9, 7, MEX, SFA, pop=300, cam=(37.7850, -122.4450, 9.0)),
 seg(1833, 1834.9, 13.5, MEX, SFA, T("The Mission Closes", "Misyon Kapanıyor"),
     T("1833: secularization begins closing Mission Dolores, and its lands open to settlers",
       "1833: laikleştirme Dolores Misyonu'nu kapatmaya başlar; toprakları yerleşimcilere açılır"),
     pop=PI(1833, 1834.9), cam=(37.7680, -122.4230, 4.0), chapter=T("Mexican Yerba Buena", "Meksikalı Yerba Buena")),
 seg(1835, 1838.9, 13.5, MEX, YB, T("Yerba Buena", "Yerba Buena"),
     T("1835: William Richardson builds a homestead by the cove, and a plaza is set aside",
       "1835: William Richardson koyun kıyısına bir çiftlik evi kurar ve bir meydan ayrılır"),
     pop=PI(1835, 1838.9), cam=(37.7950, -122.4040, 2.6)),
 seg(1839, 1845.9, 13.5, MEX, YB, T("A Street Grid", "Bir Sokak Izgarası"),
     T("1839: Jean Vioget's survey lays out a grid of streets around the plaza above the cove",
       "1839: Jean Vioget'nin ölçümü, koya bakan meydanın çevresine bir sokak ızgarası çizer"),
     pop=PI(1839, 1845.9), cam=(37.7945, -122.4050, 2.4)),
 seg(1846, 1846.9, 13.5, MEX, YB, T("The Flag on the Plaza", "Meydandaki Bayrak"),
     T("9 July 1846: Captain Montgomery of the USS Portsmouth raises the US flag on the plaza",
       "9 Temmuz 1846: USS Portsmouth'un kaptanı Montgomery meydana ABD bayrağını çeker"),
     pop=PI(1846, 1846.9), cam=(37.7948, -122.4050, 2.2), chapter=T("Gold Rush City", "Altına Hücum Şehri")),
 seg(1847, 1847.95, 13.5, GOLD, SF, T("A New Name", "Yeni Bir İsim"),
     T("30 January 1847: Yerba Buena takes the name of the bay and becomes San Francisco",
       "30 Ocak 1847: Yerba Buena koyun adını alır ve San Francisco olur"),
     pop=PI(1847, 1847.95), cam=(37.7945, -122.4040, 2.8)),
 seg(1848, 1849.9, 13.5, GOLD, SF, T("Gold!", "Altın!"),
     T("January 1848 to December 1849: gold brings the population from 1,000 to 25,000",
       "Ocak 1848 – Aralık 1849: altın nüfusu 1.000'den 25.000'e çıkarır"),
     pop=[1000, 25000], cam=(37.7930, -122.4020, 3.6)),
 seg(1850, 1850.95, 13.5, GOLD, SF, T("A Cove Full of Ships", "Gemilerle Dolu Koy"),
     T("15 April 1850: San Francisco becomes a city; crews desert hundreds of ships in the cove",
       "15 Nisan 1850: San Francisco şehir olur; mürettebat koydaki yüzlerce gemiyi terk eder"),
     pop=PI(1850, 1850.95), cam=(37.7930, -122.3990, 3.0)),
 seg(1851, 1851.9, 13.5, GOLD, SF, T("The Great Fire of 1851", "1851 Büyük Yangını"),
     T("3–4 May 1851: the Great Fire burns much of the waterfront",
       "3–4 Mayıs 1851: Büyük Yangın liman kıyısının büyük kısmını yakar"),
     pop=PI(1851, 1851.9), cam=(37.7940, -122.4010, 2.8)),
 seg(1852, 1859.9, 13.5, GOLD, SF, T("Filling the Cove", "Koy Dolduruluyor"),
     T("By 1860 Yerba Buena Cove is filled in, with ships buried under it; downtown rises on top",
       "1860'a kadar Yerba Buena Koyu doldurulur, gemiler altında kalır; şehir merkezi üstünde yükselir"),
     pop=PI(1852, 1859.9), cam=(37.7920, -122.3990, 3.2)),
 seg(1860, 1866.9, 13.5, VIC, SF, T("The Silver Boom", "Gümüş Patlaması"),
     T("After the 1859 Comstock silver strike, the city grows to 149,473 people by 1870",
       "1859 Comstock gümüş keşfinden sonra şehir 1870'e kadar 149.473 kişiye ulaşır"),
     pop=PI(1860, 1866.9), cam=(37.7880, -122.4100, 6.0), chapter=T("The Victorian City", "Viktorya Dönemi Şehri")),
 seg(1867, 1869.9, 13.5, VIC, SF, T("Closing Mission Bay", "Mission Koyu Kapanıyor"),
     T("By 1867 a causeway encloses two-thirds of Mission Bay; filling it takes decades",
       "1867'ye kadar bir set Mission Koyu'nun üçte ikisini kapatır; doldurulması onlarca yıl sürer"),
     pop=PI(1867, 1869.9), cam=(37.7750, -122.3950, 4.2)),
 seg(1870, 1872.9, 13.5, VIC, SF, T("Golden Gate Park", "Golden Gate Parkı"),
     T("4 April 1870: the state backs a park of 1,017 acres on the sand dunes of the Outside Lands",
       "4 Nisan 1870: eyalet, Dış Topraklar'ın kum tepelerinde 1.017 akrelik bir parkı onaylar"),
     pop=PI(1870, 1872.9), cam=(37.7700, -122.4700, 8.0)),
 seg(1873, 1879.9, 13.5, VIC, SF, T("The First Cable Car", "İlk Kablolu Tramvay"),
     T("2 August 1873: Andrew Hallidie's cable car makes its first run up Clay Street",
       "2 Ağustos 1873: Andrew Hallidie'nin kablolu tramvayı Clay Sokağı'nda ilk seferini yapar"),
     pop=PI(1873, 1879.9), cam=(37.7940, -122.4100, 3.0)),
 seg(1880, 1897.9, 9, VIC, SF, pop=PI(1880, 1897.9), cam=(37.7750, -122.4300, 9.0)),
 seg(1898, 1905.9, 13.5, VIC, SF, T("The Ferry Building", "Ferry Building"),
     T("13 July 1898: the Ferry Building opens on the waterfront, its clock tower 245 feet tall",
       "13 Temmuz 1898: Ferry Building rıhtımda açılır; saat kulesi 75 metre yüksekliğinde"),
     pop=PI(1898, 1905.9), cam=(37.7945, -122.3960, 3.0)),
 seg(1906, 1906.6, 14, QUAKE, SF, T("The Earthquake of 1906", "1906 Depremi"),
     T("18 April 1906: an earthquake and three days of fire destroy about 80% of the city",
       "18 Nisan 1906: bir deprem ve üç gün süren yangın şehrin yaklaşık %80'ini yok eder"),
     pop=400000, cam=(37.7850, -122.4100, 7.0), chapter=T("1906 and After", "1906 ve Sonrası")),
 seg(1906.65, 1911.9, 13.5, QUAKE, SF, T("From the Ashes", "Küllerinden"),
     T("More than 3,000 people died and 225,000 were left homeless; 28,000 buildings were lost",
       "3.000'den fazla kişi öldü, 225.000 kişi evsiz kaldı; 28.000 bina yok oldu"),
     pop=PI(1906.65, 1911.9), cam=(37.7860, -122.4120, 6.5)),
 seg(1912, 1914.9, 13.5, QUAKE, SF, T("A New City Hall", "Yeni Belediye Sarayı"),
     T("1912–1915: a City Hall with a 306-foot dome replaces the one lost in 1906",
       "1912–1915: 93 metrelik kubbeli Belediye Sarayı, 1906'da yıkılanın yerini alır"),
     pop=PI(1912, 1914.9), cam=(37.7795, -122.4190, 2.8)),
 seg(1915, 1915.95, 13.5, QUAKE, SF, T("The World's Fair of 1915", "1915 Dünya Fuarı"),
     T("February–December 1915: the fair on filled bay marshland draws over 18 million visitors",
       "Şubat–Aralık 1915: doldurulmuş bataklık üzerindeki fuar 18 milyondan fazla ziyaretçi çeker"),
     pop=PI(1915, 1915.95), cam=(37.8030, -122.4450, 3.8)),
 seg(1916, 1932.9, 13.5, MOD, SF, T("The Marina", "Marina"),
     T("By the 1920s houses replace the fairgrounds; only the Palace of Fine Arts remains",
       "1920'lerde fuar alanının yerini evler alır; geriye yalnız Güzel Sanatlar Sarayı kalır"),
     pop=PI(1916, 1932.9), cam=(37.8020, -122.4400, 3.6)),
 seg(1933, 1933.9, 13.5, MOD, SF, T("Coit Tower", "Coit Kulesi"),
     T("8 October 1933: the 210-foot Coit Tower is dedicated on top of Telegraph Hill",
       "8 Ekim 1933: 64 metrelik Coit Kulesi Telegraph Tepesi'nin üstünde açılır"),
     pop=PI(1933, 1933.9), cam=(37.8020, -122.4060, 2.4), chapter=T("The Bridges", "Köprüler")),
 seg(1934, 1936.85, 13.5, MOD, SF, T("Alcatraz", "Alcatraz"),
     T("1934: Alcatraz becomes a federal prison, and holds prisoners until 1963",
       "1934: Alcatraz federal hapishane olur ve 1963'e kadar mahkûm tutar"),
     pop=PI(1934, 1936.85), cam=(37.8150, -122.4200, 4.5)),
 seg(1936.86, 1937.39, 13.5, MOD, SF, T("The Bay Bridge", "Bay Köprüsü"),
     T("12 November 1936: the 8-mile Bay Bridge to Oakland opens",
       "12 Kasım 1936: Oakland'a uzanan 13 kilometrelik Bay Köprüsü açılır"),
     pop=PI(1936.86, 1937.39), cam=(37.8000, -122.3600, 9.0)),
 seg(1937.4, 1944.9, 13.5, MOD, SF, T("The Golden Gate Bridge", "Golden Gate Köprüsü"),
     T("27 May 1937: the Golden Gate Bridge opens; its 4,200-foot span is the longest of its kind",
       "27 Mayıs 1937: Golden Gate Köprüsü açılır; 1.280 m'lik açıklığı türünün en uzunu"),
     pop=PI(1937.4, 1944.9), cam=(37.8150, -122.4700, 5.0)),
 seg(1945, 1958.9, 13.5, MOD, SF, T("The United Nations", "Birleşmiş Milletler"),
     T("26 June 1945: the United Nations Charter is signed in San Francisco",
       "26 Haziran 1945: Birleşmiş Milletler Şartı San Francisco'da imzalanır"),
     pop=PI(1945, 1958.9), cam=(37.7790, -122.4200, 4.0), chapter=T("Postwar City", "Savaş Sonrası Şehir")),
 seg(1959, 1971.9, 13.5, MOD, SF, T("The Waterfront Freeway", "Kıyı Otoyolu"),
     T("5 February 1959: a double-deck freeway opens along the Embarcadero, past the Ferry Building",
       "5 Şubat 1959: Embarcadero boyunca, Ferry Building'in önünden geçen iki katlı otoyol açılır"),
     pop=PI(1959, 1971.9), cam=(37.7960, -122.3960, 3.2)),
 seg(1972, 1988.9, 13.5, MOD, SF, T("The Pyramid", "Piramit"),
     T("1972: the 260 m Transamerica Pyramid rises where the Montgomery Block stood until 1959",
       "1972: 260 m'lik Transamerica Piramidi, 1959'a kadar Montgomery Bloğu'nun durduğu yerde yükselir"),
     pop=PI(1972, 1988.9), cam=(37.7950, -122.4020, 3.0)),
 seg(1989, 1990.9, 13.5, MOD, SF, T("Loma Prieta", "Loma Prieta"),
     T("17 October 1989: a magnitude 6.9 earthquake shakes the Marina and damages the freeway",
       "17 Ekim 1989: 6,9 büyüklüğündeki deprem Marina'yı sarsar ve otoyola zarar verir"),
     pop=PI(1989, 1990.9), cam=(37.8000, -122.4200, 6.0), chapter=T("San Francisco Today", "Bugünün San Francisco'su")),
 seg(1991, 2016.9, 13.5, TODAY, SF, T("The Freeway Comes Down", "Otoyol Yıkılıyor"),
     T("1991: the waterfront freeway is torn down; a palm-lined boulevard takes its place",
       "1991: kıyı otoyolu yıkılır; yerini palmiyelerle çevrili bir bulvar alır"),
     pop=PI(1991, 2016.9), cam=(37.7960, -122.3950, 3.4)),
 seg(2017, 2019.9, 13.5, TODAY, SF, T("Salesforce Tower", "Salesforce Kulesi"),
     T("2018: the 326 m Salesforce Tower is finished, the tallest building in San Francisco",
       "2018: 326 m'lik Salesforce Kulesi tamamlanır; San Francisco'nun en yüksek binası"),
     pop=PI(2017, 2019.9), cam=(37.7900, -122.3980, 3.4)),
 seg(2020, 2026, 18, TODAY, SF, T("San Francisco Today", "Bugünün San Francisco'su"),
     T("From a presidio of 1776 to about 845,700 people on the tip of the peninsula today",
       "1776'daki bir garnizondan bugün yarımadanın ucunda yaşayan yaklaşık 845.700 kişiye"),
     pop=[873965, 845658], cam=(37.7700, -122.4400, 15.0)),
]

# ------------------------------------------------------------------ geography of growth (≈ reconstructions, research.md)
GGP_P = rect(37.7650, -122.5105, 37.7735, -122.4545) + []   # Golden Gate Park (≈ from its centre and size, GGP)
PANHANDLE = rect(37.7710, -122.4545, 37.7735, -122.4420)
PRESIDIO_P = [(37.8075, -122.4800), (37.8060, -122.4480), (37.7990, -122.4475), (37.7880, -122.4475),
              (37.7860, -122.4700), (37.7880, -122.4850), (37.7990, -122.4850)]
LINCOLN = oval((37.7845, -122.4990), 700, 330, n=12)
TWINPEAKS = [(37.7620, -122.4620), (37.7640, -122.4500), (37.7560, -122.4420), (37.7470, -122.4440), (37.7460, -122.4570),
             (37.7530, -122.4650)]
DAVIDSON = oval((37.7385, -122.4545), 450, 380, n=10)
MCLAREN = oval((37.7185, -122.4190), 900, 500, n=12)
MERCED = oval((37.7240, -122.4890), 1300, 1000, n=14)
SANBRUNO = oval((37.6880, -122.4330), 2500, 1100, rot_deg=-10, n=14)
OPEN = [GGP_P, PANHANDLE, PRESIDIO_P, LINCOLN, TWINPEAKS, DAVIDSON, MCLAREN, MERCED, SANBRUNO]
HOLES = [L(p) for p in OPEN]

GOLD_TOWN = [(37.8005, -122.4080), (37.8000, -122.4010), (37.7960, -122.4000), (37.7905, -122.3985), (37.7870, -122.4010),
             (37.7880, -122.4110), (37.7960, -122.4130)]
CITY1860 = [(37.8060, -122.4150), (37.8075, -122.4050), (37.8020, -122.3990), (37.7950, -122.3920), (37.7860, -122.3880),
            (37.7790, -122.3970), (37.7800, -122.4080), (37.7850, -122.4190), (37.8000, -122.4200)]
VICTORIAN = [(37.8070, -122.4300), (37.8080, -122.4150), (37.8075, -122.4050), (37.7950, -122.3910), (37.7850, -122.3870),
             (37.7760, -122.3920), (37.7650, -122.3900), (37.7500, -122.3880), (37.7450, -122.4050), (37.7450, -122.4250),
             (37.7600, -122.4380), (37.7720, -122.4480), (37.7880, -122.4470), (37.8000, -122.4420)]
RICHMOND_P = [(37.7890, -122.5080), (37.7895, -122.4475), (37.7740, -122.4475), (37.7740, -122.5110)]
SUNSET_P = [(37.7645, -122.5100), (37.7645, -122.4600), (37.7530, -122.4640), (37.7400, -122.4700), (37.7330, -122.4750),
            (37.7330, -122.5050)]
SOUTH_P = [(37.7450, -122.4480), (37.7450, -122.3880), (37.7350, -122.3720), (37.7200, -122.3650), (37.7080, -122.3850),
           (37.7080, -122.4750), (37.7330, -122.4750)]
MARINA_P = rect(37.7990, -122.4470, 37.8065, -122.4300)
FIRE1906 = [(37.8080, -122.4250), (37.8075, -122.4120), (37.8065, -122.4040), (37.7980, -122.3960), (37.7900, -122.3880),
            (37.7800, -122.3900), (37.7720, -122.3990), (37.7600, -122.4120), (37.7580, -122.4230), (37.7700, -122.4220),
            (37.7800, -122.4225), (37.7880, -122.4240), (37.7960, -122.4245), (37.8040, -122.4255)]
DT_TOWERS = [(37.7975, -122.4040), (37.7960, -122.3960), (37.7880, -122.3910), (37.7850, -122.3980), (37.7900, -122.4060)]
MB_MODERN = [(37.7775, -122.3950), (37.7760, -122.3880), (37.7660, -122.3870), (37.7660, -122.3965)]
EASTBAY = [(37.8950, -122.3050), (37.8950, -122.2300), (37.7650, -122.1900), (37.7300, -122.2200), (37.7600, -122.2900),
           (37.8050, -122.3000), (37.8400, -122.3000)]
PENINSULA = [(37.7075, -122.5050), (37.7075, -122.3900), (37.6400, -122.3900), (37.6400, -122.4950)]


def D(name, style, poly, frm, to, dens, grain, grow, **kw):
    d = {"name": name, "style": style, "poly": L(poly), "from": frm, "to": to, "density": dens, "grain_m": grain,
         "grow_from": list(grow)}
    d.update(kw); return d


districts = [
 D("Petlenuc (≈)", "celtic", oval(PETLENUC, 150, 110, n=10), 1760, 1761, 0.3, 40, PETLENUC, fade=[1777, 1800, 0.0]),
 D("Chutchui (≈)", "celtic", oval(CHUTCHUI, 150, 110, n=10), 1760, 1761, 0.3, 40, CHUTCHUI, fade=[1777, 1800, 0.0]),
 D("Sitlintac (≈)", "celtic", oval(SITLINTAC, 140, 100, n=10), 1760, 1761, 0.3, 40, SITLINTAC, fade=[1777, 1800, 0.0]),
 D("Tubsinthe (≈)", "celtic", oval(TUBSINTHE, 170, 120, n=10), 1760, 1761, 0.3, 40, TUBSINTHE, fade=[1777, 1800, 0.0]),
 D("Amuctac (≈)", "celtic", oval(AMUCTAC, 140, 100, n=10), 1760, 1761, 0.3, 40, AMUCTAC, fade=[1777, 1800, 0.0]),
 D("Presidio compound (≈)", "ancient", oval(PRESIDIO, 160, 130, n=10), 1776.6, 1790, 0.45, 40, PRESIDIO),
 D("Mission settlement (≈)", "ancient", oval(MISSION, 200, 150, n=10), 1776.8, 1800, 0.4, 40, MISSION, fade=[1834, 1846, 0.4]),
 D("Yerba Buena (≈)", "ancient", oval(PLAZA, 320, 230, n=12), 1835, 1847.9, 0.35, 45, PLAZA,
   holes=[L(oval(PLAZA, 45, 45, n=8))]),
 D("Gold Rush town (≈)", "victorian", GOLD_TOWN, 1848, 1851.3, 0.75, 45, PLAZA, grid_deg=0,
   holes=[L(oval(PLAZA, 45, 45, n=8))]),
 D("Walking city (≈)", "victorian", CITY1860, 1851.5, 1870, 0.8, 55, (37.7920, -122.4040), grid_deg=0,
   holes=[L(oval(PLAZA, 45, 45, n=8))]),
 D("Mission Road settlement (≈)", "victorian", oval((37.7620, -122.4200), 700, 500, n=12), 1855, 1880, 0.5, 70, MISSION),
 D("Victorian city (≈)", "victorian", VICTORIAN, 1865, 1905, 0.75, 70, (37.7850, -122.4150), grid_deg=0,
   holes=[L(CITY1860), L(TWINPEAKS), L(PANHANDLE)]),
 D("Richmond (Outside Lands, ≈)", "suburb", RICHMOND_P, 1885, 1935, 0.7, 80, (37.7820, -122.4520), grid_deg=0,
   holes=[L(LINCOLN), L(PRESIDIO_P)]),
 D("Southern districts (≈)", "suburb", SOUTH_P, 1880, 1950, 0.6, 95, (37.7440, -122.4150),
   holes=[L(DAVIDSON), L(MCLAREN), L(TWINPEAKS)]),
 D("Rebuilt after 1906 (≈)", "stone", FIRE1906, 1906.7, 1915, 0.8, 60, (37.7900, -122.4050), grid_deg=0,
   holes=[L(oval(PLAZA, 45, 45, n=8)), L(oval(CITYHALL, 170, 120, n=8))]),
 D("1915 fairgrounds (≈)", "stone", MARINA_P, 1914.2, 1914.95, 0.55, 80, MARINA, grid_deg=0,
   holes=[L(oval(PFA, 180, 140, n=10))], fade=[1915.95, 1916.6, 0.0]),
 D("Marina (≈)", "suburb", MARINA_P, 1916, 1928, 0.7, 70, MARINA, grid_deg=0, holes=[L(oval(PFA, 180, 140, n=10))]),
 D("Sunset (Outside Lands, ≈)", "suburb", SUNSET_P, 1915, 1955, 0.7, 90, (37.7600, -122.4650), grid_deg=0,
   holes=[L(MERCED)]),
 D("East Bay (≈, outside the city)", "suburb", EASTBAY, 1860, 1960, 0.55, 140, (37.8050, -122.2700)),
 D("Peninsula south of the city (≈, outside the city)", "suburb", PENINSULA, 1910, 1965, 0.55, 130, (37.7000, -122.4600),
   holes=[L(SANBRUNO)]),
 D("Downtown towers (≈)", "highrise", DT_TOWERS, 1960, 2018, 0.22, 90, (37.7920, -122.3990),
   holes=[L(oval(PLAZA, 45, 45, n=8))]),
 D("Mission Bay rebuilt (≈)", "modern", MB_MODERN, 1998, 2020, 0.5, 90, MISSIONBAY),
]

landmarks = [
 {"type": "fort", "name": T("El Presidio", "El Presidio"), "at": list(PRESIDIO), "built": 1776.7, "rise_s": 4,
  "size_m": [110, 110, 6], "colors": {"wall": "#cbb393"}},
 {"type": "church", "name": T("Mission Dolores", "Dolores Misyonu"), "at": list(MISSION), "built": 1791, "rise_s": 5,
  "size_m": [40, 12, 13], "scale": 2.0, "colors": {"wall": "#efe7d8", "roof": "#a5543a"}},
 {"type": "fort", "name": T("Castillo de San Joaquín", "Castillo de San Joaquín"), "at": list(CASTILLO), "built": 1794,
  "removed": 1855, "rise_s": 4, "size_m": [60, 40, 5], "colors": {"wall": "#b79f7d"}},
 {"type": "clocktower", "name": T("Ferry Building", "Ferry Building"), "at": list(FERRY), "built": 1898.5, "rise_s": 5,
  "size_m": [14, 14, 75], "scale": 1.4, "colors": {"wall": "#ece4d4", "roof": "#7a8288"}},
 {"type": "box", "name": T("Ferry Building hall", "Ferry Building salonu"), "at": list(FERRY), "built": 1898.5, "rise_s": 5,
  "size_m": [200, 40, 14], "rot_deg": -45, "colors": {"wall": "#ece4d4", "roof": "#7a8288"}},
 {"type": "domechurch", "name": T("City Hall", "Belediye Sarayı"), "at": list(CITYHALL), "built": 1912.6, "rise_s": 9,
  "size_m": [120, 90, 93], "scale": 1.3, "colors": {"wall": "#ece6d8", "roof": "#d4bb72", "lantern": True}},
 {"type": "temple", "name": T("Palace of Fine Arts", "Güzel Sanatlar Sarayı"), "at": list(PFA), "built": 1914.6, "rise_s": 5,
  "size_m": [60, 60, 30], "scale": 1.3, "colors": {"wall": "#d9b99a", "roof": "#c79b78"}},
 {"type": "tower", "name": T("Coit Tower", "Coit Kulesi"), "at": list(COIT), "built": 1933.6, "rise_s": 5,
  "size_m": [12, 12, 64], "scale": 2.0, "colors": {"wall": "#efe9dc", "roof": "#efe9dc"}},
 {"type": "fort", "name": T("Alcatraz", "Alcatraz"), "at": list(ALCATRAZ), "built": 1934.6, "rise_s": 4,
  "size_m": [160, 50, 14], "rot_deg": 20, "colors": {"wall": "#d9d4c8"}},
 {"type": "tower", "name": T("Golden Gate Bridge south tower", "Golden Gate güney kulesi"), "at": [37.8108, -122.4774],
  "built": 1937.3, "rise_s": 6, "size_m": [20, 20, 220], "colors": {"wall": "#c0362c", "roof": "#c0362c"}},
 {"type": "tower", "name": T("Golden Gate Bridge north tower", "Golden Gate kuzey kulesi"), "at": [37.8268, -122.4793],
  "built": 1937.3, "rise_s": 6, "size_m": [20, 20, 220], "colors": {"wall": "#c0362c", "roof": "#c0362c"}},
 {"type": "spire_tower", "name": T("Transamerica Pyramid", "Transamerica Piramidi"), "at": list(TRANSAM), "built": 1971.5,
  "rise_s": 8, "size_m": [45, 45, 260], "scale": 1.2, "colors": {"wall": "#eef0f0"}},
 {"type": "skyscraper", "name": T("Salesforce Tower", "Salesforce Kulesi"), "at": list(SALESFORCE), "built": 2017.5,
  "rise_s": 8, "size_m": [50, 50, 326], "scale": 1.3, "colors": {"wall": "#b9c3c9"}},
]

bridges = [
 {"name": "Bay Bridge, west span (≈ ends)", "path": L([(37.7880, -122.3876), (37.8080, -122.3675)]), "built": 1936.86,
  "style": "modern", "width_m": 30},
 {"name": "Bay Bridge, east span (≈ ends)", "path": L([(37.8134, -122.3600), (37.8220, -122.3200)]), "built": 1936.86,
  "style": "modern", "width_m": 30},
 {"name": "Golden Gate Bridge (≈ ends)", "path": L([(37.8090, -122.4770), (37.8300, -122.4795)]), "built": 1937.4,
  "style": "modern", "width_m": 30},
]

roads = [
 {"name": "Road from the Presidio to the Mission (≈)", "path": L([PRESIDIO, (37.7900, -122.4450), (37.7780, -122.4330),
  MISSION]), "from": 1777, "to": 1850, "kind": "road", "width_m": 6},
 {"name": "Market Street (≈)", "path": L([(37.7950, -122.3950), (37.7870, -122.4050), (37.7790, -122.4150),
  (37.7690, -122.4280), (37.7600, -122.4400)]), "from": 1858, "kind": "avenue", "width_m": 30},
 {"name": "Embarcadero Freeway (≈)", "path": L([(37.7860, -122.3920), (37.7905, -122.3895), (37.7955, -122.3945),
  (37.7990, -122.3985)]), "from": 1959.1, "to": 1991.4, "kind": "motorway", "width_m": 30},
 {"name": "Clay Street cable line (≈, Kearny–Jones)", "path": L([(37.7944, -122.4045), (37.7932, -122.4140)]),
  "from": 1873.6, "to": 1942, "kind": "rail", "width_m": 8},
]

fires = [
 {"year": 1851.35, "poly": L(oval((37.7935, -122.4025), 420, 330, n=12)), "duration_s": 6, "plumes": 5},
 {"year": 1906.3, "poly": L(FIRE1906), "duration_s": 9, "plumes": 12},
]
smoke = [
 {"at": [37.7900, -122.4050], "from": 1906.3, "to": 1906.6, "scale": 1.6},
 {"at": [37.7750, -122.4100], "from": 1906.3, "to": 1906.6, "scale": 1.3},
]

# ------------------------------------------------------------------ landfill (≈ zones, clipped to modern land)
ZONES = [
 # Yerba Buena Cove: original shore Montgomery St between Clay and Washington, Clarks Point (Broadway/Battery),
 # Rincon Point (Harrison/Spear) — YBC. Filled between the Gold Rush and 1860.
 ("Yerba Buena Cove (filled by 1860)", 1858, [(37.7985, -122.4010), (37.7962, -122.4022), (37.7950, -122.4026),
   (37.7920, -122.4025), (37.7895, -122.4015), (37.7880, -122.3990), (37.7870, -122.3945), (37.7880, -122.3905),
   (37.7870, -122.3850), (37.7950, -122.3850), (37.8030, -122.3950), (37.8010, -122.4000)]),
 # Mission Bay (UCSF: two-thirds enclosed by 1867, buildable well into the 20th century → 1910 ≈)
 ("Mission Bay (≈ filled by 1910)", 1910, [(37.7785, -122.3960), (37.7770, -122.3860), (37.7650, -122.3840),
   (37.7630, -122.3900), (37.7650, -122.4030), (37.7710, -122.4065), (37.7765, -122.4010)]),
 # Marina: marsh filled for the 1915 fair (PPIE)
 ("Marina shallows (filled for the 1915 fair)", 1914, [(37.8075, -122.4520), (37.8075, -122.4310), (37.8005, -122.4310),
   (37.8005, -122.4520)]),
]


def build_fill():
    gp = os.path.join(HERE, 'geo.json')
    if not os.path.exists(gp):
        return [], False
    import base64
    import numpy as np
    from shapely.geometry import Polygon, box
    from shapely.ops import unary_union
    from scipy import ndimage
    g = json.load(open(gp)); c = g['core']; lat0, lon0 = g['origin']
    k = 111.32 * math.cos(math.radians(lat0)); KZ = 110.574
    el = np.frombuffer(base64.b64decode(c['elev_b64']), dtype='<i2').reshape(c['nz'], c['nx'])
    land = ndimage.binary_erosion(el >= 1, iterations=1)
    cell = c['cell_km']

    def cell_poly(j, i0, i1):
        x0 = c['x0'] + (i0 - 0.5) * cell; x1 = c['x0'] + (i1 + 0.5) * cell
        z0 = c['z0'] + (j - 0.5) * cell; z1 = c['z0'] + (j + 0.5) * cell
        return box(lon0 + x0 / k, lat0 - z1 / KZ, lon0 + x1 / k, lat0 - z0 / KZ)

    def land_in(geom):
        mnx, mny, mxx, mxy = geom.bounds
        i0 = max(0, int(((mnx - lon0) * k - c['x0']) / cell) - 1); i1 = min(c['nx'] - 1, int(((mxx - lon0) * k - c['x0']) / cell) + 1)
        j0 = max(0, int((-(mxy - lat0) * KZ - c['z0']) / cell) - 1); j1 = min(c['nz'] - 1, int((-(mny - lat0) * KZ - c['z0']) / cell) + 1)
        boxes = []
        for j in range(j0, j1 + 1):
            row = land[j, i0:i1 + 1]; i = 0
            while i < len(row):
                if row[i]:
                    s0 = i
                    while i < len(row) and row[i]: i += 1
                    boxes.append(cell_poly(j, i0 + s0, i0 + i - 1))
                else:
                    i += 1
        return unary_union(boxes).intersection(geom) if boxes else None

    out = []
    for name, year, zp in ZONES:
        z = Polygon([(b, a) for a, b in zp]).buffer(0)
        gl = land_in(z)
        if gl is None or gl.is_empty: continue
        geom = gl.buffer(0.00012).buffer(-0.00012).buffer(0.0004).intersection(z.buffer(0.0004)).simplify(0.00005)
        parts = [geom] if geom.geom_type == 'Polygon' else list(getattr(geom, 'geoms', []))
        for i, p in enumerate(parts):
            if p.geom_type != 'Polygon' or p.area < 2e-7: continue
            ring = [(round(y, 5), round(x, 5)) for x, y in p.exterior.coords][:-1]
            out.append({"name": name + (f" #{i + 1}" if len(parts) > 1 else ""), "fill": True, "from": 1700, "to": year,
                        "poly": L(ring)})
    return out, True


FILL, HAVE_GEO = build_fill()


def lab(en, tr, at, frm=None, to=None, kind="place", now=None, lift=None):
    d = {"text": T(en, tr), "at": list(at), "kind": kind}
    if frm is not None: d["from"] = frm
    if to is not None: d["to"] = to
    if now: d["now"] = T(*now)
    if lift: d["lift_m"] = lift
    return d


labels = [
 lab("SAN FRANCISCO BAY", "SAN FRANCISCO KÖRFEZİ", (37.7950, -122.3500), kind="water", to=1776.4),
 lab("PACIFIC OCEAN", "BÜYÜK OKYANUS", (37.7600, -122.5400), kind="water", to=1776.4),
 lab("GOLDEN GATE", "GOLDEN GATE", (37.8150, -122.4900), kind="water", frm=1769, to=1776.4),
 lab("Petlenuc", "Petlenuc", PETLENUC, 1760, 1768.9, now=("Crissy Field", "Crissy Field")),
 lab("Chutchui", "Chutchui", CHUTCHUI, 1760, 1768.9, now=("the Mission District", "Mission Mahallesi")),
 lab("Tubsinthe", "Tubsinthe", TUBSINTHE, 1769, 1776.4, now=("Candlestick Point", "Candlestick Point")),
 lab("Amuctac", "Amuctac", AMUCTAC, 1769, 1776.4, now=("Visitacion Valley", "Visitacion Valley")),
 lab("El Presidio", "El Presidio", PRESIDIO, 1776.45, 1776.9, now=("a national park (since 1994)", "milli park (1994'ten beri)"), lift=15),
 lab("Mission Dolores", "Dolores Misyonu", MISSION, 1777, 1793.9, lift=25),
 lab("Castillo de San Joaquín", "Castillo de San Joaquín", CASTILLO, 1794, 1820.9, lift=15),
 lab("Plaza of Yerba Buena", "Yerba Buena Meydanı", PLAZA, 1835, 1846.9, now=("Portsmouth Square", "Portsmouth Meydanı"), lift=10),
 lab("Yerba Buena Cove", "Yerba Buena Koyu", COVE, 1839, 1851.9, kind="water", now=("the Financial District", "Finans Bölgesi")),
 lab("ship Niantic", "Niantic gemisi", NIANTIC, 1852, 1859.9, now=("corner of Clay and Sansome", "Clay ve Sansome köşesi"), lift=10),
 lab("Mission Bay", "Mission Koyu", MISSIONBAY, 1867, 1869.9, kind="water", now=("UCSF Mission Bay campus", "UCSF Mission Bay kampüsü")),
 lab("Outside Lands", "Dış Topraklar", (37.7650, -122.4900), 1870, 1872.9, kind="region", now=("Richmond and Sunset", "Richmond ve Sunset")),
 lab("Clay Street", "Clay Sokağı", (37.7938, -122.4095), 1873, 1879.9, lift=15),
 lab("Ferry Building", "Ferry Building", FERRY, 1898, 1905.9, lift=110),
 lab("City Hall", "Belediye Sarayı", CITYHALL, 1912, 1914.9, lift=140),
 lab("World's Fair grounds", "Dünya Fuarı alanı", MARINA, 1915, 1915.95, now=("the Marina District", "Marina Mahallesi"), lift=20),
 lab("Palace of Fine Arts", "Güzel Sanatlar Sarayı", PFA, 1916, 1932.9, lift=50),
 lab("Coit Tower", "Coit Kulesi", COIT, 1933, 1933.9, lift=110),
 lab("Alcatraz", "Alcatraz", ALCATRAZ, 1934, 1936.85, lift=40),
 lab("Oakland", "Oakland", (37.8044, -122.2712), 1936.86, 1937.39),
 lab("Yerba Buena Island", "Yerba Buena Adası", (37.8100, -122.3650), 1936.86, 1937.39, kind="region"),
 lab("Golden Gate Bridge", "Golden Gate Köprüsü", GGB_C, 1937.4, 1944.9, lift=250),
 lab("Embarcadero Freeway", "Embarcadero Otoyolu", EMBARC, 1959, 1971.9, now=("palm-lined Embarcadero", "palmiyeli Embarcadero"), lift=20),
 lab("Montgomery Block", "Montgomery Bloğu", TRANSAM, 1959, 1971.9, now=("Transamerica Pyramid", "Transamerica Piramidi"), lift=20),
 lab("Transamerica Pyramid", "Transamerica Piramidi", TRANSAM, 1972, 1988.9, lift=330),
 lab("Marina", "Marina", MARINA, 1989, 1990.9, lift=20),
 lab("The Embarcadero", "Embarcadero", EMBARC, 1991, 2016.9, lift=20),
 lab("Salesforce Tower", "Salesforce Kulesi", SALESFORCE, 2017, 2019.9, lift=400),
 lab("Financial District", "Finans Bölgesi", FIDI, 2020, lift=80),
 lab("Chinatown", "Chinatown", CHINATOWN, 2020, lift=30),
 lab("Mission District", "Mission Mahallesi", MISSIONDIST, 2020),
 lab("Marina", "Marina", MARINA, 2020),
 lab("Richmond", "Richmond", RICHMOND, 2020),
 lab("Sunset", "Sunset", SUNSET, 2020),
 lab("Mission Bay", "Mission Bay", MISSIONBAY, 2020),
 lab("Presidio", "Presidio", PRESIDIO, 2020),
]

city = {
 "slug": "san-francisco", "seed": 1776, "long_ok": True,
 "name": T("San Francisco", "San Francisco"),
 "intro": T("250 Years in 9 Minutes", "9 Dakikada 250 Yıl"), "intro_seconds": 3,
 "cold_open": {"seconds": 7, "hold": 4.5, "kicker": T("250 years · from a presidio to a world city", "250 yıl · bir garnizondan dünya şehrine"),
               "camera": {"center": [37.7850, -122.4150], "dist_km": 9.0}},
 "people_notes": True,
 "closing_question": T("When did your family's story in San Francisco begin?", "Ailenizin San Francisco hikâyesi hangi yıl başladı?"),
 "music": {"style": "eras"},
 "geo": {"bbox": [37.62, -122.62, 37.93, -122.18], "cell_m": 100, "core_bbox": [37.70, -122.52, 37.84, -122.35],
         "core_cell_m": 30, "lakes_from": 1870},
 "view": {"azimuth_deg": 0, "pitch_deg": 46, "fov": 34},
 "render": {"vertical_exaggeration": 1.6},
 "segments": S,
 "districts": districts,
 "bridges": bridges, "roads": roads, "landmarks": landmarks, "fires": fires, "smoke": smoke,
 "timed_water": FILL,
 "open_spaces": [{"name": n, "poly": L(p)} for n, p in [
  ("Golden Gate Park (≈)", GGP_P), ("Panhandle (≈)", PANHANDLE), ("Presidio (≈)", PRESIDIO_P), ("Lincoln Park (≈)", LINCOLN),
  ("Twin Peaks / Mount Sutro (≈)", TWINPEAKS), ("Mount Davidson (≈)", DAVIDSON), ("McLaren Park (≈)", MCLAREN),
  ("Lake Merced (≈)", MERCED), ("San Bruno Mountain (≈)", SANBRUNO), ("Portsmouth Square (≈)", oval(PLAZA, 45, 45, n=8))]],
 "labels": labels,
 "youtube": {
  "title": T("San Francisco: 250 Years in 9 Minutes (3D Timelapse)", "San Francisco: 9 Dakikada 250 Yıl (3D Timelapse)"),
  "description": T(
   "In 1776 Spanish soldiers and colonists founded the Presidio and Mission Dolores on land where 160 to 300 Yelamu Ohlone "
   "people lived. Watch the village of Yerba Buena grow around its plaza, the US flag go up in 1846, the Gold Rush turn "
   "1,000 people into 25,000 in two years, ships fill the cove before it is buried under downtown, and the fire of 1851. "
   "Then the cable cars, Golden Gate Park, the Ferry Building, the earthquake and fire of 1906, the 1915 world's fair, "
   "Coit Tower, Alcatraz, the Bay Bridge and the Golden Gate Bridge, the waterfront freeway that came down after 1989, "
   "the Transamerica Pyramid and Salesforce Tower — up to about 845,700 people today, with the year and the population "
   "on screen.",
   "1776'da İspanyol askerleri ve yerleşimciler, 160 ila 300 Yelamu Ohlone'nin yaşadığı topraklarda Presidio'yu ve Dolores "
   "Misyonu'nu kurdu. Yerba Buena köyünün meydanı çevresinde büyümesini, 1846'da ABD bayrağının çekilmesini, Altına "
   "Hücum'un iki yılda 1.000 kişiyi 25.000'e çıkarmasını, koyun gemilerle dolup şehir merkezinin altında kalmasını ve 1851 "
   "yangınını izleyin. Ardından kablolu tramvaylar, Golden Gate Parkı, Ferry Building, 1906 depremi ve yangını, 1915 dünya "
   "fuarı, Coit Kulesi, Alcatraz, Bay ve Golden Gate köprüleri, 1989'dan sonra yıkılan kıyı otoyolu, Transamerica Piramidi "
   "ve Salesforce Kulesi — bugünkü yaklaşık 845.700 kişiye kadar; yıl ve nüfus ekranda."),
  "tags": ["san francisco history", "history of san francisco", "1906 earthquake", "3d timelapse", "city evolution",
           "how san francisco grew", "san francisco timelapse", "gold rush", "golden gate bridge", "mission dolores",
           "yerba buena", "urban history"],
  "hashtags": ["#SanFrancisco", "#History", "#Timelapse"],
  "playlist": T("Cities of North America", "Kuzey Amerika Şehirleri"),
  "thumb": {"line1": T("San Francisco", "San Francisco"), "line2": T("1776 → TODAY", "1776 → BUGÜN"),
            "line3": T("From a presidio to a world city", "Bir garnizondan dünya şehrine"),
            "extra": "&pitch=32&az=0&cam=37.7920,-122.4000,4.5", "style": "v2"},
 },
 "sources": [],
}
total = sum(s_["seconds"] for s_ in S) + city["cold_open"]["seconds"]
mins = round(total / 60)
city["intro"] = T(f"250 Years in {mins} Minutes", f"{mins} Dakikada 250 Yıl")
city["youtube"]["title"] = T(f"San Francisco: 250 Years in {mins} Minutes (3D Timelapse)",
                             f"San Francisco: {mins} Dakikada 250 Yıl (3D Timelapse)")
city["sources"] = json.load(open(os.path.join(HERE, "_sources.json")))
json.dump(city, open(os.path.join(HERE, "city.json"), "w"), ensure_ascii=False, indent=1)
print("segments", len(S), "duration", total, "s =", f"{int(total) // 60}:{int(total) % 60:02d}",
      "| fill polys", len(FILL), "(geo.json present)" if HAVE_GEO else "(no geo.json yet: fills left out)")
