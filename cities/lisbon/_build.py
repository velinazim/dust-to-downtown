"""Builds cities/lisbon/city.json. Every date/figure is from research.md (sources listed there and in _sources.json).
Run: python3 cities/lisbon/_build.py
Landmark points are Wikipedia/Wikiwand/GeoNames coordinates where research.md says so; walls, districts and the few
points marked ≈ are simplified reconstructions placed next to sourced points."""
import json, math, os

T = lambda en, tr: {"en": en, "tr": tr}
HERE = os.path.dirname(os.path.abspath(__file__))
LAT0 = 38.72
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
CASTLE = (38.71438, -9.13350)       # GeoNames
SE = (38.70972, -9.13306)           # Lisbon Cathedral (Wikiwand, 38°42′35″N 9°07′59″W)
THEATRE = (38.71048, -9.13242)      # Roman theatre (Waymarking, user page; 150 m from the Sé, consistent with the address)
ARCH = (38.7084, -9.1368)           # Rua Augusta Arch (Wikiwand)
PRACA = (38.7075, -9.1366)          # ≈ centre of Praça do Comércio: 175 m square south of the arch
ROSSIO = (38.71389, -9.13944)       # WP
CARMO = (38.71222, -9.14000)        # WP
SJUSTA = (38.71222, -9.13944)       # Wikiwand
ROSSIO_STN = (38.71472, -9.14222)   # WP
ENGRACIA = (38.715, -9.125)         # WP (low precision)
ESTRELA = (38.71306, -9.16056)      # Wikiwand
AQUEDUCT = (38.72889, -9.16917)     # WP main coordinate
JERONIMOS = (38.69778, -9.20611)    # WP
BELEM_T = (38.69167, -9.21611)      # WP
PADRAO = (38.69361, -9.20572)       # Wikiwand
MAAT = (38.69591, -9.19464)         # Wikiwand
BRIDGE_C = (38.68917, -9.17694)     # 25 de Abril Bridge (Wikiwand, one point)
CRISTO = (38.67861, -9.17134)       # WP
CAMPO_P = (38.74250, -9.14528)      # WP
GULB = (38.73667, -9.15417)         # WP
LUZ54 = (38.753611, -9.182639)      # WP
LUZ = (38.7527, -9.1847)            # WP
ALVALADE_ST = (38.76111, -9.16083)  # WP
AIRPORT = (38.77417, -9.13417)      # Wikiwand
ORIENTE = (38.76778, -9.09917)      # Wikiwand
PN = (38.768, -9.094)               # Parque das Nações (Wikiwand)
VG_C = (38.762, -9.043)             # Vasco da Gama Bridge (WP, one point)

# ≈ points (no coordinates on the pages opened; placed from the sourced points above)
AV_S, AV_N = (38.7160, -9.1418), (38.7243, -9.1478)   # Avenida da Liberdade: 1.1 km NNW from the Rossio station
PASSEIO = (38.7185, -9.1435)                          # the old Passeio Público = south part of today's Avenida
CHIADO = (38.7108, -9.1418)
BAIXA = (38.7110, -9.1378)
ALFAMA = (38.7113, -9.1300)
MOURARIA = (38.7162, -9.1362)
BAIRRO_ALTO = (38.7125, -9.1458)

# ------------------------------------------------------------------ walls (≈ traced through sourced points)
MOORISH_W = [(38.7066, -9.1348), (38.7082, -9.1350), (38.7100, -9.1356), (38.7120, -9.1362), (38.7136, -9.1358), (38.7146, -9.1348)]
MOORISH_E = [(38.7144, -9.1318), (38.7128, -9.1306), (38.7108, -9.1302), (38.7090, -9.1305), (38.7075, -9.1306)]
FERN_W = [(38.7057, -9.1432), (38.7066, -9.1432), (38.7090, -9.1434), (38.7106, -9.1430), (38.7122, -9.1415), (38.7140, -9.1405),
          (38.7160, -9.1396), (38.7168, -9.1376), (38.7165, -9.1352), (38.7148, -9.1350)]
FERN_E = [(38.7146, -9.1316), (38.7160, -9.1308), (38.7161, -9.1282), (38.7151, -9.1257), (38.7136, -9.1242),
          (38.7118, -9.1236), (38.7105, -9.1234)]
MOORISH_CITY = MOORISH_W[::-1] + MOORISH_E[1:] + [(38.7066, -9.1325)]
FERN_CITY = [(38.7066, -9.1432), (38.7106, -9.1430), (38.7140, -9.1405), (38.7168, -9.1376), (38.7165, -9.1350),
             (38.7160, -9.1308), (38.7161, -9.1282), (38.7136, -9.1242), (38.7118, -9.1236), (38.7105, -9.1234), (38.7085, -9.1285),
             (38.7066, -9.1340), (38.7058, -9.1392)]


# ------------------------------------------------------------------ timeline
def seg(frm, to, sec, era, city, title=None, sub=None, pop=None, cam=None, chapter=None):
    d = {"from": frm, "to": to, "seconds": sec, "era": era, "city_name": city}
    if title: d["title"] = title; d["sub"] = sub
    if pop is not None: d["population"] = pop
    if cam: d["camera"] = {"center": [cam[0], cam[1]], "dist_km": cam[2]}
    if chapter: d["chapter"] = chapter
    return d


ANC = T("Phoenicians and Rome", "Fenikeliler ve Roma"); LATE = T("Late Antiquity", "Geç Antik Çağ")
MOOR = T("Moorish", "Endülüs"); MED = T("Medieval Kingdom", "Orta Çağ Krallığı"); DISC = T("Age of Discovery", "Keşifler Çağı")
EARLY = T("Early Modern", "Erken Modern"); QUAKE = T("Earthquake", "Deprem"); C19 = T("19th Century", "19. Yüzyıl")
C20 = T("20th Century", "20. Yüzyıl"); TODAY = T("Today", "Bugün")
OLI = T("Olisipo", "Olisipo"); ULI = T("Ulishbona", "Ulishbona"); USH = T("al-Ushbuna", "el-Üşbûne")
LIS = T("Lisbon", "Lizbon")

# Population counter = city of Lisbon (research.md "Population"). Anchors are sourced; values between them are
# log-interpolated. Roman: "around 30,000" (History of Lisbon). No figure 410–1372 (sources disagree wildly).
ANCH = [(1373, 35000), (1415, 55000), (1528, 70000), (1551, 114969), (1590, 120000), (1620, 143608), (1700, 140136),
        (1755, 191052), (1801, 169506), (1821, 195630), (1840, 154861), (1853, 166539), (1864, 178936), (1878, 202048),
        (1890, 301643), (1900, 350919), (1911, 435000), (1920, 485000), (1930, 591939), (1940, 694000), (1950, 783000),
        (1960, 801155), (1970, 769000), (1981, 807937), (1991, 663394), (2001, 564657), (2011, 545245), (2021, 545796),
        (2024, 575739), (2026, 575739)]


