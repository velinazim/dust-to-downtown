"""Builds cities/barcelona/city.json. Every date/figure is from research.md (sources listed there and in _sources.json).
Run: python3 cities/barcelona/_build.py
Landmark points are Wikipedia/Wikiwand/GeoNames/latlong coordinates where research.md says so; walls, districts and the
points marked ≈ are simplified reconstructions placed next to sourced points."""
import json, math, os

T = lambda en, tr: {"en": en, "tr": tr}
HERE = os.path.dirname(os.path.abspath(__file__))
LAT0 = 41.39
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


def area_ha(poly):
    p = [((b - poly[0][1]) * KX * 1000, (a - poly[0][0]) * KY * 1000) for a, b in poly]
    return abs(sum(p[i][0] * p[i - 1][1] - p[i - 1][0] * p[i][1] for i in range(len(p)))) / 2 / 1e4


def scale_to(poly, ha):
    c = (sum(a for a, _ in poly) / len(poly), sum(b for _, b in poly) / len(poly))
    k = math.sqrt(ha / area_ha(poly))
    return [(c[0] + (a - c[0]) * k, c[1] + (b - c[1]) * k) for a, b in poly]


# ------------------------------------------------------------------ sourced points (research.md "Coordinates")
SANT_JAUME = (41.38250, 2.17694)    # WP; top of Mount Taber (RB)
CATHEDRAL = (41.38389, 2.17639)     # WP
SMM = (41.38361, 2.18194)           # Santa Maria del Mar (Wikiwand, DMS converted)
DRASSANES = (41.37500, 2.17630)     # WP
SAGRADA = (41.40369, 2.17433)       # WP
CIUTADELLA = (41.38806, 2.18750)    # park (Wikiwand)
ARC = (41.39083, 2.18056)           # WP
COLUMBUS = (41.37580, 2.17776)      # WP
MONTJUIC_C = (41.36303, 2.16468)    # latlong.net
PALAU_NAC = (41.36833, 2.15333)     # Wikiwand
ESTADI = (41.36472, 2.15556)        # WP
CAMP_NOU = (41.38090, 2.12282)      # latlong.net
PARK_GUELL = (41.41361, 2.15278)    # WP
MILA = (41.39528, 2.16167)          # WP
PL_CAT = (41.38705, 2.16997)        # GeoNames
GLORIES = (41.40333, 2.18944)       # WP
ARTS = (41.38667, 2.19611)          # Wikiwand
MAPFRE = (41.38778, 2.19750)        # WP
PALAU_MUS = (41.38750, 2.17556)     # Wikiwand
SANT_PAU = (41.41278, 2.17444)      # Wikiwand
LICEU = (41.38035, 2.17380)         # waymarking
BARCELONETA = (41.38089, 2.18939)   # latlong.net
TIBIDABO = (41.42208, 2.11886)      # Sagrat Cor (Wikiwand)
BOQUERIA = (41.38174, 2.17159)      # latlong.net
GRACIA = (41.40400, 2.15483)        # latitude.to
SARRIA = (41.39943, 2.12187)        # WP
HORTA = (41.42950, 2.16010)         # WP
EIXAMPLE_C = (41.39083, 2.16306)    # WP
FORUM = (41.41132, 2.22460)         # Parc del Fòrum (WP) — stand-in for the Forum building

# ≈ points (placed from the sourced points and the street names in RB/RW/MC)
TEMPLE = (41.38345, 2.17730)        # Carrer Paradís, between the cathedral and Plaça Sant Jaume
PLACA_NOVA = (41.38420, 2.17530)    # Praetoria gate (RW infobox point 41.38405, 2.17537 is here)
REGOMIR = (41.38160, 2.17810)       # sea gate, Carrer Regomir
NECRO = (41.38500, 2.17290)         # Via Sepulcral, Plaça Vila de Madrid
PLA_PALAU = (41.38270, 2.18380)
RAMBLA_MID = (41.38160, 2.17300)
RAVAL = (41.37950, 2.16800)
RIBERA = (41.38500, 2.18100)
SANTS = (41.37550, 2.13400); LES_CORTS = (41.38550, 2.13200); SANT_GERVASI = (41.40300, 2.14000)
SANT_ANDREU = (41.43500, 2.19000); SANT_MARTI = (41.41300, 2.19900); POBLENOU = (41.40000, 2.20000)

# ------------------------------------------------------------------ walls (≈ traced through sourced points)
ROMAN = scale_to([(41.38440, 2.17520), (41.38505, 2.17700), (41.38450, 2.17840), (41.38320, 2.17910),
                  (41.38150, 2.17880), (41.38120, 2.17760), (41.38180, 2.17520), (41.38300, 2.17450)], 10.4)
ROMAN_PATH = ROMAN + [ROMAN[0]]
# 1285 wall: from the bottom of the Rambla up to Plaça de Catalunya, round Sant Pere to the sea beyond La Ribera
W1285 = [(41.37620, 2.17720), (41.38050, 2.17360), (41.38620, 2.17050), (41.38750, 2.17220), (41.38920, 2.17380),
         (41.39050, 2.17750), (41.39050, 2.18000), (41.38930, 2.18230), (41.38720, 2.18450), (41.38450, 2.18620)]
SEA_WALL = [(41.38450, 2.18620), (41.38250, 2.18450), (41.37900, 2.18100), (41.37620, 2.17720)]
RAVAL_WALL = [(41.38620, 2.17050), (41.38600, 2.16420), (41.38120, 2.16280), (41.37900, 2.16200), (41.37680, 2.16600),
              (41.37480, 2.17330), (41.37520, 2.17680)]
MED_CITY = W1285 + SEA_WALL[1:-1]
RAVAL_P = [(41.38620, 2.17050), (41.38050, 2.17360), (41.37620, 2.17720)] + RAVAL_WALL[::-1][1:-1]
RIBERA_E = [(41.38930, 2.18230), (41.38720, 2.18450), (41.38450, 2.18620), (41.38380, 2.18450), (41.38620, 2.18200),
            (41.38820, 2.18080)]
CITADEL = oval((41.38780, 2.18900), 360, 300, rot_deg=40, n=5)

# ------------------------------------------------------------------ timeline
def seg(frm, to, sec, era, city, title=None, sub=None, pop=None, cam=None, chapter=None):
    d = {"from": frm, "to": to, "seconds": sec, "era": era, "city_name": city}
    if title: d["title"] = title; d["sub"] = sub
    if pop is not None: d["population"] = pop
    if cam: d["camera"] = {"center": [cam[0], cam[1]], "dist_km": cam[2]}
    if chapter: d["chapter"] = chapter
    return d