def P(y):
    for (y0, p0), (y1, p1) in zip(ANCH, ANCH[1:]):
        if y0 <= y <= y1:
            u = (y - y0) / (y1 - y0); v = math.exp(math.log(p0) + (math.log(p1) - math.log(p0)) * u)
            return int(round(v, -2 if v < 100000 else -3))
    raise ValueError(y)


PI = lambda a, b: [P(a), P(b)]
S = [
 seg(-800, -206, 12, ANC, OLI, T("Phoenician Traders", "Fenikeli Tüccarlar"),
     T("8th century BC: Phoenician traders settle on the hill above the Tagus, by today's cathedral",
       "MÖ 8. yüzyıl: Fenikeli tüccarlar Tejo'ya bakan tepede yaşar; bugün katedral orada durur"),
     cam=(38.7115, -9.1335, 3.0), chapter=T("Phoenicians and Rome", "Fenikeliler ve Roma")),
 seg(-205, -139, 11, ANC, OLI, T("Rome Arrives", "Roma Geliyor"),
     T("205 BC: Roman armies, at war with Carthage, occupy Olissipo on the Tagus",
       "MÖ 205: Kartaca ile savaşan Roma orduları Tejo kıyısındaki Olissipo'yu ele geçirir"),
     cam=(38.7118, -9.1340, 2.8)),
 seg(-138, -31, 11, ANC, OLI, T("Brutus Walls the Hill", "Brutus Tepeyi Surla Çevirir"),
     T("138 BC: Decimus Junius Brutus brings Olissipo into the Empire and fortifies it",
       "MÖ 138: Decimus Junius Brutus, Olissipo'yu İmparatorluğa katar ve tahkim eder"),
     cam=(38.7120, -9.1338, 2.6)),
 seg(-30, 53, 11, ANC, OLI, T("Felicitas Julia Olisipo", "Felicitas Julia Olisipo"),
     T("Under Augustus the Roman town of Felicitas Julia Olisipo builds a theatre on the hillside",
       "Augustus döneminde Roma kenti Felicitas Julia Olisipo yamaca bir tiyatro yapar"),
     pop=30000, cam=(38.7105, -9.1328, 1.8)),
 seg(54, 409, 11, ANC, OLI, T("A Roman Port", "Bir Roma Limanı"),
     T("The theatre is remodelled under Nero; around 30,000 people live in Roman Olisipo",
       "Tiyatro Neron döneminde yenilenir; Roma Olisipo'sunda yaklaşık 30.000 kişi yaşar"),
     pop=30000, cam=(38.7110, -9.1335, 2.6)),
 seg(410, 710, 11, LATE, ULI, T("Sacked and Conquered", "Yağma ve Fetih"),
     T("419: the Visigoth king Wallia sacks the city; Suebi, then Visigoths, rule it for 300 years",
       "419: Vizigot kralı Wallia kenti yağmalar; 300 yıl önce Süevler, sonra Vizigotlar yönetir"),
     cam=(38.7118, -9.1340, 3.0), chapter=T("Goths and Moors", "Gotlar ve Endülüs")),
 seg(711, 843, 11, MOOR, USH, T("The Moors Arrive", "Endülüs Dönemi Başlıyor"),
     T("Early 700s: Umayyad armies take the city; it becomes al-Ushbuna of al-Andalus",
       "700'lerin başı: Emevi orduları kenti alır; kent Endülüs'ün el-Üşbûne'si olur"),
     cam=(38.7120, -9.1335, 2.8)),
 seg(844, 984, 11, MOOR, USH, T("Vikings at the Gates", "Kapıdaki Vikingler"),
     T("844: Viking ships besiege the city for 13 days, then sail away",
       "844: Viking gemileri kenti 13 gün kuşatır, sonra çekip gider"),
     cam=(38.7090, -9.1340, 4.0)),
 seg(985, 1092, 11, MOOR, USH, T("The Moorish Wall", "Endülüs Suru"),
     T("985: an inscription records repairs to the city wall around the hilltop citadel",
       "985: bir kitabe, tepedeki kalenin çevresindeki sur onarımlarını kaydeder"),
     cam=(38.7120, -9.1335, 2.0)),
 seg(1093, 1146, 11, MOOR, USH, T("Taken and Retaken", "El Değiştiren Kent"),
     T("1093: Alfonso VI of León takes the city; the Almoravids win it back the next year",
       "1093: Leon kralı VI. Alfonso kenti alır; Murabıtlar ertesi yıl geri kazanır"),
     cam=(38.7118, -9.1345, 2.6)),
 seg(1147, 1147.9, 12, MED, LIS, T("The Siege of 1147", "1147 Kuşatması"),
     T("1 July–25 October 1147: Afonso Henriques and northern crusaders besiege and take the city",
       "1 Temmuz–25 Ekim 1147: Afonso Henriques ve kuzeyli Haçlılar kenti kuşatıp alır"),
     cam=(38.7125, -9.1350, 2.4), chapter=T("Capital of Portugal", "Portekiz'in Başkenti")),
 seg(1148, 1255, 11, MED, LIS, T("A Cathedral on the Mosque", "Caminin Yerinde Katedral"),
     T("From 1147 the Sé cathedral rises on the site of the Great Mosque; Muslims move to the Mouraria",
       "1147'den itibaren Sé katedrali Ulu Cami'nin yerinde yükselir; Müslümanlar Mouraria'ya taşınır"),
     cam=(38.7115, -9.1340, 1.8)),
 seg(1256, 1289, 11, MED, LIS, T("Capital of Portugal", "Portekiz'in Başkenti"),
     T("1256: King Afonso III moves the capital of Portugal from Coimbra to Lisbon",
       "1256: Kral III. Afonso, Portekiz'in başkentini Coimbra'dan Lizbon'a taşır"),
     cam=(38.7115, -9.1350, 2.6)),
 seg(1290, 1372, 11, MED, LIS, T("University and Plague", "Üniversite ve Veba"),
     T("1290: King Denis founds a university here; in 1348 the Black Death kills about half the people",
       "1290: Kral Denis burada üniversite kurar; 1348'de Kara Ölüm halkın yarısına yakınını öldürür"),
     cam=(38.7110, -9.1360, 3.0)),
 seg(1373, 1383, 11, MED, LIS, T("The Fernandine Wall", "Fernando Suru"),
     T("1373: after a Castilian attack, King Ferdinand builds a new wall with 77 towers",
       "1373: Kastilya saldırısından sonra Kral Fernando 77 kuleli yeni bir sur yaptırır"),
     pop=PI(1373, 1383), cam=(38.7118, -9.1340, 2.8)),
 seg(1384, 1414, 11, MED, LIS, T("The Siege of 1384", "1384 Kuşatması"),
     T("1384: Castile besieges Lisbon; in 1385 Portugal defeats Castile at Aljubarrota",
       "1384: Kastilya Lizbon'u kuşatır; 1385'te Portekiz, Aljubarrota'da Kastilya'yı yener"),
     pop=PI(1384, 1414), cam=(38.7120, -9.1340, 3.2)),
 seg(1415, 1496, 11, DISC, LIS, T("Ships to Africa", "Afrika'ya Gemiler"),
     T("1415: Portugal captures Ceuta; by about 1460 its ships reach the Gulf of Guinea",
       "1415: Portekiz Septe'yi alır; 1460 civarında gemileri Gine Körfezi'ne ulaşır"),
     pop=PI(1415, 1496), cam=(38.7060, -9.1650, 6.5), chapter=T("Age of Discovery", "Keşifler Çağı")),
 seg(1497, 1500, 11, DISC, LIS, T("Vasco da Gama Sails", "Vasco da Gama Yola Çıkıyor"),
     T("1497: Vasco da Gama's crew prays at the Restelo chapel in Belém, then sails for India",
       "1497: Vasco da Gama'nın tayfası Restelo şapelinde dua eder, sonra Hindistan'a yelken açar"),
     pop=PI(1497, 1500), cam=(38.6960, -9.2060, 2.6)),
 seg(1501, 1513, 11, DISC, LIS, T("Jerónimos Monastery", "Jerónimos Manastırı"),
     T("6 January 1501: work begins on the Jerónimos Monastery at Belém, ordered by King Manuel I",
       "6 Ocak 1501: Kral I. Manuel'in buyruğuyla Belém'de Jerónimos Manastırı'nın yapımı başlar"),
     pop=PI(1501, 1513), cam=(38.6965, -9.2065, 2.0)),
 seg(1514, 1519.9, 11, DISC, LIS, T("Belém Tower", "Belém Kulesi"),
     T("c. 1514–1519: the 30 m Belém Tower is built on the riverbank at Belém",
       "y. 1514–1519: Belém'de nehir kıyısına 30 m'lik Belém Kulesi yapılır"),
     pop=PI(1514, 1519.9), cam=(38.6935, -9.2125, 2.0)),
 seg(1520, 1527, 11, DISC, LIS, T("The Palace on the River", "Nehir Kıyısındaki Saray"),
     T("Early 1500s: Manuel I builds the Ribeira Palace by the river, outside the old walls",
       "1500'lerin başı: I. Manuel eski surların dışında, nehir kıyısında Ribeira Sarayı'nı yaptırır"),
     pop=PI(1520, 1527), cam=(38.7090, -9.1380, 2.2)),
 seg(1528, 1579, 11, DISC, LIS, T("The Bairro Alto", "Bairro Alto"),
     T("16th century: the straight streets of the Bairro Alto spread up the hill outside the walls",
       "16. yüzyıl: Bairro Alto'nun düz sokakları surların dışında tepeye doğru yayılır"),
     pop=PI(1528, 1579), cam=(38.7115, -9.1420, 2.2)),
 seg(1580, 1639, 11, EARLY, LIS, T("Spanish Kings", "İspanyol Krallar"),
     T("1580: Philip II of Spain claims the throne; Portugal and Spain share kings until 1640",
       "1580: İspanya kralı II. Felipe tahtı alır; Portekiz ve İspanya 1640'a dek aynı kralı paylaşır"),
     pop=PI(1580, 1639), cam=(38.7110, -9.1390, 3.4), chapter=T("Kings and Gold", "Krallar ve Altın")),
 seg(1640, 1730, 11, EARLY, LIS, T("The Restoration", "Bağımsızlığın Yeniden Kazanılması"),
     T("1 December 1640: conspirators acclaim the Duke of Braganza as King John IV",
       "1 Aralık 1640: suikastçılar Braganza Dükü'nü Kral IV. João ilan eder"),
     pop=PI(1640, 1730), cam=(38.7100, -9.1380, 2.4)),
 seg(1731, 1755.8, 11, EARLY, LIS, T("The Aqueduct", "Su Kemeri"),
     T("1731–1748: the Águas Livres Aqueduct brings water to the city on arches up to 65 m high",
       "1731–1748: Águas Livres Su Kemeri, 65 m'ye varan kemerler üzerinden kente su getirir"),
     pop=PI(1731, 1755.8), cam=(38.7289, -9.1692, 1.8)),
 seg(1755.83, 1755.99, 13, QUAKE, LIS, T("1 November 1755", "1 Kasım 1755"),
     T("9:40 am, All Saints' Day: an earthquake, a tsunami and fires destroy most of Lisbon",
       "Sabah 9.40, Azizler Günü: deprem, tsunami ve yangınlar Lizbon'un büyük kısmını yok eder"),
     pop=PI(1755.83, 1755.99), cam=(38.7105, -9.1385, 2.6), chapter=T("The Great Earthquake", "Büyük Deprem")),
 seg(1756, 1774, 11, QUAKE, LIS, T("Pombal Rebuilds", "Pombal Yeniden Kuruyor"),
     T("Pombal's planners rebuild the Baixa on a grid, with timber frames built to resist earthquakes",
       "Pombal'ın ekibi Baixa'yı ızgara planla, depreme dayanıklı ahşap iskeletlerle yeniden kurar"),
     pop=PI(1756, 1774), cam=(38.7105, -9.1375, 1.8)),
 seg(1775, 1806, 11, QUAKE, LIS, T("Praça do Comércio", "Praça do Comércio"),
     T("1775: King José I's statue is unveiled in the new square on the site of the palace",
       "1775: Sarayın yerindeki yeni meydanda Kral I. José'nin heykeli açılır"),
     pop=PI(1775, 1806), cam=(38.7085, -9.1370, 1.6)),
 seg(1807, 1855, 11, C19, LIS, T("The French Invasion", "Fransız İşgali"),
     T("December 1807: French troops occupy Lisbon; British forces drive them out in 1808",
       "Aralık 1807: Fransız birlikleri Lizbon'u işgal eder; İngiliz kuvvetleri 1808'de onları çıkarır"),
     pop=PI(1807, 1855), cam=(38.7130, -9.1450, 4.5), chapter=T("Railways and Avenues", "Demiryolları ve Bulvarlar")),
 seg(1856, 1872, 11, C19, LIS, T("The First Railway", "İlk Demiryolu"),
     T("1856: Portugal's first railway line opens, from Lisbon to Carregado",
       "1856: Portekiz'in ilk demiryolu hattı Lizbon'dan Carregado'ya açılır"),
     pop=PI(1856, 1872), cam=(38.7150, -9.1350, 4.5)),
 seg(1873, 1878, 11, C19, LIS, T("The Arch of Rua Augusta", "Rua Augusta Kemeri"),
     T("1873: the triumphal arch is finished on Praça do Comércio, 118 years after the earthquake",
       "1873: Praça do Comércio'daki zafer takı, depremden 118 yıl sonra tamamlanır"),
     pop=PI(1873, 1878), cam=(38.7090, -9.1370, 1.4)),
 seg(1879, 1890, 11, C19, LIS, T("Avenida da Liberdade", "Avenida da Liberdade"),
     T("1879–1886: the old promenade gives way to the 90 m-wide Avenida da Liberdade",
       "1879–1886: eski gezinti yolunun yerine 90 m genişliğindeki Avenida da Liberdade açılır"),
     pop=PI(1879, 1890), cam=(38.7200, -9.1440, 2.4)),
 seg(1891, 1900, 11, C19, LIS, T("Rossio Station", "Rossio Garı"),
     T("May 1891: Rossio station opens at the end of a railway tunnel more than 2.9 km long",
       "Mayıs 1891: Rossio Garı, 2,9 km'yi aşan bir demiryolu tünelinin ucunda açılır"),
     pop=PI(1891, 1900), cam=(38.7150, -9.1420, 1.8)),
 seg(1901, 1909, 11, C20, LIS, T("The Santa Justa Lift", "Santa Justa Asansörü"),
     T("1902: the 45 m Santa Justa Lift starts carrying people from the Baixa up to Carmo",
       "1902: 45 m'lik Santa Justa Asansörü insanları Baixa'dan Carmo'ya taşımaya başlar"),
     pop=PI(1901, 1909), cam=(38.7125, -9.1395, 1.4), chapter=T("Republic and Dictatorship", "Cumhuriyet ve Diktatörlük")),
 seg(1910, 1929, 11, C20, LIS, T("The Republic", "Cumhuriyet"),
     T("5 October 1910: the monarchy falls; new avenues push the city north",
       "5 Ekim 1910: monarşi yıkılır; yeni bulvarlar kenti kuzeye doğru büyütür"),
     pop=PI(1910, 1929), cam=(38.7300, -9.1480, 5.5)),
 seg(1930, 1939, 11, C20, LIS, T("Planning the North", "Kuzeyin Planlanması"),
     T("1930s: Duarte Pacheco's plans lay out new districts; Monsanto park is created in 1934",
       "1930'lar: Duarte Pacheco'nun planları yeni semtler çizer; 1934'te Monsanto parkı kurulur"),
     pop=PI(1930, 1939), cam=(38.7350, -9.1650, 8.0)),
 seg(1940, 1941, 11, C20, LIS, T("The 1940 Exhibition", "1940 Sergisi"),
     T("23 June–2 December 1940: 3 million people visit the Portuguese World Exhibition at Belém",
       "23 Haziran–2 Aralık 1940: Belém'deki Portekiz Dünya Sergisi'ni 3 milyon kişi gezer"),
     pop=PI(1940, 1941), cam=(38.6965, -9.2060, 2.2)),
 seg(1942, 1958, 11, C20, LIS, T("Airport and Stadium", "Havalimanı ve Stadyum"),
     T("15 October 1942: Lisbon Airport opens; the first Estádio da Luz follows in 1954",
       "15 Ekim 1942: Lizbon Havalimanı açılır; ilk Estádio da Luz 1954'te onu izler"),
     pop=PI(1942, 1958), cam=(38.7550, -9.1550, 7.0)),
 seg(1959, 1965, 11, C20, LIS, T("Metro and Cristo Rei", "Metro ve Cristo Rei"),
     T("1959: the Cristo Rei statue is unveiled in May and the Metro opens on 29 December",
       "1959: Cristo Rei heykeli mayısta açılır, Metro 29 Aralık'ta hizmete girer"),
     pop=PI(1959, 1965), cam=(38.7000, -9.1600, 6.5)),
 seg(1966, 1973, 11, C20, LIS, T("The Bridge", "Köprü"),
     T("6 August 1966: the Salazar Bridge opens across the Tagus with a 1,013 m main span",
       "6 Ağustos 1966: Salazar Köprüsü, 1.013 m'lik ana açıklığıyla Tejo üzerinde açılır"),
     pop=PI(1966, 1973), cam=(38.6900, -9.1750, 4.0)),
 seg(1974, 1987, 11, C20, LIS, T("The Carnation Revolution", "Karanfil Devrimi"),
     T("25 April 1974: the army ends the dictatorship; the bridge is renamed 25 de Abril",
       "25 Nisan 1974: ordu diktatörlüğe son verir; köprünün adı 25 de Abril olur"),
     pop=PI(1974, 1987), cam=(38.7140, -9.1420, 2.4), chapter=T("Democracy", "Demokrasi")),
 seg(1988, 1997, 11, C20, LIS, T("The Chiado Fire", "Chiado Yangını"),
     T("25 August 1988: fire destroys 11 buildings in the Chiado; Álvaro Siza leads the rebuilding",
       "25 Ağustos 1988: yangın Chiado'da 11 binayı yok eder; yeniden yapımı Álvaro Siza yönetir"),
     pop=PI(1988, 1997), cam=(38.7110, -9.1410, 1.4)),
 seg(1998, 2002, 11, TODAY, LIS, T("Expo 98", "Expo 98"),
     T("1998: Expo 98 draws over 11 million visitors; the 17.2 km Vasco da Gama Bridge opens",
       "1998: Expo 98'i 11 milyondan fazla kişi gezer; 17,2 km'lik Vasco da Gama Köprüsü açılır"),
     pop=PI(1998, 2002), cam=(38.7650, -9.0800, 7.0), chapter=T("Lisbon Today", "Bugünün Lizbon'u")),
 seg(2003, 2015, 11, TODAY, LIS, T("New Stadiums", "Yeni Stadyumlar"),
     T("2003: the new Luz and José Alvalade stadiums open, ready for Euro 2004",
       "2003: yeni Luz ve José Alvalade stadyumları Euro 2004'e hazır olarak açılır"),
     pop=PI(2003, 2015), cam=(38.7560, -9.1720, 4.0)),
 seg(2016, 2023, 11, TODAY, LIS, T("MAAT", "MAAT"),
     T("October 2016: the MAAT museum of art and technology opens on the riverside at Belém",
       "Ekim 2016: MAAT sanat ve teknoloji müzesi Belém'de nehir kıyısında açılır"),
     pop=PI(2016, 2023), cam=(38.6970, -9.1950, 2.4)),
 seg(2024, 2026, 16, TODAY, LIS, T("Lisbon Today", "Bugünün Lizbon'u"),
     T("About 576,000 people in the city (2024) and some 3 million in the metropolitan area",
       "Kentte yaklaşık 576.000 kişi (2024), metropol alanında ise yaklaşık 3 milyon kişi yaşar"),
     pop=[575739, 575739], cam=(38.7250, -9.1500, 16.0)),
]

# ------------------------------------------------------------------ geography of growth (≈ reconstructions, research.md)
IRON = oval((38.7128, -9.1335), 220, 160, n=12)
MOOR_SUB_E = [(38.7128, -9.1306), (38.7140, -9.1280), (38.7125, -9.1262), (38.7100, -9.1268), (38.7090, -9.1300)]
MOOR_SUB_W = [(38.7082, -9.1352), (38.7120, -9.1364), (38.7140, -9.1385), (38.7115, -9.1400), (38.7075, -9.1385)]
BAIRRO = [(38.7098, -9.1438), (38.7152, -9.1428), (38.7158, -9.1478), (38.7102, -9.1492)]
CITY_1755 = [(38.7045, -9.1760), (38.7130, -9.1720), (38.7195, -9.1610), (38.7225, -9.1460), (38.7225, -9.1320),
             (38.7195, -9.1200), (38.7165, -9.1120), (38.7130, -9.1160), (38.7105, -9.1240), (38.7075, -9.1360),
             (38.7055, -9.1500), (38.7045, -9.1650)]
BELEM_V = oval((38.6965, -9.2045), 550, 260, n=12)
FIRE_1755 = [(38.7065, -9.1440), (38.7130, -9.1440), (38.7160, -9.1400), (38.7160, -9.1370), (38.7120, -9.1345),
             (38.7085, -9.1325), (38.7065, -9.1350)]