IBE = T("Iberian", "İber"); ROM = T("Roman", "Roma"); LATE = T("Late Antiquity", "Geç Antik Çağ")
MOOR = T("Al-Andalus", "Endülüs"); CNT = T("County of Barcelona", "Barselona Kontluğu"); MED = T("Medieval", "Orta Çağ")
EARLY = T("Early Modern", "Erken Modern"); C19 = T("Industrial Age", "Sanayi Çağı"); C20 = T("20th Century", "20. Yüzyıl")
TODAY = T("Today", "Bugün")
BARK = T("Barkeno", "Barkeno"); BAR = T("Barcino", "Barcino"); BCN = T("Barcelona", "Barselona")

# Population counter = city of Barcelona (research.md "Population"). Anchors are sourced; values between them are
# log-interpolated. 2nd c. AD: 3,500–5,000 → 4,250 (one segment). Late Middle Ages "around 30,000" held 1285–1450.
ANCH = [(1285, 30000), (1450, 30000), (1717, 36500), (1818, 83289), (1827, 100639), (1857, 183787), (1887, 272481),
        (1897, 383000), (1900, 533000), (1920, 710335), (1930, 1005565), (1981, 1752627), (1991, 1643542),
        (2001, 1503884), (2011, 1611013), (2021, 1627559), (2024, 1686208), (2026, 1729963)]


def P(y):
    for (y0, p0), (y1, p1) in zip(ANCH, ANCH[1:]):
        if y0 <= y <= y1:
            u = (y - y0) / (y1 - y0); v = math.exp(math.log(p0) + (math.log(p1) - math.log(p0)) * u)
            return int(round(v, -2 if v < 100000 else -3))
    raise ValueError(y)