BAIXA_P = [(38.7072, -9.1394), (38.7136, -9.1402), (38.7140, -9.1368), (38.7075, -9.1342)]
C19_POLY = [(38.7020, -9.1830), (38.7150, -9.1790), (38.7260, -9.1660), (38.7300, -9.1500), (38.7300, -9.1340),
            (38.7270, -9.1200), (38.7230, -9.1060), (38.7170, -9.1030), (38.7120, -9.1120), (38.7060, -9.1380),
            (38.7030, -9.1600)]
AVENIDAS = [(38.7270, -9.1570), (38.7570, -9.1610), (38.7590, -9.1390), (38.7280, -9.1370)]
NORTH = [(38.7250, -9.2050), (38.7700, -9.2050), (38.7920, -9.1720), (38.7960, -9.1150), (38.7780, -9.0980),
         (38.7450, -9.1000), (38.7240, -9.1120), (38.7180, -9.1850)]
EAST_IND = [(38.7450, -9.1010), (38.7850, -9.0980), (38.7860, -9.0880), (38.7450, -9.0930)]
PN_POLY = [(38.7550, -9.1010), (38.7850, -9.0960), (38.7850, -9.0890), (38.7550, -9.0930)]
SOUTH = [(38.6830, -9.1950), (38.6880, -9.1500), (38.6700, -9.1200), (38.6300, -9.1200), (38.6150, -9.1750),
         (38.6400, -9.2150)]
OUTER = [(38.6900, -9.3450), (38.7350, -9.3450), (38.7800, -9.2750), (38.8150, -9.2250), (38.8350, -9.1550),
         (38.8350, -9.0950), (38.8000, -9.0850), (38.7950, -9.1150), (38.7700, -9.2100), (38.7250, -9.2150),
         (38.6950, -9.2300)]
MONSANTO = [(38.7200, -9.2050), (38.7450, -9.2000), (38.7450, -9.1760), (38.7260, -9.1720)]
AIRPORT_POLY = [(38.7920, -9.1460), (38.7920, -9.1200), (38.7600, -9.1200), (38.7600, -9.1460)]
PRACA_POLY = oval(PRACA, 95, 85, n=10)
ROSSIO_POLY = oval(ROSSIO, 55, 90, n=10)
HOLES = [L(MONSANTO), L(AIRPORT_POLY)]


def D(name, style, poly, frm, to, dens, grain, grow, **kw):
    d = {"name": name, "style": style, "poly": L(poly), "from": frm, "to": to, "density": dens, "grain_m": grain,
         "grow_from": list(grow)}
    d.update(kw); return d


districts = [
 D("Iron Age settlement (≈)", "celtic", IRON, -800, -650, 0.45, 45, (38.7128, -9.1335)),
 D("Roman Olisipo (≈)", "roman", MOORISH_CITY, -200, 30, 0.6, 50, (38.7110, -9.1330), fade=[410, 470, 0.35]),
 D("Moorish city (≈)", "ottoman", MOORISH_CITY, 715, 1000, 0.8, 45, CASTLE),
 D("Moorish suburb east (≈)", "ottoman", MOOR_SUB_E, 900, 1140, 0.7, 45, (38.7115, -9.1290)),
 D("Moorish suburb west (≈)", "ottoman", MOOR_SUB_W, 950, 1140, 0.6, 45, (38.7100, -9.1370)),
 D("Medieval Lisbon (≈)", "medieval", FERN_CITY, 1148, 1380, 0.8, 50, (38.7110, -9.1350), holes=[L(MOORISH_CITY)]),
 D("Belém (≈)", "stone", BELEM_V, 1497, 1700, 0.45, 60, JERONIMOS),
 D("Bairro Alto (≈)", "stone", BAIRRO, 1513, 1560, 0.85, 50, (38.7110, -9.1440), grid_deg=10),
 D("Lisbon before the earthquake (≈)", "stone", CITY_1755, 1420, 1750, 0.7, 50, (38.7110, -9.1400),
   holes=[L(FERN_CITY), L(BAIRRO)]),
 D("Pombaline Baixa (≈)", "georgian", BAIXA_P, 1756.2, 1790, 0.95, 50, (38.7085, -9.1370), grid_deg=20,
   holes=[L(PRACA_POLY), L(ROSSIO_POLY)]),
 D("Rebuilt after 1755 (≈)", "georgian", FIRE_1755, 1757, 1790, 0.85, 50, CARMO,
   holes=[L(BAIXA_P), L(PRACA_POLY), L(ROSSIO_POLY)]),
 D("Chiado rebuilt (≈)", "georgian", oval(CHIADO, 70, 55, n=10), 1990, 1999, 0.9, 40, CHIADO),
 D("19th-century city (≈)", "victorian", C19_POLY, 1807, 1910, 0.65, 60, (38.7180, -9.1450),
   holes=[L(CITY_1755), L(FERN_CITY), L(BAIRRO)]),
 D("Avenidas Novas (≈)", "victorian", AVENIDAS, 1890, 1940, 0.7, 65, AV_N, grid_deg=5),
 D("Eastern industry (≈)", "industrial", EAST_IND, 1900, 1950, 0.4, 110, (38.7650, -9.0950), fade=[1993, 1996, 0.0]),
 D("Northern districts (≈)", "suburb", NORTH, 1930, 1975, 0.6, 85, (38.7450, -9.1500),
   holes=HOLES + [L(C19_POLY), L(AVENIDAS), L(EAST_IND)]),
 D("Almada and the south bank (≈)", "suburb", SOUTH, 1950, 2000, 0.55, 90, CRISTO),
 D("Outer metropolitan area (≈)", "suburb", OUTER, 1965, 2015, 0.5, 120, (38.7650, -9.2300),
   holes=HOLES + [L(NORTH), L(C19_POLY)]),
 D("Parque das Nações (≈)", "modern", PN_POLY, 1996, 2010, 0.6, 110, ORIENTE),
 D("Avenidas towers (≈)", "highrise", AVENIDAS, 1965, 2020, 0.12, 170, (38.7330, -9.1480)),
]