PI = lambda a, b: [P(a), P(b)]
CORE = (41.3830, 2.1770)
S = [
 seg(-250, -16, 11, IBE, BARK, T("Iberians on a Hill", "Tepedeki İberler"),
     T("3rd–2nd century BC: Iberian Laietani live at Barkeno, on the low Tàber hill near the sea",
       "MÖ 3.–2. yüzyıl: İber Laietanlar denize yakın alçak Tàber tepesindeki Barkeno'da yaşar"),
     cam=(41.3828, 2.1772, 2.2), chapter=T("Iberians and Rome", "İberler ve Roma")),
 seg(-15, 49, 12, ROM, BAR, T("A Tiny Roman Colony", "Minik Bir Roma Kolonisi"),
     T("About 15–10 BC: Augustus founds Barcino on the hilltop where Plaça Sant Jaume is today",
       "MÖ 15–10 civarı: Augustus, bugünkü Plaça Sant Jaume'nin olduğu tepede Barcino'yu kurar"),
     cam=(41.3830, 2.1770, 1.6)),
 seg(50, 249, 11, ROM, BAR, T("The Temple of Augustus", "Augustus Tapınağı"),
     T("A temple to Augustus crowns the hill; some 3,500–5,000 people live here in the 2nd century",
       "Tepede Augustus'a bir tapınak yükselir; 2. yüzyılda burada 3.500–5.000 kadar kişi yaşar"),
     pop=4250, cam=(41.3832, 2.1772, 1.3)),
 seg(250, 409, 11, LATE, BAR, T("About 80 Towers", "80 Kadar Kule"),
     T("After raids from the north, the wall is rebuilt thicker, with about 80 towers some 18 m high",
       "Kuzeyden gelen akınlardan sonra sur kalınlaştırılır; 18 m'lik yaklaşık 80 kule eklenir"),
     cam=(41.3830, 2.1770, 1.5)),
 seg(410, 716, 11, LATE, BAR, T("A Gothic Court", "Bir Got Sarayı"),
     T("415: the Visigoth king Ataulf, who made Barcino his seat, is murdered in the city",
       "415: Barcino'yu merkez yapan Vizigot kralı Ataulf kentte öldürülür"),
     cam=(41.3830, 2.1775, 1.9), chapter=T("Goths, Moors and Counts", "Gotlar, Endülüs ve Kontlar")),
 seg(717, 800, 10, MOOR, BAR, T("Al-Andalus", "Endülüs"),
     T("About 717: after Tarragona falls, the city surrenders peacefully to Muslim armies",
       "717 civarı: Tarragona düştükten sonra kent Müslüman ordularına savaşmadan teslim olur"),
     cam=(41.3832, 2.1770, 2.2)),
 seg(801, 984, 11, CNT, BCN, T("The Franks Arrive", "Franklar Geliyor"),
     T("801: the Franks take the city after a siege of months. An army from the south will be back.",
       "801: Franklar kenti aylar süren kuşatmayla alır. Güneyden bir ordu geri dönecek."),
     cam=(41.3835, 2.1765, 2.4)),
 seg(985, 985.9, 11, CNT, BCN, T("Summer 985", "985 Yazı"),
     T("1–6 July 985: Almanzor's army from Córdoba takes the city; many are killed or enslaved",
       "1–6 Temmuz 985: Kurtubalı Mansur'un ordusu kenti alır; çok kişi öldürülür ya da köle edilir"),
     cam=(41.3830, 2.1770, 2.0)),
 seg(986, 1284, 8, CNT, BCN, cam=(41.3840, 2.1770, 2.6)),
 seg(1285, 1297, 11, MED, BCN, T("A New Wall", "Yeni Bir Sur"),
     T("1285: King Peter orders a new wall; it runs down the Rambla, then a dry stream bed",
       "1285: Kral Pere yeni bir sur yaptırır; sur, o zaman kuru bir dere olan Rambla boyunca iner"),
     pop=30000, cam=(41.3830, 2.1775, 2.6), chapter=T("Medieval Barcelona", "Orta Çağ Barselonası")),
 seg(1298, 1328, 11, MED, BCN, T("The Cathedral", "Katedral"),
     T("1 May 1298: work begins on the Gothic cathedral; its cloister is finished only in 1448",
       "1 Mayıs 1298: Gotik katedralin yapımı başlar; avlusu ancak 1448'de tamamlanır"),
     pop=30000, cam=(41.3838, 2.1766, 1.4)),
 seg(1329, 1347, 11, MED, BCN, T("Santa Maria del Mar", "Santa Maria del Mar"),
     T("1329: La Ribera starts Santa Maria del Mar. Soon a disaster will stunt the city for 200 years.",
       "1329: La Ribera, Santa Maria del Mar'a başlar. Yakında bir felaket kenti 200 yıl küçük tutacak."),
     pop=30000, cam=(41.3836, 2.1810, 1.4)),
 seg(1348, 1367, 11, MED, BCN, T("1348", "1348"),
     T("1348: the Black Death reaches Barcelona; for two centuries the city will not regain its size",
       "1348: Kara Ölüm Barselona'ya ulaşır; kent iki yüzyıl boyunca eski büyüklüğüne dönemez"),
     pop=30000, cam=(41.3830, 2.1780, 2.2)),
 seg(1368, 1439, 11, MED, BCN, T("The Raval Wall", "Raval Suru"),
     T("1368–1389: a new wall takes in the Raval's fields, and royal shipyards rise at the Drassanes",
       "1368–1389: yeni sur Raval'ın tarlalarını içine alır; Drassanes'te kraliyet tersaneleri yükselir"),
     pop=30000, cam=(41.3800, 2.1720, 2.4)),
 seg(1440, 1473, 10, MED, BCN, T("A Stream Becomes a Street", "Dere Sokak Oluyor"),
     T("1440: the Rambla's stream is sent outside the walls, and its dry bed slowly becomes a street",
       "1440: Rambla deresi surların dışına çevrilir; kuru yatağı yavaş yavaş bir sokağa dönüşür"),
     pop=PI(1440, 1473), cam=(41.3815, 2.1730, 1.6)),
 seg(1474, 1639, 10, EARLY, BCN, T("An Artificial Harbour", "Yapay Bir Liman"),
     T("1474: work begins on the Santa Creu mole, the start of Barcelona's man-made harbour",
       "1474: Santa Creu mendireğinin yapımı başlar; Barselona'nın yapay limanı böyle doğar"),
     pop=PI(1474, 1639), cam=(41.3790, 2.1800, 2.6)),
 seg(1640, 1651, 11, EARLY, BCN, T("The Reapers' War", "Orakçılar Savaşı"),
     T("1640: on Corpus Christi the reapers rise, and Catalonia revolts against the king for 11 years",
       "1640: Kutsal Beden bayramında orakçılar ayaklanır; Katalonya 11 yıl krala karşı başkaldırır"),
     pop=PI(1640, 1651), cam=(41.3830, 2.1760, 3.0), chapter=T("Revolts and Sieges", "İsyanlar ve Kuşatmalar")),
 seg(1652, 1700, 10, EARLY, BCN, T("A Dike to an Islet", "Adacığa Bir Set"),
     T("Harbour works join the islet of Maians to the shore; the sea behind it slowly turns to land",
       "Liman çalışmaları Maians adacığını kıyıya bağlar; arkasındaki deniz yavaş yavaş karaya dönüşür"),
     pop=PI(1652, 1700), cam=(41.3800, 2.1840, 2.6)),
 seg(1701, 1713.5, 10, EARLY, BCN, T("A War for the Crown", "Taç İçin Bir Savaş"),
     T("1701: the War of the Spanish Succession begins. It will end at these walls.",
       "1701: İspanya Veraset Savaşı başlar. Bu surların önünde sona erecek."),
     pop=PI(1701, 1713.5), cam=(41.3840, 2.1760, 3.2)),
 seg(1713.5, 1714.69, 13, EARLY, BCN, T("The Long Siege", "Uzun Kuşatma"),
     T("July 1713: Bourbon troops besiege Barcelona; it holds out for 14 months under bombardment",
       "Temmuz 1713: Bourbon birlikleri Barselona'yı kuşatır; kent bombardıman altında 14 ay direnir"),
     pop=PI(1713.5, 1714.69), cam=(41.3850, 2.1760, 3.2), chapter=T("1714", "1714")),
 seg(1714.7, 1753, 12, EARLY, BCN, T("11 September 1714", "11 Eylül 1714"),
     T("11 September 1714: the city falls; half of La Ribera is torn down to build a citadel",
       "11 Eylül 1714: kent düşer; bir iç kale yapmak için La Ribera'nın yarısı yıkılır"),
     pop=PI(1714.7, 1753), cam=(41.3865, 2.1850, 2.0)),
 seg(1754, 1786, 11, EARLY, BCN, T("Barceloneta", "Barceloneta"),
     T("1754: the first houses of Barceloneta rise on land that was sea until the 1600s",
       "1754: Barceloneta'nın ilk evleri 1600'lere kadar deniz olan topraklarda yükselir"),
     pop=PI(1754, 1786), cam=(41.3805, 2.1880, 1.8)),
 seg(1787, 1830, 7, EARLY, BCN, pop=PI(1787, 1830), cam=(41.3830, 2.1760, 3.2)),
 seg(1831, 1841, 10, C19, BCN, T("Steam and Cotton", "Buhar ve Pamuk"),
     T("1831: the Bonaplata factory brings steam power to Barcelona's textile mills",
       "1831: Bonaplata fabrikası Barselona'nın dokuma atölyelerine buhar gücünü getirir"),
     pop=PI(1831, 1841), cam=(41.3810, 2.1700, 2.8)),
 seg(1842, 1853, 11, C19, BCN, T("Guns on Montjuïc", "Montjuïc'teki Toplar"),
     T("Dec 1842: Espartero shells the city from Montjuïc. Within 12 years the walls start to fall.",
       "Aralık 1842: Espartero kenti Montjuïc'ten bombalatır. 12 yıl içinde surlar yıkılmaya başlar."),
     pop=PI(1842, 1853), cam=(41.3760, 2.1700, 3.6)),
 seg(1854, 1858, 11, C19, BCN, T("The Walls Come Down", "Surlar Yıkılıyor"),
     T("Summer 1854: demolition of the city walls begins; Barcelona can finally spread onto the plain",
       "1854 yazı: kent surlarının yıkımı başlar; Barselona nihayet ovaya yayılabilir"),
     pop=PI(1854, 1858), cam=(41.3850, 2.1720, 3.4), chapter=T("Walls Down, Grid Out", "Surlar Yıkılıyor, Izgara Yayılıyor")),
 seg(1859, 1868, 12, C19, BCN, T("Cerdà's Grid", "Cerdà'nın Izgarası"),
     T("1859: Ildefons Cerdà's plan is approved: a grid of blocks with cut corners across the plain",
       "1859: Ildefons Cerdà'nın planı onaylanır: ovaya köşeleri kesik adalardan bir ızgara"),
     pop=PI(1859, 1868), cam=(41.3900, 2.1650, 4.2)),
 seg(1869, 1881, 11, C19, BCN, T("The Citadel Goes", "İç Kale Gidiyor"),
     T("1869: the citadel is handed to the city and pulled down; in 1872 work on a park begins",
       "1869: iç kale kente devredilip yıkılır; 1872'de yerinde bir parkın yapımı başlar"),
     pop=PI(1869, 1881), cam=(41.3875, 2.1850, 2.2)),
 seg(1882, 1887, 11, C19, BCN, T("A Church Begins", "Bir Kilise Başlıyor"),
     T("19 March 1882: the first stone of the Sagrada Família is laid in the new grid",
       "19 Mart 1882: yeni ızgaranın içinde Sagrada Família'nın ilk taşı konur"),
     pop=PI(1882, 1887), cam=(41.4020, 2.1740, 1.8)),
 seg(1888, 1896, 12, C19, BCN, T("The 1888 Exposition", "1888 Sergisi"),
     T("1888: a World Exposition fills the old citadel site. Soon the city will swallow its neighbours.",
       "1888: Dünya Sergisi eski iç kale alanını doldurur. Yakında kent komşularını yutacak."),
     pop=PI(1888, 1896), cam=(41.3865, 2.1830, 2.4)),
 seg(1897, 1904, 12, C19, BCN, T("Six Towns Join", "Altı Kasaba Katılıyor"),
     T("1897: Gràcia, Sants, Les Corts, Sant Gervasi, Sant Martí and Sant Andreu become Barcelona",
       "1897: Gràcia, Sants, Les Corts, Sant Gervasi, Sant Martí ve Sant Andreu Barselona'ya katılır"),
     pop=PI(1897, 1904), cam=(41.4000, 2.1650, 8.0), chapter=T("Greater Barcelona", "Büyük Barselona")),
 seg(1905, 1908, 11, C20, BCN, T("Gaudí's City", "Gaudí'nin Kenti"),
     T("1900–1914: Gaudí builds Park Güell and Casa Milà; the Palau de la Música opens in 1908",
       "1900–1914: Gaudí, Park Güell'i ve Casa Milà'yı yapar; Palau de la Música 1908'de açılır"),
     pop=PI(1905, 1908), cam=(41.4020, 2.1620, 3.4)),
 seg(1909, 1923, 11, C20, BCN, T("Tragic Week", "Trajik Hafta"),
     T("July 1909: a general strike turns into the Tragic Week revolt, put down by the army",
       "Temmuz 1909: genel grev Trajik Hafta isyanına dönüşür; ordu isyanı bastırır"),
     pop=PI(1909, 1923), cam=(41.3850, 2.1720, 3.6)),
 seg(1924, 1928, 10, C20, BCN, T("A Million People", "Bir Milyon İnsan"),
     T("1924: the first Metro line opens; a wave of newcomers pushes the city towards a million",
       "1924: ilk metro hattı açılır; yeni gelenlerin dalgası kenti bir milyona doğru iter"),
     pop=PI(1924, 1928), cam=(41.3950, 2.1650, 7.0)),
 seg(1929, 1935, 12, C20, BCN, T("The 1929 Exposition", "1929 Sergisi"),
     T("1929: an International Exposition transforms Montjuïc, crowned by the Palau Nacional",
       "1929: Uluslararası Sergi Montjuïc'i dönüştürür; tepesinde Palau Nacional yükselir"),
     pop=PI(1929, 1935), cam=(41.3680, 2.1550, 2.4)),
 seg(1936, 1938.9, 11, C20, BCN, T("War", "Savaş"),
     T("1936: the Civil War begins; in March 1938 bombers strike the city for three days",
       "1936: İç Savaş başlar; Mart 1938'de uçaklar kenti üç gün boyunca bombalar"),
     pop=PI(1936, 1938.9), cam=(41.3850, 2.1700, 4.0), chapter=T("War and Dictatorship", "Savaş ve Diktatörlük")),
 seg(1939, 1956, 11, C20, BCN, T("Under Franco", "Franco Döneminde"),
     T("26 January 1939: Nationalist troops take Barcelona; a dictatorship of nearly 40 years follows",
       "26 Ocak 1939: Milliyetçi birlikler Barselona'yı alır; 40 yıla yakın bir diktatörlük başlar"),
     pop=PI(1939, 1956), cam=(41.3900, 2.1650, 6.0)),
 seg(1957, 1969, 11, C20, BCN, T("Camp Nou", "Camp Nou"),
     T("24 September 1957: FC Barcelona's Camp Nou opens with room for 106,146 people",
       "24 Eylül 1957: FC Barcelona'nın Camp Nou stadı 106.146 kişilik kapasiteyle açılır"),
     pop=PI(1957, 1969), cam=(41.3850, 2.1350, 3.2)),
 seg(1970, 1978, 11, C20, BCN, T("A City of Newcomers", "Yeni Gelenlerin Kenti"),
     T("From the 1950s, migrants come for factories like SEAT; by 1981 the city has 1.75 million people",
       "1950'lerden itibaren SEAT gibi fabrikalara göçmenler gelir; 1981'de kentte 1,75 milyon kişi var"),
     pop=PI(1970, 1978), cam=(41.4000, 2.1550, 12.0)),
 seg(1979, 1985, 11, C20, BCN, T("Democracy Returns", "Demokrasi Dönüyor"),
     T("April 1979: the first elected mayor in 40 years. Soon the whole world will be watching.",
       "Nisan 1979: 40 yıl sonra ilk seçilmiş belediye başkanı. Yakında bütün dünya buraya bakacak."),
     pop=PI(1979, 1985), cam=(41.3830, 2.1770, 3.0)),
 seg(1986, 1991, 11, C20, BCN, T("The Olympic Bid", "Olimpiyat Adaylığı"),
     T("1986: Barcelona wins the 1992 Olympics; seafront factories and rail tracks are cleared away",
       "1986: Barselona 1992 Olimpiyatları'nı alır; sahildeki fabrikalar ve raylar kaldırılır"),
     pop=PI(1986, 1991), cam=(41.3900, 2.1950, 3.0), chapter=T("The Olympic City", "Olimpiyat Kenti")),
 seg(1992, 2003, 12, TODAY, BCN, T("Barcelona '92", "Barselona '92"),
     T("1992: the Olympic Games; new beaches, an Olympic Village and two 154 m towers line the sea",
       "1992: Olimpiyat Oyunları; kıyıda yeni plajlar, bir Olimpiyat Köyü ve 154 m'lik iki kule"),
     pop=PI(1992, 2003), cam=(41.3850, 2.1850, 3.6)),
 seg(2004, 2015, 11, TODAY, BCN, T("The Forum", "Forum"),
     T("2004: the Forum of Cultures reclaims the Besòs coast; the 144 m Torre Glòries opens in 2005",
       "2004: Kültürler Forumu Besòs kıyısını kazanır; 144 m'lik Torre Glòries 2005'te açılır"),
     pop=PI(2004, 2015), cam=(41.4060, 2.2050, 4.2)),
 seg(2016, 2025.1, 12, TODAY, BCN, T("Barcelona Today", "Bugünün Barselonası"),
     T("About 1.73 million people live in the city and around 5 million in the metropolitan region",
       "Kentte yaklaşık 1,73 milyon, metropol bölgesinde ise 5 milyon civarında kişi yaşar"),
     pop=PI(2016, 2025.1), cam=(41.3950, 2.1650, 16.0), chapter=T("Barcelona Today", "Bugünün Barselonası")),
 seg(2025.1, 2026, 16, TODAY, BCN, T("One Last Tower", "Son Bir Kule"),
     T("20 Feb 2026: the Sagrada Família's central tower reaches 172.5 m. It is still not finished.",
       "20 Şubat 2026: Sagrada Família'nın orta kulesi 172,5 m'ye ulaşır. Kilise hâlâ bitmedi."),
     pop=[P(2025.1), 1729963], cam=(41.4030, 2.1745, 2.6)),
]