def lm(t, en, tr, at, built, size, removed=None, **kw):
    d = {"type": t, "name": T(en, tr), "at": list(at), "built": built, "size_m": size, "rise_s": kw.pop("rise_s", 5)}
    if removed is not None: d["removed"] = removed
    d.update(kw); return d


landmarks = [
 lm("amphitheatre", "Roman theatre", "Roma tiyatrosu", THEATRE, -20, [70, 50, 10], removed=350, scale=1.3,
    colors={"wall": "#d9cdb3"}),
 lm("castle", "São Jorge Castle", "São Jorge Kalesi", CASTLE, 985, [160, 110, 18], scale=1.2, colors={"wall": "#cdbf9f"}),
 lm("mosque", "Great Mosque", "Ulu Cami", SE, 750, [60, 45, 12], removed=1147.8, colors={"minarets": 1, "wall": "#e7dcc6"}),
 lm("cathedral", "Lisbon Cathedral", "Lizbon Katedrali", SE, 1148, [90, 30, 30], rot_deg=0, colors={"wall": "#e2d6bc", "roof": "#8a6d55"}),
 lm("church", "Carmo Convent", "Carmo Manastırı", CARMO, 1389, [70, 25, 25], rot_deg=0, colors={"wall": "#e0d3b8"}),
 lm("cathedral", "Jerónimos Monastery", "Jerónimos Manastırı", JERONIMOS, 1501.02, [300, 55, 30], rot_deg=0, rise_s=10,
    colors={"wall": "#efe4cc", "roof": "#7c6a5a"}),
 lm("palace", "Ribeira Palace", "Ribeira Sarayı", PRACA, 1505, [160, 45, 22], removed=1755.84, rot_deg=0,
    colors={"wall": "#e8dcc4", "roof": "#9a5a3c"}),
 lm("tower", "Belém Tower", "Belém Kulesi", BELEM_T, 1514.5, [20, 20, 30], scale=1.6, colors={"wall": "#efe6d2"}),
 lm("aqueduct", "Águas Livres Aqueduct", "Águas Livres Su Kemeri", AQUEDUCT, 1731.5, [941, 8, 65], rot_deg=20, rise_s=10),
 lm("domechurch", "Estrela Basilica", "Estrela Bazilikası", ESTRELA, 1789.9, [80, 50, 40], colors={"wall": "#f0ebe0", "towers": True}),
 lm("box", "Rua Augusta Arch", "Rua Augusta Kemeri", ARCH, 1873, [30, 12, 30], rot_deg=-70, colors={"wall": "#efe6d0"}),
 lm("station", "Rossio station", "Rossio Garı", ROSSIO_STN, 1891.4, [90, 35, 20], rot_deg=-70, colors={"wall": "#e6dcc8", "roof": "#6e6a66"}),
 lm("amphitheatre", "Campo Pequeno", "Campo Pequeno", CAMPO_P, 1892, [90, 90, 16], colors={"wall": "#c96b4f"}),
 lm("tower", "Santa Justa Lift", "Santa Justa Asansörü", SJUSTA, 1902, [10, 10, 45], scale=1.4, colors={"wall": "#5a5550"}),
 lm("box", "Lisbon Airport", "Lizbon Havalimanı", AIRPORT, 1942.8, [300, 90, 12], colors={"wall": "#d8d6cf"}),
 lm("stadium", "Estádio da Luz (1954)", "Estádio da Luz (1954)", LUZ54, 1954.9, [260, 220, 30], removed=2003.0, colors={"wall": "#c9c4ba"}),
 lm("stadium", "Estádio José Alvalade (1956)", "Estádio José Alvalade (1956)", ALVALADE_ST, 1956.4, [250, 210, 28], removed=2003.0, colors={"wall": "#c9c4ba"}),
 lm("tower", "Cristo Rei", "Cristo Rei", CRISTO, 1959.37, [30, 30, 110], rise_s=8, colors={"wall": "#e4ddd0"}),
 lm("box", "Padrão dos Descobrimentos", "Keşifler Anıtı", PADRAO, 1960.6, [46, 20, 56], rot_deg=-80, colors={"wall": "#f0ebe0"}),
 lm("domechurch", "National Pantheon", "Ulusal Panteon", ENGRACIA, 1966.5, [70, 70, 50], colors={"wall": "#f2eee6"}),
 lm("box", "Gulbenkian", "Gulbenkian", GULB, 1969.75, [150, 80, 15], colors={"wall": "#b9b2a6"}),
 lm("station", "Oriente station", "Oriente Garı", ORIENTE, 1998.38, [220, 80, 22], colors={"wall": "#e9eaea", "roof": "#cfd4d6"}),
 lm("stadium", "Estádio da Luz", "Estádio da Luz", LUZ, 2003.8, [280, 240, 45], colors={"wall": "#c23b3b"}),
 lm("stadium", "Estádio José Alvalade", "Estádio José Alvalade", ALVALADE_ST, 2003.6, [260, 220, 40], colors={"wall": "#3f8f4f"}),
 lm("box", "MAAT", "MAAT", MAAT, 2016.76, [150, 60, 12], rot_deg=-10, colors={"wall": "#e9e6df"}),
]

walls = [
 {"name": "Moorish wall, west (≈)", "path": L(MOORISH_W), "built": 985, "removed": 1756, "height": "mid", "towers_m": 70},
 {"name": "Moorish wall, east (≈)", "path": L(MOORISH_E), "built": 985, "removed": 1756, "height": "mid", "towers_m": 70},
 {"name": "Fernandine wall, west (≈)", "path": L(FERN_W), "built": 1373, "removed": 1756, "height": "mid", "towers_m": 70},
 {"name": "Fernandine wall, east (≈)", "path": L(FERN_E), "built": 1373, "removed": 1756, "height": "mid", "towers_m": 70},
]