# ------------------------------------------------------------------ geography of growth (≈ reconstructions, research.md)
BARKENO = oval((41.3828, 2.1772), 170, 130, n=12)
SUB_MED = MED_CITY   # medieval suburbs outside the Roman wall (holes: Roman city, Ribera east)
BARCEL_P = [(41.38300, 2.18480), (41.37450, 2.18650), (41.37300, 2.18950), (41.37900, 2.19300), (41.38450, 2.19500),
            (41.38500, 2.19000)]
CIUT_PARK = oval(CIUTADELLA, 350, 280, rot_deg=40, n=14)
MONTJUIC = [(41.36000, 2.15000), (41.37000, 2.14700), (41.37300, 2.16000), (41.37000, 2.17000), (41.36400, 2.17200),
            (41.35800, 2.16500)]
PG_PARK = oval(PARK_GUELL, 280, 180, n=12)
EIXAMPLE = [(41.37500, 2.14900), (41.38300, 2.14300), (41.39600, 2.15000), (41.39950, 2.16000), (41.40000, 2.16600),
            (41.40600, 2.17400), (41.40750, 2.18300), (41.40300, 2.18900), (41.39350, 2.18350), (41.39050, 2.18000),
            (41.39050, 2.17750), (41.38920, 2.17380), (41.38750, 2.17220), (41.38620, 2.17050), (41.38600, 2.16420),
            (41.38120, 2.16280), (41.37900, 2.16200)]
GREATER = [(41.36800, 2.12800), (41.38000, 2.11000), (41.39500, 2.10800), (41.40800, 2.12500), (41.42000, 2.14000),
           (41.43500, 2.15500), (41.44800, 2.17500), (41.45200, 2.19500), (41.43000, 2.20500), (41.41500, 2.21500),
           (41.40500, 2.21000), (41.39500, 2.20000), (41.38800, 2.19000), (41.37500, 2.16200), (41.36800, 2.14500)]
SW_TOWNS = [(41.34500, 2.06000), (41.37500, 2.06500), (41.38500, 2.09000), (41.37800, 2.12000), (41.36500, 2.13000),
            (41.35200, 2.12500), (41.34200, 2.09000)]
NE_TOWNS = [(41.43000, 2.19500), (41.45500, 2.18500), (41.47000, 2.21000), (41.46000, 2.25500), (41.44000, 2.24500),
            (41.42000, 2.22000)]
DELTA = [(41.31000, 2.03000), (41.34500, 2.02000), (41.36000, 2.06000), (41.34200, 2.09000), (41.32000, 2.08000)]
ZONA_FRANCA = [(41.34000, 2.13000), (41.35500, 2.12500), (41.36200, 2.14500), (41.35000, 2.15500)]
SEA_FACT = [(41.38700, 2.19300), (41.39300, 2.19000), (41.39800, 2.20300), (41.39200, 2.20600)]
POBLENOU_IND = [(41.39500, 2.18900), (41.40800, 2.19000), (41.41200, 2.20700), (41.39800, 2.20300)]
DIAG_MAR = [(41.40500, 2.21000), (41.41300, 2.20800), (41.41600, 2.21900), (41.40800, 2.22200)]
VILA_OL = SEA_FACT


def D(name, style, poly, frm, to, dens, grain, grow, **kw):
    d = {"name": name, "style": style, "poly": L(poly), "from": frm, "to": to, "density": dens, "grain_m": grain,
         "grow_from": list(grow)}
    d.update(kw); return d


PARKS = [L(CIUT_PARK), L(MONTJUIC), L(PG_PARK)]
districts = [
 D("Iberian Barkeno (≈)", "celtic", BARKENO, -250, -150, 0.45, 45, SANT_JAUME),
 D("Roman Barcino (≈)", "roman", ROMAN, -14, 40, 0.85, 40, SANT_JAUME, grid_deg=45, fade=[410, 500, 0.6]),
 D("Counts' city (≈)", "medieval", ROMAN, 820, 980, 0.85, 38, CATHEDRAL),
 D("Rebuilt after 985 (≈)", "medieval", ROMAN, 986.5, 1030, 0.9, 36, CATHEDRAL),
 D("Medieval suburbs (≈)", "medieval", SUB_MED, 1000, 1290, 0.8, 42, SMM, holes=[L(ROMAN), L(RIBERA_E)]),
 D("La Ribera, east (≈)", "medieval", RIBERA_E, 1050, 1250, 0.85, 40, SMM, fade=[1714.72, 1716, 0.0]),
 D("Raval fields and convents (≈)", "medieval", RAVAL_P, 1370, 1500, 0.3, 55, RAVAL),
 D("Raval built up (≈)", "stone", RAVAL_P, 1730, 1850, 0.8, 45, RAMBLA_MID),
 D("Barceloneta (≈)", "stone", BARCEL_P, 1754, 1800, 0.95, 34, BARCELONETA, grid_deg=45),
 D("Village of Sants (≈)", "medieval", oval(SANTS, 260, 200), 1000, 1100, 0.35, 55, SANTS),
 D("Village of Les Corts (≈)", "medieval", oval(LES_CORTS, 220, 180), 1000, 1100, 0.3, 55, LES_CORTS),
 D("Village of Sarrià (≈)", "medieval", oval(SARRIA, 260, 220), 1000, 1100, 0.35, 55, SARRIA),
 D("Village of Sant Gervasi (≈)", "medieval", oval(SANT_GERVASI, 220, 180), 1000, 1100, 0.3, 55, SANT_GERVASI),
 D("Village of Horta (≈)", "medieval", oval(HORTA, 240, 200), 965, 1050, 0.35, 55, HORTA),
 D("Village of Sant Andreu (≈)", "medieval", oval(SANT_ANDREU, 300, 240), 1000, 1100, 0.4, 55, SANT_ANDREU),
 D("Sant Martí de Provençals (≈)", "medieval", oval(SANT_MARTI, 220, 180), 1000, 1100, 0.3, 55, SANT_MARTI),
 D("Village of Gràcia (≈)", "stone", oval(GRACIA, 330, 280), 1700, 1850, 0.55, 50, GRACIA),
 D("Towns of the plain (≈)", "industrial", oval(SANTS, 650, 450, rot_deg=30), 1840, 1890, 0.5, 70, SANTS),
 D("Poblenou mills (≈)", "industrial", POBLENOU_IND, 1850, 1900, 0.55, 80, POBLENOU),
 D("Seafront factories (≈)", "industrial", SEA_FACT, 1850, 1885, 0.55, 75, (41.3920, 2.1980), fade=[1987, 1989, 0.0]),
 D("Eixample (≈)", "victorian", EIXAMPLE, 1860, 1930, 0.95, 42, (41.3880, 2.1650), grid_deg=45, holes=[L(CIUT_PARK)]),
 D("Born, rebuilt (≈)", "victorian", RIBERA_E, 1870, 1885, 0.8, 45, RIBERA),
 D("Annexed towns grow (≈)", "victorian", GREATER, 1897, 1960, 0.65, 45, GRACIA,
   holes=[L(EIXAMPLE), L(MED_CITY), L(RAVAL_P)] + PARKS),
 D("Postwar estates (≈)", "modern", GREATER, 1950, 1980, 0.5, 65, (41.4350, 2.1750),
   holes=[L(EIXAMPLE), L(MED_CITY), L(RAVAL_P), L(oval(GRACIA, 900, 700))] + PARKS),
 D("L'Hospitalet and Cornellà (≈)", "modern", SW_TOWNS, 1950, 1990, 0.6, 80, (41.3600, 2.1100)),
 D("Badalona and Santa Coloma (≈)", "modern", NE_TOWNS, 1950, 1990, 0.6, 80, (41.4400, 2.2100)),
 D("Llobregat delta (≈)", "suburb", DELTA, 1965, 2010, 0.45, 120, (41.3400, 2.0700)),
 D("Zona Franca industry (≈)", "industrial", ZONA_FRANCA, 1955, 1985, 0.45, 130, (41.3500, 2.1400)),
 D("Vila Olímpica (≈)", "modern", VILA_OL, 1989, 1992, 0.7, 80, (41.3900, 2.1990), grid_deg=45),
 D("22@ towers (≈)", "highrise", POBLENOU_IND, 2000, 2020, 0.2, 130, (41.4030, 2.1950)),
 D("Diagonal Mar (≈)", "highrise", DIAG_MAR, 2000, 2012, 0.35, 130, (41.4100, 2.2150)),
]