bridges = [
 {"name": "25 de Abril Bridge (≈ ends)", "path": L([(38.7010, -9.1790), (38.6775, -9.1745)]), "built": 1966.6,
  "style": "modern", "width_m": 30},
 {"name": "Vasco da Gama Bridge (≈)", "path": L([(38.7810, -9.0905), VG_C, (38.7330, -8.9880)]), "built": 1998.24,
  "style": "modern", "width_m": 30},
]

roads = [
 {"name": "Avenida da Liberdade", "path": L([AV_S, AV_N]), "from": 1886, "kind": "avenue", "width_m": 90},
 {"name": "Rossio rail tunnel approach (≈)", "path": L([ROSSIO_STN, (38.7180, -9.1440)]), "from": 1891.4, "kind": "rail", "width_m": 10},
]


def lab(en, tr, at, frm=None, to=None, kind="place", now=None, lift=None):
    d = {"text": T(en, tr), "at": list(at), "kind": kind}
    if frm is not None: d["from"] = frm
    if to is not None: d["to"] = to
    if now: d["now"] = T(*now)
    if lift: d["lift_m"] = lift
    return d


labels = [
 lab("RIVER TAGUS", "TEJO NEHRİ", (38.6990, -9.1380), kind="water", frm=-800),
 lab("Phoenician hill", "Fenike tepesi", (38.7128, -9.1335), -800, -206),
 lab("Roman theatre", "Roma tiyatrosu", THEATRE, -30, 409, now=("Roman Theatre Museum", "Roma Tiyatrosu Müzesi"), lift=15),
 lab("Citadel", "Kale", CASTLE, 985, 1146, now=("São Jorge Castle", "São Jorge Kalesi"), lift=25),
 lab("Great Mosque", "Ulu Cami", SE, 985, 1146, now=("Lisbon Cathedral (Sé)", "Lizbon Katedrali (Sé)"), lift=20),
 lab("Alfama", "Alfama", ALFAMA, 985, 1092),
 lab("Moorish quarter", "Müslüman mahallesi", MOURARIA, 1148, 1255, now=("Mouraria", "Mouraria")),
 lab("Sé cathedral", "Sé katedrali", SE, 1148, 1255, lift=35),
 lab("Fernandine wall", "Fernando suru", (38.7150, -9.1400), 1373, 1383),
 lab("Restelo chapel", "Restelo şapeli", JERONIMOS, 1497, 1500, now=("Jerónimos Monastery", "Jerónimos Manastırı")),
 lab("Jerónimos Monastery", "Jerónimos Manastırı", JERONIMOS, 1501, 1513, lift=35),
 lab("Ribeira Palace", "Ribeira Sarayı", PRACA, 1520, 1527, now=("Praça do Comércio", "Praça do Comércio"), lift=25),
 lab("Belém Tower", "Belém Kulesi", BELEM_T, 1514, 1519.9, lift=45),
 lab("Bairro Alto", "Bairro Alto", BAIRRO_ALTO, 1528, 1579),
 lab("Ribeira Palace", "Ribeira Sarayı", PRACA, 1580, 1639, lift=25),
 lab("Águas Livres Aqueduct", "Águas Livres Su Kemeri", AQUEDUCT, 1731, 1755.8, lift=70),
 lab("Ribeira Palace", "Ribeira Sarayı", PRACA, 1755.83, 1755.99, lift=25),
 lab("Carmo Convent", "Carmo Manastırı", CARMO, 1756, 1774, now=("roofless ruins since 1755", "1755'ten beri çatısız harabe"), lift=30),
 lab("Baixa", "Baixa", BAIXA, 1756, 1774),
 lab("Praça do Comércio", "Praça do Comércio", PRACA, 1775, 1806),
 lab("Estrela Basilica", "Estrela Bazilikası", ESTRELA, 1790, 1806, lift=50),
 lab("Passeio Público", "Passeio Público", PASSEIO, 1856, 1878, now=("Avenida da Liberdade", "Avenida da Liberdade")),
 lab("Rua Augusta Arch", "Rua Augusta Kemeri", ARCH, 1873, 1878, lift=35),
 lab("Avenida da Liberdade", "Avenida da Liberdade", AV_N, 1886, 1890),
 lab("Rossio station", "Rossio Garı", ROSSIO_STN, 1891, 1900, lift=25),
 lab("Rossio", "Rossio", ROSSIO, 1891, 1900),
 lab("Campo Pequeno", "Campo Pequeno", CAMPO_P, 1892, 1900, lift=20),
 lab("Santa Justa Lift", "Santa Justa Asansörü", SJUSTA, 1902, 1909, lift=60),
 lab("Avenidas Novas", "Avenidas Novas", (38.7400, -9.1490), 1910, 1929),
 lab("Monsanto Forest Park", "Monsanto Orman Parkı", (38.7330, -9.1900), 1934, 1939),
 lab("World Exhibition", "Dünya Sergisi", JERONIMOS, 1940, 1941, lift=40),
 lab("Lisbon Airport", "Lizbon Havalimanı", AIRPORT, 1942, 1958),
 lab("Estádio da Luz", "Estádio da Luz", LUZ54, 1955, 1958, lift=35),
 lab("Cristo Rei", "Cristo Rei", CRISTO, 1959, 1965, lift=120),
 lab("Padrão dos Descobrimentos", "Keşifler Anıtı", PADRAO, 1960.6, 1965, lift=60),
 lab("Salazar Bridge", "Salazar Köprüsü", BRIDGE_C, 1966.6, 1973, now=("25 de Abril Bridge", "25 de Abril Köprüsü"), lift=80),
 lab("Santa Engrácia", "Santa Engrácia", ENGRACIA, 1966.5, 1973, now=("National Pantheon", "Ulusal Panteon"), lift=55),
 lab("Gulbenkian", "Gulbenkian", GULB, 1970, 1973, lift=20),
 lab("Largo do Carmo", "Largo do Carmo", CARMO, 1974, 1987, lift=30),
 lab("Chiado", "Chiado", CHIADO, 1988, 1997),
 lab("Expo 98", "Expo 98", PN, 1998, 2002, now=("Parque das Nações", "Parque das Nações")),
 lab("Vasco da Gama Bridge", "Vasco da Gama Köprüsü", VG_C, 1998.3, 2002),
 lab("Estádio da Luz", "Estádio da Luz", LUZ, 2003.8, 2015, lift=55),
 lab("José Alvalade", "José Alvalade", ALVALADE_ST, 2003.6, 2015, lift=50),
 lab("MAAT", "MAAT", MAAT, 2016.8, 2023, lift=20),
 lab("Belém Tower", "Belém Kulesi", BELEM_T, 2016, 2023, lift=45),
 # today's districts
 lab("Baixa", "Baixa", BAIXA, 2024),
 lab("Belém", "Belém", (38.6985, -9.2030), 2024),
 lab("Alcântara", "Alcântara", (38.7050, -9.1770), 2024),
 lab("Estrela", "Estrela", ESTRELA, 2024),
 lab("Avenidas Novas", "Avenidas Novas", (38.7400, -9.1490), 2024),
 lab("Alvalade", "Alvalade", (38.7520, -9.1450), 2024),
 lab("Benfica", "Benfica", (38.7500, -9.1980), 2024),
 lab("Parque das Nações", "Parque das Nações", PN, 2024),
 lab("Almada", "Almada", (38.6780, -9.1580), 2024),
]