def lm(t, en, tr, at, built, size, removed=None, **kw):
    d = {"type": t, "name": T(en, tr), "at": list(at), "built": built, "size_m": size, "rise_s": kw.pop("rise_s", 5)}
    if removed is not None: d["removed"] = removed
    d.update(kw); return d


landmarks = [
 lm("temple", "Temple of Augustus", "Augustus Tapınağı", TEMPLE, 0, [35, 18, 16], removed=600, scale=1.4,
    colors={"wall": "#e2d8c2"}),
 lm("cathedral", "Barcelona Cathedral", "Barselona Katedrali", CATHEDRAL, 1298.33, [90, 40, 54], rot_deg=-45, rise_s=12,
    colors={"wall": "#cfc2a6", "roof": "#6e6456"}),
 lm("church", "Santa Maria del Mar", "Santa Maria del Mar", SMM, 1329, [80, 35, 40], rot_deg=-45, rise_s=10,
    colors={"wall": "#d4c4a2"}),
 lm("box", "Royal Shipyards", "Kraliyet Tersaneleri", DRASSANES, 1378, [120, 70, 14], rot_deg=45,
    colors={"wall": "#c9b48e"}),
 lm("castle", "Montjuïc Castle", "Montjuïc Kalesi", MONTJUIC_C, 1694, [170, 140, 16], scale=1.2, colors={"wall": "#b9a67f"}),
 lm("fort", "Citadel", "İç Kale", (41.38780, 2.18900), 1715, [420, 360, 12], removed=1869.3, rot_deg=40,
    colors={"wall": "#a99878"}),
 lm("box", "Gran Teatre del Liceu", "Liceu Opera Binası", LICEU, 1847.25, [60, 40, 22], rot_deg=45, colors={"wall": "#d8c9ad"}),
 lm("cathedral", "Sagrada Família", "Sagrada Família", SAGRADA, 1882.21, [110, 60, 100], rot_deg=45, rise_s=60,
    colors={"wall": "#c8b48e", "roof": "#a38d66"}),
 lm("spire_tower", "Tower of Jesus Christ", "İsa Mesih Kulesi", SAGRADA, 2025.2, [24, 24, 172.5], rise_s=12,
    colors={"wall": "#cdbd9a"}),
 lm("column", "Columbus Monument", "Kolomb Anıtı", COLUMBUS, 1888, [8, 8, 60], scale=1.4, colors={"wall": "#6d6a64"}),
 lm("box", "Arc de Triomf", "Zafer Takı", ARC, 1888.38, [30, 12, 30], rot_deg=-45, colors={"wall": "#b5553c"}),
 lm("box", "Palau de la Música", "Palau de la Música", PALAU_MUS, 1908.1, [50, 40, 24], colors={"wall": "#c4704e"}),
 lm("box", "Casa Milà", "Casa Milà", MILA, 1910, [80, 60, 30], rot_deg=45, colors={"wall": "#e4dccb"}),
 lm("box", "Hospital de Sant Pau", "Sant Pau Hastanesi", SANT_PAU, 1905, [320, 260, 18], rot_deg=45, rise_s=20,
    colors={"wall": "#c0674a"}),
 lm("church", "Sagrat Cor", "Sagrat Cor", TIBIDABO, 1952, [60, 70, 40], scale=1.4, colors={"wall": "#d9d3c6"}),
 lm("palace", "Palau Nacional", "Palau Nacional", PALAU_NAC, 1929.3, [150, 90, 45], colors={"wall": "#ddd2bb"}),
 lm("stadium", "Montjuïc stadium", "Montjuïc Stadı", ESTADI, 1929.38, [240, 180, 28], colors={"wall": "#d6cdb8"}),
 lm("stadium", "Camp Nou", "Camp Nou", CAMP_NOU, 1957.73, [250, 210, 48], colors={"wall": "#9c4a55"}),
 lm("skyscraper", "Torre Mapfre", "Mapfre Kulesi", MAPFRE, 1992, [40, 40, 154], colors={"wall": "#a8b6bf"}),
 lm("skyscraper", "Hotel Arts", "Hotel Arts", ARTS, 1994, [40, 40, 154], colors={"wall": "#8c9094"}),
 lm("box", "Forum building", "Forum Binası", FORUM, 2004.3, [180, 160, 25], colors={"wall": "#3e5a7a"}),
 lm("spire_tower", "Torre Glòries", "Torre Glòries", GLORIES, 2005.45, [45, 45, 144], colors={"wall": "#5a8fb8"}),
]

walls = [
 {"name": "Roman wall (≈)", "path": L(ROMAN_PATH), "built": -10, "removed": 300, "height": "low", "towers_m": 120},
 {"name": "Late Roman wall (≈)", "path": L(ROMAN_PATH), "built": 300, "removed": 1500, "height": "high", "towers_m": 19},
 {"name": "Wall of 1285 (≈)", "path": L(W1285), "built": 1285, "removed": 1854.5, "height": "mid", "towers_m": 70},
 {"name": "Sea wall (≈)", "path": L(SEA_WALL), "built": 1360, "removed": 1868.5, "height": "mid", "towers_m": 90},
 {"name": "Raval wall (≈)", "path": L(RAVAL_WALL), "built": 1368, "removed": 1854.5, "height": "mid", "towers_m": 80},
 {"name": "Citadel (≈)", "path": L(CITADEL + [CITADEL[0]]), "built": 1715, "removed": 1869.3, "height": "high",
  "towers_m": 160, "moat": True, "double_side": -1},
]

roads = [
 {"name": "La Rambla", "path": L([PL_CAT, (41.38050, 2.17360), COLUMBUS]), "from": 1440, "kind": "road", "width_m": 30},
 {"name": "Avinguda Diagonal (≈)", "path": L([(41.3850, 2.1250), (41.3950, 2.1500), (41.4030, 2.1890), (41.4120, 2.2200)]),
  "from": 1890, "kind": "avenue", "width_m": 50},
 {"name": "Gran Via (≈)", "path": L([(41.3750, 2.1490), (41.3860, 2.1660), (41.4030, 2.1890), (41.4250, 2.2150)]),
  "from": 1880, "kind": "avenue", "width_m": 50},
 {"name": "Barcelona–Mataró railway (≈)", "path": L([(41.3845, 2.1845), (41.3950, 2.2020), (41.4150, 2.2250),
  (41.4500, 2.2550)]), "from": 1848, "to": 1990, "kind": "rail", "width_m": 14},
 {"name": "Ronda del Litoral (≈)", "path": L([(41.3740, 2.1780), (41.3850, 2.1950), (41.4050, 2.2150)]),
  "from": 1992, "kind": "motorway", "width_m": 30},
]


def lab(en, tr, at, frm=None, to=None, kind="place", now=None, lift=None):
    d = {"text": T(en, tr), "at": list(at), "kind": kind}
    if frm is not None: d["from"] = frm
    if to is not None: d["to"] = to
    if now: d["now"] = T(*now)
    if lift: d["lift_m"] = lift
    return d


labels = [
 lab("MEDITERRANEAN SEA", "AKDENİZ", (41.3700, 2.2050), kind="water", frm=-250),
 lab("Tàber hill", "Tàber tepesi", SANT_JAUME, -250, -16),
 lab("Montjuïc", "Montjuïc", (41.3640, 2.1600), -250, 409, kind="region"),
 lab("Mount Taber", "Taber Tepesi", SANT_JAUME, -15, 49, now=("Plaça de Sant Jaume", "Plaça de Sant Jaume")),
 lab("Temple of Augustus", "Augustus Tapınağı", TEMPLE, 50, 249, now=("4 columns in Carrer Paradís", "Carrer Paradís'teki 4 sütun"), lift=25),
 lab("Roman burial road", "Roma mezar yolu", NECRO, 50, 249, now=("Plaça de la Vila de Madrid", "Plaça de la Vila de Madrid")),
 lab("Praetoria gate", "Praetoria kapısı", PLACA_NOVA, 250, 409, now=("Plaça Nova", "Plaça Nova")),
 lab("Sea Gate", "Deniz Kapısı", REGOMIR, 410, 716, now=("Pati Llimona, Carrer Regomir", "Pati Llimona, Carrer Regomir")),
 lab("Rambla stream", "Rambla deresi", RAMBLA_MID, 1285, 1297, now=("La Rambla", "La Rambla")),
 lab("Cathedral", "Katedral", CATHEDRAL, 1298, 1328, lift=60),
 lab("Santa Maria del Mar", "Santa Maria del Mar", SMM, 1329, 1347, lift=45),
 lab("La Ribera", "La Ribera", RIBERA, 1329, 1347),
 lab("Raval", "Raval", RAVAL, 1368, 1439),
 lab("Old shipyard", "Eski tersane", PLA_PALAU, 1368, 1439, now=("Pla de Palau", "Pla de Palau")),
 lab("Royal Shipyards", "Kraliyet Tersaneleri", DRASSANES, 1378, 1439, lift=20),
 lab("La Rambla", "La Rambla", RAMBLA_MID, 1440, 1473),
 lab("Islet of Maians", "Maians adacığı", (41.3780, 2.1895), 1652, 1700, now=("Barceloneta", "Barceloneta")),
 lab("Citadel", "İç Kale", (41.38780, 2.18900), 1714.7, 1753, now=("Parc de la Ciutadella", "Parc de la Ciutadella")),
 lab("Barceloneta", "Barceloneta", BARCELONETA, 1754, 1786),
 lab("Montjuïc Castle", "Montjuïc Kalesi", MONTJUIC_C, 1842, 1853, lift=25),
 lab("Eixample", "Eixample", EIXAMPLE_C, 1859, 1868),
 lab("Citadel arsenal", "İç kale cephaneliği", CIUTADELLA, 1869, 1881, now=("Parliament of Catalonia", "Katalonya Parlamentosu")),
 lab("Sagrada Família", "Sagrada Família", SAGRADA, 1882, 1887, lift=60),
 lab("Arc de Triomf", "Zafer Takı", ARC, 1888, 1896, lift=35),
 lab("Columbus Monument", "Kolomb Anıtı", COLUMBUS, 1888, 1896, lift=70),
 lab("Gràcia", "Gràcia", GRACIA, 1897, 1904), lab("Sants", "Sants", SANTS, 1897, 1904),
 lab("Sant Andreu", "Sant Andreu", SANT_ANDREU, 1897, 1904), lab("Les Corts", "Les Corts", LES_CORTS, 1897, 1904),
 lab("Park Güell", "Park Güell", PARK_GUELL, 1905, 1908),
 lab("Casa Milà", "Casa Milà", MILA, 1905, 1908, lift=35),
 lab("Palau Nacional", "Palau Nacional", PALAU_NAC, 1929, 1935, lift=55),
 lab("Camp Nou", "Camp Nou", CAMP_NOU, 1957.7, 1969, lift=55),
 lab("Seafront factories", "Sahildeki fabrikalar", (41.3920, 2.1990), 1986, 1991, now=("Vila Olímpica", "Vila Olímpica")),
 lab("Olympic Village", "Olimpiyat Köyü", (41.3920, 2.1990), 1992, 2003),
 lab("Hotel Arts", "Hotel Arts", ARTS, 1994, 2003, lift=165),
 lab("Torre Glòries", "Torre Glòries", GLORIES, 2005.5, 2015, lift=155),
 lab("Forum", "Forum", FORUM, 2004, 2015),
 lab("Sagrada Família", "Sagrada Família", SAGRADA, 2025.1, 2026, lift=185),
 # today's districts
 lab("Gothic Quarter", "Gotik Mahalle", CATHEDRAL, 2016, 2025.1),
 lab("Raval", "Raval", RAVAL, 2016, 2025.1), lab("Barceloneta", "Barceloneta", BARCELONETA, 2016, 2025.1),
 lab("Eixample", "Eixample", EIXAMPLE_C, 2016, 2025.1), lab("Gràcia", "Gràcia", GRACIA, 2016, 2025.1),
 lab("Sants", "Sants", SANTS, 2016, 2025.1), lab("Les Corts", "Les Corts", LES_CORTS, 2016, 2025.1),
 lab("Sarrià", "Sarrià", SARRIA, 2016, 2025.1), lab("Horta", "Horta", HORTA, 2016, 2025.1),
 lab("Sant Andreu", "Sant Andreu", SANT_ANDREU, 2016, 2025.1), lab("Poblenou", "Poblenou", POBLENOU, 2016, 2025.1),
]