YEARS = 2026 + 800 - 1   # no year 0
city = {
 "slug": "lisbon", "seed": 1147, "long_ok": True,
 "name": T("Lisbon", "Lizbon"),
 "intro": T("", ""), "intro_seconds": 3,
 "cold_open": {"seconds": 7, "hold": 4.5, "kicker": T(f"{YEARS:,} years · from Olisipo to Lisbon",
                                                       f"{YEARS:,} yıl · Olisipo'dan Lizbon'a".replace(",", ".")),
               "camera": {"center": [38.7130, -9.1450], "dist_km": 9.0}},
 "people_notes": True,
 "closing_question": T("When did your family's story in Lisbon begin?", "Ailenizin Lizbon hikâyesi hangi yıl başladı?"),
 "music": {"style": "eras"},
 "geo": {"bbox": [38.58, -9.38, 38.88, -8.94], "cell_m": 100, "core_bbox": [38.685, -9.225, 38.735, -9.110],
         "core_cell_m": 30, "rivers_keep": ["Tejo", "Tagus"], "lakes_from": 1900},
 "view": {"azimuth_deg": 0, "pitch_deg": 46, "fov": 34},
 "render": {"vertical_exaggeration": 1.5},
 "segments": S,
 "districts": districts,
 "walls": walls, "roads": roads, "bridges": bridges, "landmarks": landmarks,
 "fires": [{"year": 1755.84, "poly": L(FIRE_1755), "duration_s": 8, "plumes": 7},
           {"year": 1988.65, "poly": L(oval(CHIADO, 70, 55, n=10)), "duration_s": 5, "plumes": 3}],
 "camps": [{"poly": L(oval((38.7178, -9.1355), 260, 120, n=12)), "from": 1147.5, "to": 1147.82, "count": 140},
           {"poly": L(oval((38.7110, -9.1425), 120, 220, n=12)), "from": 1147.5, "to": 1147.82, "count": 100}],
 "smoke": [{"at": list(CASTLE), "from": 1147.7, "to": 1147.85, "scale": 0.8},
           {"at": [38.7105, -9.1380], "from": 1755.84, "to": 1755.99, "scale": 1.4}],
 "open_spaces": [
  {"name": "Praça do Comércio", "poly": L(PRACA_POLY)},
  {"name": "Rossio", "poly": L(ROSSIO_POLY)},
  {"name": "Monsanto Forest Park (≈)", "poly": L(MONSANTO)},
  {"name": "Lisbon Airport (≈)", "poly": L(AIRPORT_POLY)},
 ],
 "labels": labels,
 "youtube": {
  "title": T("How a Phoenician Trading Post Became Lisbon (3D Timelapse)",
             "Bir Fenike Ticaret Noktası Nasıl Lizbon Oldu? (3D Timelapse)"),
  "description": T(
   "In the 8th century BC Phoenician traders lived on a hill above the Tagus. Watch it become Roman Olisipo with its theatre, "
   "Moorish al-Ushbuna with its citadel and walls, and the Lisbon that Afonso Henriques and the crusaders took in 1147. Then the "
   "capital of 1256, the Fernandine wall, Vasco da Gama's voyage, the Jerónimos Monastery and the Belém Tower; the Ribeira Palace, "
   "the Bairro Alto and the aqueduct; the earthquake, tsunami and fire of 1 November 1755 and Pombal's new Baixa; the Avenida da "
   "Liberdade, Rossio station and the Santa Justa Lift; the 1966 bridge, the Carnation Revolution, the Chiado fire and Expo 98 — up "
   "to about 576,000 people in the city and some 3 million in the metropolitan area today, with the year and the population on screen.",
   "MÖ 8. yüzyılda Fenikeli tüccarlar Tejo'ya bakan bir tepede yaşıyordu. Tepenin tiyatrosuyla Roma Olisipo'suna, kalesi ve "
   "surlarıyla Endülüs'ün el-Üşbûne'sine ve 1147'de Afonso Henriques ile Haçlıların aldığı Lizbon'a dönüşmesini izleyin. Ardından "
   "1256'nın başkenti, Fernando suru, Vasco da Gama'nın yolculuğu, Jerónimos Manastırı ve Belém Kulesi; Ribeira Sarayı, Bairro Alto ve "
   "su kemeri; 1 Kasım 1755'in depremi, tsunamisi ve yangını ile Pombal'ın yeni Baixa'sı; Avenida da Liberdade, Rossio Garı ve Santa "
   "Justa Asansörü; 1966 köprüsü, Karanfil Devrimi, Chiado yangını ve Expo 98 — bugün kentte yaşayan yaklaşık 576.000, metropol "
   "alanında yaklaşık 3 milyon kişiye kadar; yıl ve nüfus ekranda."),
  "tags": ["lisbon history", "history of lisbon", "lisbon earthquake 1755", "3d timelapse", "city evolution", "how lisbon grew",
           "lisbon timelapse", "olisipo", "portugal history", "alfama", "baixa pombalina", "urban history"],
  "hashtags": ["#Lisbon", "#History", "#Timelapse"],
  "playlist": T("Cities of Europe", "Avrupa Şehirleri"),
  "thumb": {"line1": T("Lisbon", "Lizbon"), "line2": T("800 BC → TODAY", "MÖ 800 → BUGÜN"),
            "line3": T("From a Phoenician hill to a capital", "Fenike tepesinden başkente"),
            "extra": "&pitch=34&cam=38.7120,-9.1380,3.2", "style": "v3", "before_year": 1200,
            "hook": T("From a Phoenician outpost", "Bir Fenike karakolundan")},
 },
 "sources": [],
}
total = sum(s_["seconds"] for s_ in S) + city["cold_open"]["seconds"]
mins = round(total / 60)
city["intro"] = T(f"{YEARS:,} Years in {mins} Minutes", f"{mins} Dakikada {YEARS:,} Yıl".replace(",", "."))
city["sources"] = json.load(open(os.path.join(HERE, "_sources.json")))
json.dump(city, open(os.path.join(HERE, "city.json"), "w"), ensure_ascii=False, indent=1)
print("segments", len(S), "duration", total, "s =", f"{int(total) // 60}:{int(total) % 60:02d}")