YEARS = 2026 + 250 - 1   # no year 0
city = {
 "slug": "barcelona", "seed": 1714, "long_ok": True,
 "name": T("Barcelona", "Barselona"),
 "intro": T("", ""), "intro_seconds": 3,
 "cold_open": {"seconds": 7, "hold": 4.5,
               "kicker": T("One church here has been under construction for 144 years",
                           "Buradaki bir kilisenin inşaatı 144 yıldır sürüyor"),
               "camera": {"center": [41.3950, 2.1720], "dist_km": 11.0}},
 "people_notes": True,
 "closing_question": T("When did your family's story in Barcelona begin?", "Ailenizin Barselona hikâyesi hangi yıl başladı?"),
 "music": {"style": "eras"},
 "geo": {"bbox": [41.25, 1.95, 41.55, 2.35], "cell_m": 100, "core_bbox": [41.355, 2.125, 41.420, 2.215],
         "core_cell_m": 30, "rivers_keep": ["Llobregat", "Besòs"], "lakes_from": 1900},
 "view": {"azimuth_deg": 0, "pitch_deg": 46, "fov": 34},
 "render": {"vertical_exaggeration": 1.5},
 "segments": S,
 "districts": districts,
 "walls": walls, "roads": roads, "bridges": [], "landmarks": landmarks,
 "timed_water": [{"name": "Barceloneta land (≈)", "fill": True, "from": -250, "to": 1700, "poly": L(BARCEL_P)}],
 "fires": [],
 "camps": [{"poly": L(oval((41.3870, 2.1730), 380, 160, rot_deg=-30, n=12)), "from": 985.5, "to": 985.55, "count": 120},
           {"poly": L(oval((41.3925, 2.1780), 700, 250, rot_deg=-25, n=12)), "from": 1713.5, "to": 1714.69, "count": 220}],
 "smoke": [{"at": list(CATHEDRAL), "from": 985.5, "to": 985.7, "scale": 1.0},
           {"at": [41.3870, 2.1830], "from": 1714.3, "to": 1714.69, "scale": 1.2},
           {"at": [41.3840, 2.1760], "from": 1842.9, "to": 1843.2, "scale": 0.9},
           {"at": [41.3830, 2.1760], "from": 1938.2, "to": 1938.3, "scale": 1.0}],
 "open_spaces": [{"name": "Parc de la Ciutadella (≈)", "poly": L(CIUT_PARK)}, {"name": "Montjuïc (≈)", "poly": L(MONTJUIC)},
                 {"name": "Park Güell (≈)", "poly": L(PG_PARK)}],
 "labels": labels,
 "youtube": {
  "title": T("How a Tiny Roman Colony Became Barcelona (3D Timelapse)",
             "Küçücük Bir Roma Kolonisi Nasıl Barselona Oldu? (3D Timelapse)"),
  "description": T(
   "Around 15–10 BC Augustus founded Barcino, a walled colony of about 10 hectares on a low hill by the sea. Watch it grow "
   "from Iberian Barkeno and Roman Barcino with its temple and towers to the Gothic court of Ataulf, al-Andalus, the "
   "Frankish county and Almanzor's attack of 985. Then the medieval walls, the cathedral and Santa Maria del Mar, the Black "
   "Death, the Rambla stream turned into a street, the harbour, the sieges of 1652 and 1714, the citadel and Barceloneta; "
   "steam mills, the fall of the walls in 1854, Cerdà's grid, the Sagrada Família, the Expositions of 1888 and 1929, six "
   "towns joining the city, the Civil War, Camp Nou, the 1992 Olympics and the Forum — up to about 1.73 million people in "
   "the city and around 5 million in the metropolitan region today, with the year and the population on screen.",
   "MÖ 15–10 civarında Augustus, denize yakın alçak bir tepede yaklaşık 10 hektarlık surlu bir koloni olan Barcino'yu kurdu. "
   "İber Barkeno'sundan, tapınağı ve kuleleriyle Roma Barcino'suna, Ataulf'un Got sarayına, Endülüs'e, Frank kontluğuna ve "
   "Mansur'un 985 saldırısına uzanan büyümeyi izleyin. Ardından Orta Çağ surları, katedral ve Santa Maria del Mar, Kara Ölüm, "
   "sokağa dönüşen Rambla deresi, liman, 1652 ve 1714 kuşatmaları, iç kale ve Barceloneta; buharlı fabrikalar, 1854'te "
   "yıkılan surlar, Cerdà'nın ızgarası, Sagrada Família, 1888 ve 1929 sergileri, kente katılan altı kasaba, İç Savaş, Camp "
   "Nou, 1992 Olimpiyatları ve Forum — bugün kentte yaşayan yaklaşık 1,73 milyon, metropol bölgesinde 5 milyon civarında "
   "kişiye kadar; yıl ve nüfus ekranda."),
  "tags": ["barcelona history", "history of barcelona", "barcino", "3d timelapse", "city evolution", "how barcelona grew",
           "barcelona timelapse", "sagrada familia", "eixample", "cerda plan", "catalonia history", "urban history"],
  "hashtags": ["#Barcelona", "#History", "#Timelapse"],
  "playlist": T("Cities of Europe", "Avrupa Şehirleri"),
  "thumb": {"line1": T("Barcelona", "Barselona"), "line2": T("250 BC → TODAY", "MÖ 250 → BUGÜN"),
            "line3": T("From a tiny Roman colony to a metropolis", "Minik bir Roma kolonisinden metropole"),
            "extra": "&pitch=34&cam=41.3860,2.1760,3.4", "style": "v3", "before_year": 1300,
            "hook": T("From a tiny Roman colony", "Bir Roma kolonisinden")},
 },
 "sources": [],
}
total = sum(s_["seconds"] for s_ in S) + city["cold_open"]["seconds"]
mins = round(total / 60)
city["intro"] = T(f"{YEARS:,} Years in {mins} Minutes", f"{mins} Dakikada {YEARS:,} Yıl".replace(",", "."))
city["sources"] = json.load(open(os.path.join(HERE, "_sources.json")))
json.dump(city, open(os.path.join(HERE, "city.json"), "w"), ensure_ascii=False, indent=1)
print("segments", len(S), "duration", total, "s =", f"{int(total) // 60}:{int(total) % 60:02d}", "roman ha", round(area_ha(ROMAN), 1))
