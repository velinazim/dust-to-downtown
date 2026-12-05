"""Builds cities/seoul/city.json. Every date/figure is from research.md (sources listed there).
Run: python3 cities/seoul/_build.py
Footprints of growth are simplified reconstructions (marked ≈); landmark points are Wikipedia infobox coordinates where
research.md says so, otherwise ≈ placements."""
import json, math, os

T = lambda en, tr: {"en": en, "tr": tr}
HERE = os.path.dirname(os.path.abspath(__file__))
LAT0 = 37.55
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


# ------------------------------------------------------------------ points (research.md "Coordinates")
GYEONG = (37.579884, 126.9768)     # WP Gyeongbokgung
CHANGD = (37.57944, 126.99278)     # WP Changdeokgung 37°34′46″N 126°59′34″E
JONGMYO = (37.57472, 126.99361)    # WP Jongmyo
SUNGNYE = (37.56000, 126.97528)    # WP Namdaemun
DONUI = (37.56825, 126.96898)      # WP Seodaemun (site) 37°34′05.68″N 126°58′08.31″E
STADIUM = (37.56758, 127.010595)   # WP Dongdaemun Stadium
DDP = (37.5669, 127.0094)          # WP Dongdaemun Design Plaza
RAILBR = (37.5196, 126.9518)       # WP Hangang Railway Bridge
HANBR = (37.51583, 126.95778)      # WP Hangang Bridge 37°30′57″N 126°57′28″E
YONGSAN = (37.54000, 126.97306)    # WP Yongsan Garrison
YEOUIDO = (37.52389, 126.92667)    # WP Yeouido 37°31′26″N 126°55′36″E
NTOWER = (37.551216, 126.988276)   # WP N Seoul Tower
SPORTS = (37.51389, 127.07361)     # WP Seoul Sports Complex
# ≈ placements (no infobox point opened)
HEUNGIN = (37.5711, 127.0095)      # ≈ Heunginjimun (Dongdaemun)
SOUI = (37.5628, 126.9708)         # ≈ Souimun site
SUKJ = (37.5952, 126.9822)         # ≈ Sukjeongmun
HYEHWA = (37.5873, 127.0019)       # ≈ Hyehwamun
GWANGHUI = (37.5640, 127.0088)     # ≈ Gwanghuimun
CHANGUI = (37.5927, 126.9663)      # ≈ Changuimun
GOVGEN = (37.5770, 126.9770)       # ≈ Government-General Building, in front of the throne hall
STATION = (37.5560, 126.9722)      # ≈ old Seoul Station building
PRISON = (37.5744, 126.9560)       # ≈ Seodaemun Prison
INDEP = (37.5722, 126.9595)        # ≈ Independence Gate
MYEONG = (37.5633, 126.9873)       # ≈ Myeongdong Cathedral
ASSEMBLY = (37.5318, 126.9140)     # ≈ National Assembly, west side of Yeouido
B63 = (37.5199, 126.9403)          # ≈ 63 Building, east tip of Yeouido
YSQ = (37.5260, 126.9230)          # ≈ Yeouido Square / Yeouido Park
OSTAD = (37.5157, 127.0728)        # ≈ Olympic Stadium, inside the Sports Complex
LOTTE = (37.5126, 127.1025)        # ≈ Lotte World Tower, Jamsil
GANGNAM = (37.5000, 127.0300)      # ≈ Yeongdong / Gangnam
CENTRE = (37.5700, 126.9830)       # ≈ middle of the walled city
# district label points (≈, gu offices)
GU = {
 "Yeongdeungpo": (37.5264, 126.8962), "Seongbuk": (37.5894, 127.0167), "Gwanak": (37.4784, 126.9516),
 "Dobong": (37.6688, 127.0471), "Gangnam": (37.5172, 127.0473), "Eunpyeong": (37.6027, 126.9291),
 "Gangdong": (37.5301, 127.1238), "Guro": (37.4954, 126.8875), "Dongjak": (37.5124, 126.9393),
 "Songpa": (37.5145, 127.1059), "Jungnang": (37.6063, 127.0927), "Nowon": (37.6542, 127.0568),
 "Seocho": (37.4837, 127.0324), "Yangcheon": (37.5170, 126.8665), "Gangbuk": (37.6396, 127.0257),
 "Geumcheon": (37.4569, 126.8955), "Gwangjin": (37.5385, 127.0823),
}


# ------------------------------------------------------------------ timeline
def seg(frm, to, sec, era, city, title=None, sub=None, pop=None, cam=None, chapter=None):
    d = {"from": frm, "to": to, "seconds": sec, "era": era, "city_name": city}
    if title: d["title"] = title; d["sub"] = sub
    if pop is not None: d["population"] = pop
    if cam: d["camera"] = {"center": [cam[0], cam[1]], "dist_km": cam[2]}
    if chapter: d["chapter"] = chapter
    return d


JOS = T("Joseon", "Joseon"); WARS = T("Joseon", "Joseon"); EMPIRE = T("Korean Empire", "Kore İmparatorluğu")
COL = T("Japanese Rule", "Japon Yönetimi"); KW = T("Korean War", "Kore Savaşı"); MIR = T("Miracle on the Han", "Han Mucizesi")
TODAY = T("Today", "Bugün")
HY = T("Hanyang", "Hanyang"); HS = T("Hanseong", "Hanseong"); KJ = T("Keijō (Gyeongseong)", "Keijō (Gyeongseong)")
SE = T("Seoul", "Seul")

# sourced anchors (year, people) — research.md; log-interpolated between them. No figure before 1428.
ANCH = [(1428, 109372), (1592.3, 100000), (1593.5, 40000), (1789, 189153), (1915, 240000), (1936, 730000),
        (1942, 1000000), (1949, 1446019), (1951, 554000), (1953, 1000000), (1959, 2000000), (1960, 2450000),
        (1963, 3000000), (1968, 4000000), (1970, 5433198), (1979, 8000000), (1980, 8364379), (1985, 9639110),
        (1988, 10000000), (1990, 10612577), (1992, 10970000), (2010, 10580000), (2018, 9962393), (2025, 9340000)]


def P(y):
    if y > ANCH[-1][0]: y = ANCH[-1][0]
    for (y0, p0), (y1, p1) in zip(ANCH, ANCH[1:]):
        if y0 <= y <= y1:
            u = (y - y0) / (y1 - y0); v = math.exp(math.log(p0) + (math.log(p1) - math.log(p0)) * u)
            return int(round(v, -2 if v < 100000 else -3))
    raise ValueError(y)


PI = lambda a, b: [P(a), P(b)]
C0 = CENTRE
S = [
 seg(1394, 1394.9, 11, JOS, HY, T("A New Capital", "Yeni Bir Başkent"),
     T("1394: King Taejo moves the capital of Joseon here and builds the Jongmyo shrine",
       "1394: Kral Taejo, Joseon'un başkentini buraya taşır ve Jongmyo tapınağını kurar"),
     cam=(37.5730, 126.9850, 4.5), chapter=T("A New Capital", "Yeni Bir Başkent")),
 seg(1395, 1395.9, 11, JOS, HY, T("Gyeongbokgung", "Gyeongbokgung"),
     T("1395: Gyeongbokgung, the main royal palace, is completed",
       "1395: ana kraliyet sarayı Gyeongbokgung tamamlanır"),
     cam=(37.5780, 126.9780, 2.6)),
 seg(1396, 1397, 11, JOS, HY, T("The City Wall", "Şehir Suru"),
     T("1396: an 18.6 km wall rises along the ridges of four mountains around the city",
       "1396: şehri çevreleyen dört dağın sırtları boyunca 18,6 km'lik bir sur yükselir"),
     cam=(37.5730, 126.9850, 7.0)),
 seg(1398, 1404, 11, JOS, HY, T("The Great South Gate", "Büyük Güney Kapısı"),
     T("1398: Sungnyemun, the south gate of the wall, is completed",
       "1398: surun güney kapısı Sungnyemun tamamlanır"),
     cam=(37.5620, 126.9760, 2.4)),
 seg(1405, 1405.9, 11, JOS, HY, T("A Second Palace", "İkinci Bir Saray"),
     T("1405: a second palace, Changdeokgung, is completed east of Gyeongbokgung",
       "1405: ikinci bir saray, Changdeokgung, Gyeongbokgung'un doğusunda tamamlanır"),
     cam=(37.5780, 126.9880, 2.8)),
 seg(1406, 1427, 11, JOS, HY, T("Taming the Stream", "Dereyi Evcilleştirmek"),
     T("From 1406 King Taejong dredges the Cheonggyecheon and lines it with embankments",
       "1406'dan itibaren Kral Taejong Cheonggyecheon'u temizletir ve kıyılarına set yaptırır"),
     cam=(37.5700, 126.9900, 3.6)),
 seg(1428, 1446, 11, JOS, HS, T("109,372 People", "109.372 Kişi"),
     T("1428: a count under King Sejong records 109,372 people in Hanseong",
       "1428: Kral Sejong döneminde yapılan sayım Hanseong'da 109.372 kişi kaydeder"),
     pop=[109372, P(1446)], cam=(37.5720, 126.9850, 5.5), chapter=T("Joseon Hanseong", "Joseon Hanseong'u")),
 seg(1447, 1591, 11, JOS, HS, T("A Wall of Stone", "Taştan Bir Sur"),
     T("Mid-1400s: King Sejong replaces earthen parts of the wall with stone",
       "1400'lerin ortası: Kral Sejong surun topraktan kısımlarını taşla değiştirir"),
     pop=PI(1447, 1591), cam=(37.5730, 126.9850, 6.5)),
 seg(1592, 1592.9, 11, WARS, HS, T("The Japanese Invasion", "Japon İstilası"),
     T("12 June 1592: Japanese armies take the city; the royal palaces are destroyed",
       "12 Haziran 1592: Japon orduları şehri alır; kraliyet sarayları yok olur"),
     pop=PI(1592, 1592.9), cam=(37.5760, 126.9830, 3.6), chapter=T("War and Recovery", "Savaş ve Toparlanma")),
 seg(1593, 1600, 11, WARS, HS, T("From 100,000 to 40,000", "100.000'den 40.000'e"),
     T("The war leaves about 40,000 people in a city that had about 100,000",
       "Savaş, yaklaşık 100.000 kişilik şehirde 40.000 kadar insan bırakır"),
     pop=PI(1593.5, 1600), cam=(37.5720, 126.9850, 5.0)),
 seg(1601, 1703, 11, WARS, HS, T("Rebuilding", "Yeniden İnşa"),
     T("1601: a new Jongmyo rises; 1610: Changdeokgung is restored, Gyeongbokgung stays in ruins",
       "1601: yeni bir Jongmyo yükselir; 1610: Changdeokgung onarılır, Gyeongbokgung harabe kalır"),
     pop=PI(1601, 1703), cam=(37.5770, 126.9880, 3.2)),
 seg(1704, 1788, 11, WARS, HS, T("Sukjong's Wall", "Sukjong'un Suru"),
     T("1704: the wall is rebuilt with large, even stone blocks; west gate rebuilt 1711",
       "1704: sur büyük ve düzgün taş bloklarla yeniden örülür; batı kapısı 1711'de yeniden yapılır"),
     pop=PI(1704, 1788), cam=(37.5700, 126.9800, 5.5)),
 seg(1789, 1864, 11, WARS, HS, T("189,153 People", "189.153 Kişi"),
     T("1789: Hanseong counts 189,153 people, 76,782 of them outside the wall",
       "1789: Hanseong'da 189.153 kişi sayılır; 76.782'si surların dışında"),
     pop=PI(1789, 1864), cam=(37.5650, 126.9850, 8.0)),
 seg(1865, 1868, 11, WARS, HS, T("Gyeongbokgung Returns", "Gyeongbokgung Geri Dönüyor"),
     T("1865: rebuilding of Gyeongbokgung begins; its throne hall stands again in 1867",
       "1865: Gyeongbokgung yeniden yapılmaya başlanır; taht salonu 1867'de yeniden ayaktadır"),
     pop=PI(1865, 1868), cam=(37.5790, 126.9770, 2.4)),
 seg(1869, 1896, 11, WARS, HS, T("The East Gate", "Doğu Kapısı"),
     T("1869: Heunginjimun, the east gate, is rebuilt; this is the gate that stands today",
       "1869: doğu kapısı Heunginjimun yeniden yapılır; bugün ayakta duran kapı budur"),
     pop=PI(1869, 1896), cam=(37.5700, 127.0050, 2.6)),
 seg(1897, 1899, 11, EMPIRE, HS, T("Independence Gate", "Bağımsızlık Kapısı"),
     T("1897: the Independence Gate is erected; 1898: Myeongdong Cathedral is consecrated",
       "1897: Bağımsızlık Kapısı dikilir; 1898: Myeongdong Katedrali kutsanır"),
     pop=PI(1897, 1899), cam=(37.5680, 126.9720, 3.6), chapter=T("Railways and Empire", "Demiryolu ve İmparatorluk")),
 seg(1900, 1907, 11, EMPIRE, HS, T("Across the Han", "Han'ın Öbür Yakası"),
     T("1900: the first bridge over the Han River carries the railway to Chemulpo",
       "1900: Han Nehri üzerindeki ilk köprü Chemulpo demiryolunu taşır"),
     pop=PI(1900, 1907), cam=(37.5300, 126.9600, 6.5)),
 seg(1908, 1909, 11, EMPIRE, HS, T("A Prison Opens", "Bir Hapishane Açılıyor"),
     T("21 October 1908: Gyeongseong Prison opens; today it is a history museum",
       "21 Ekim 1908: Gyeongseong Hapishanesi açılır; bugün bir tarih müzesidir"),
     pop=PI(1908, 1909), cam=(37.5730, 126.9620, 2.4)),
 seg(1910, 1913, 11, COL, KJ, T("Keijō", "Keijō"),
     T("1910: Japan annexes Korea; the city becomes the colonial capital, Keijō",
       "1910: Japonya Kore'yi ilhak eder; şehir sömürge başkenti Keijō olur"),
     pop=PI(1910, 1913), cam=(37.5680, 126.9800, 6.0), chapter=T("Japanese Rule", "Japon Yönetimi")),
 seg(1914, 1915.9, 11, COL, KJ, T("The Gates Come Down", "Kapılar Yıkılıyor"),
     T("1914–1915: the colonial rulers tear down the southwest gate and the west gate",
       "1914–1915: sömürge yönetimi güneybatı ve batı kapılarını yıktırır"),
     pop=PI(1914, 1915.9), cam=(37.5650, 126.9700, 2.6)),
 seg(1916, 1924, 11, COL, KJ, T("A Building in the Palace", "Saraydaki Bina"),
     T("1916–1926: Japan builds its Government-General headquarters on the palace grounds",
       "1916–1926: Japonya, Genel Valilik binasını saray arazisine inşa eder"),
     pop=PI(1916, 1924), cam=(37.5780, 126.9770, 2.2)),
 seg(1925, 1935, 11, COL, KJ, T("Station and Stadium", "İstasyon ve Stadyum"),
     T("1925: the new Gyeongseong Station building and Keijō Stadium are completed",
       "1925: yeni Gyeongseong İstasyonu binası ve Keijō Stadyumu tamamlanır"),
     pop=PI(1925, 1935), cam=(37.5620, 126.9900, 4.5)),
 seg(1936, 1941, 11, COL, KJ, T("South of the River", "Nehrin Güneyi"),
     T("1936: the city grows to take in Yeongdeungpo; about 730,000 people live here",
       "1936: şehir Yeongdeungpo'yu da içine alır; burada yaklaşık 730.000 kişi yaşar"),
     pop=PI(1936, 1941), cam=(37.5400, 126.9400, 11.0)),
 seg(1942, 1944.9, 11, COL, KJ, T("One Million", "Bir Milyon"),
     T("1942: the city's population passes one million",
       "1942: şehrin nüfusu bir milyonu geçer"),
     pop=PI(1942, 1944.9), cam=(37.5550, 126.9700, 12.0)),
 seg(1945, 1948.9, 11, KW, SE, T("Liberation", "Kurtuluş"),
     T("1945: Korea is liberated and the city takes the name Seoul; capital of the Republic, 1948",
       "1945: Kore kurtulur, şehrin adı Seul olur; 1948'de Kore Cumhuriyeti'nin başkenti"),
     pop=PI(1945, 1948.9), cam=(37.5700, 126.9800, 5.0), chapter=T("Liberation and War", "Kurtuluş ve Savaş")),
 seg(1949, 1950.45, 11, KW, SE, T("A Special City", "Özel Şehir"),
     T("1949: Seoul becomes a special city of 1,446,019 people",
       "1949: Seul, 1.446.019 nüfuslu özel bir şehir olur"),
     pop=PI(1949, 1950.45), cam=(37.5700, 126.9900, 12.0)),
 seg(1950.48, 1950.7, 11, KW, SE, T("War", "Savaş"),
     T("28 June 1950: the Han bridge is blown up and North Korean forces take Seoul",
       "28 Haziran 1950: Han köprüsü havaya uçurulur ve Kuzey Kore kuvvetleri Seul'ü alır"),
     pop=PI(1950.48, 1950.7), cam=(37.5300, 126.9650, 5.0)),
 seg(1950.72, 1951.15, 11, KW, SE, T("Four Times Captured", "Dört Kez El Değiştiren Şehir"),
     T("Seoul changes hands four times; at least 191,000 buildings lie in ruins",
       "Seul dört kez el değiştirir; en az 191.000 bina harabeye döner"),
     pop=PI(1950.72, 1951.15), cam=(37.5650, 126.9850, 7.0)),
 seg(1951.2, 1952.9, 11, KW, SE, T("Retaken", "Geri Alınış"),
     T("14 March 1951: UN forces take Seoul back for the last time",
       "14 Mart 1951: BM kuvvetleri Seul'ü son kez geri alır"),
     pop=PI(1951.2, 1952.9), cam=(37.5650, 126.9800, 8.0)),
 seg(1953, 1957, 11, KW, SE, T("Coming Home", "Eve Dönüş"),
     T("1953: one million people are back; six years later there are two million",
       "1953: bir milyon kişi geri dönmüştür; altı yıl sonra iki milyon olurlar"),
     pop=PI(1953, 1957), cam=(37.5600, 126.9850, 10.0)),
 seg(1958, 1962, 11, MIR, SE, T("Covering the Stream", "Dereyi Örtmek"),
     T("From 1958 the Cheonggyecheon is covered over with concrete",
       "1958'den itibaren Cheonggyecheon betonla örtülür"),
     pop=PI(1958, 1962), cam=(37.5690, 127.0000, 4.0), chapter=T("Miracle on the Han", "Han Mucizesi")),
 seg(1963, 1968, 11, MIR, SE, T("The Big Expansion", "Büyük Genişleme"),
     T("1963: Seoul grows from 268 to 613 km², taking in today's Gangnam south of the Han",
       "1963: Seul 268 km²'den 613 km²'ye büyür; Han'ın güneyindeki bugünkü Gangnam'ı da alır"),
     pop=PI(1963, 1968), cam=(37.5400, 126.9900, 22.0)),
 seg(1969, 1969.95, 11, MIR, SE, T("A Bridge to Yeongdong", "Yeongdong'a Bir Köprü"),
     T("December 1969: the Third Hangang Bridge opens the way to Yeongdong",
       "Aralık 1969: Üçüncü Hangang Köprüsü Yeongdong'un yolunu açar"),
     pop=PI(1969, 1969.95), cam=(37.5200, 127.0150, 6.0)),
 seg(1970, 1974, 11, MIR, SE, T("The Expressway", "Otoyol"),
     T("7 July 1970: the Gyeongbu Expressway opens and Gangnam begins to grow",
       "7 Temmuz 1970: Gyeongbu Otoyolu açılır ve Gangnam büyümeye başlar"),
     pop=PI(1970, 1974), cam=(37.5050, 127.0250, 8.0)),
 seg(1975, 1983, 11, MIR, SE, T("Yeouido", "Yeouido"),
     T("1975: the National Assembly opens on Yeouido, on the site of an old airfield",
       "1975: Millî Meclis, Yeouido'da eski bir havaalanının yerinde açılır"),
     pop=PI(1975, 1983), cam=(37.5250, 126.9300, 5.0)),
 seg(1984, 1987, 11, MIR, SE, T("The Olympic Stadium", "Olimpiyat Stadı"),
     T("29 September 1984: the Olympic Stadium opens at Jamsil; 1985: the 63 Building",
       "29 Eylül 1984: Jamsil'de Olimpiyat Stadı açılır; 1985: 63 Binası"),
     pop=PI(1984, 1987), cam=(37.5150, 127.0700, 5.0)),
 seg(1988, 1991, 11, MIR, SE, T("The Seoul Olympics", "Seul Olimpiyatları"),
     T("1988: Seoul hosts the Summer Olympics and passes ten million people",
       "1988: Seul Yaz Olimpiyatları'na ev sahipliği yapar ve on milyon nüfusu geçer"),
     pop=PI(1988, 1991), cam=(37.5300, 127.0000, 26.0)),
 seg(1992, 2004, 7, MIR, SE, pop=PI(1992, 2004), cam=(37.5500, 126.9900, 28.0)),
 seg(2005, 2007, 11, TODAY, SE, T("The Stream Returns", "Dere Geri Dönüyor"),
     T("September 2005: the Cheonggyecheon flows again where an elevated highway stood",
       "Eylül 2005: Cheonggyecheon, yükseltilmiş bir otoyolun durduğu yerde yeniden akar"),
     pop=PI(2005, 2007), cam=(37.5690, 126.9950, 3.6), chapter=T("Seoul Today", "Bugünün Seul'ü")),
 seg(2008, 2013, 11, TODAY, SE, T("The South Gate Burns", "Güney Kapısı Yanıyor"),
     T("10 February 2008: arson badly damages Sungnyemun; the gate reopens in 2013",
       "10 Şubat 2008: kundaklama Sungnyemun'a ağır hasar verir; kapı 2013'te yeniden açılır"),
     pop=PI(2008, 2013), cam=(37.5600, 126.9750, 2.0)),
 seg(2014, 2016, 11, TODAY, SE, T("Dongdaemun Design Plaza", "Dongdaemun Tasarım Plazası"),
     T("21 March 2014: Zaha Hadid's design plaza opens on the site of the old stadium",
       "21 Mart 2014: Zaha Hadid'in tasarım plazası eski stadyumun yerinde açılır"),
     pop=PI(2014, 2016), cam=(37.5670, 127.0090, 2.2)),
 seg(2017, 2025, 11, TODAY, SE, T("Lotte World Tower", "Lotte World Tower"),
     T("3 April 2017: the 555 m Lotte World Tower opens at Jamsil",
       "3 Nisan 2017: 555 m'lik Lotte World Tower Jamsil'de açılır"),
     pop=PI(2017, 2025), cam=(37.5150, 127.0950, 6.0)),
 seg(2026, 2026, 16, TODAY, SE, T("Seoul Today", "Bugünün Seul'ü"),
     T("From a new royal capital in 1394 to about 9.3 million people today",
       "1394'teki yeni bir kraliyet başkentinden bugün yaklaşık 9,3 milyon kişiye"),
     pop=[9340000, 9340000], cam=(37.5500, 126.9900, 30.0)),
]
for s_ in S:   # pacing
    if s_.get("title"): s_["seconds"] = 16 if s_["to"] == 2026 else 11.6

# ------------------------------------------------------------------ geography of growth (≈ reconstructions, research.md)
# City wall (≈ along the four ridges; gates from research.md)
WALL_N = [SUNGNYE, (37.5560, 126.9800), (37.5512, 126.9882), (37.5540, 126.9990), (37.5590, 127.0060), GWANGHUI,
          (37.5680, 127.0098), HEUNGIN, (37.5760, 127.0085), (37.5810, 127.0070), HYEHWA, (37.5905, 126.9960),
          SUKJ, (37.5940, 126.9750), CHANGUI, (37.5880, 126.9600), (37.5800, 126.9585), (37.5730, 126.9640), DONUI,
          SOUI, SUNGNYE]
WALLP = WALL_N[:-1]
# parts of the wall in the flat city, torn down in the colonial era (≈ which stretches)
WALL_W_FLAT = [(37.5730, 126.9640), DONUI, SOUI, SUNGNYE, (37.5560, 126.9800)]
WALL_E_FLAT = [(37.5590, 127.0060), GWANGHUI, (37.5680, 127.0098), HEUNGIN, (37.5760, 127.0085)]
WALL_MTN_S = [(37.5560, 126.9800), (37.5512, 126.9882), (37.5540, 126.9990), (37.5590, 127.0060)]
WALL_MTN_N = [(37.5760, 127.0085), (37.5810, 127.0070), HYEHWA, (37.5905, 126.9960), SUKJ, (37.5940, 126.9750),
              CHANGUI, (37.5880, 126.9600), (37.5800, 126.9585), (37.5730, 126.9640)]

GYEONG_P = rect(37.5755, 126.9727, 37.5840, 126.9800)
CHANGD_P = rect(37.5770, 126.9895, 37.5850, 126.9985)
JONGMYO_P = rect(37.5718, 126.9915, 37.5768, 126.9960)
PALACES = [L(GYEONG_P), L(CHANGD_P), L(JONGMYO_P)]

# mountains and parks: never built on (≈ outlines)
BUGAK = [(37.5850, 126.9600), (37.6050, 126.9550), (37.6080, 126.9900), (37.5900, 126.9920), (37.5860, 126.9780)]
INWANG = [(37.5720, 126.9520), (37.5880, 126.9500), (37.5880, 126.9620), (37.5760, 126.9625)]
NAMSAN = oval((37.5512, 126.9900), 1100, 550, rot_deg=10, n=14)
BUKHAN = [(37.6250, 126.9450), (37.7100, 126.9450), (37.7150, 127.0150), (37.6400, 127.0050), (37.6150, 126.9800)]
SURAK = [(37.6700, 127.0650), (37.7100, 127.0650), (37.7100, 127.0950), (37.6700, 127.0950)]
GWANAK = oval((37.4450, 126.9640), 2600, 1500, n=16)
UMYEON = oval((37.4660, 127.0080), 1500, 1000, n=14)
DAEMO = oval((37.4700, 127.0800), 1500, 900, n=14)
ACHA = oval((37.5620, 127.1030), 700, 1300, n=12)
ANSAN = oval((37.5760, 126.9430), 600, 450, n=12)
GREEN = [BUGAK, INWANG, NAMSAN, BUKHAN, SURAK, GWANAK, UMYEON, DAEMO, ACHA, ANSAN]
YSQ_P = rect(37.5235, 126.9205, 37.5290, 126.9265)
BASE_P = [(37.5300, 126.9720), (37.5440, 126.9690), (37.5470, 126.9800), (37.5400, 126.9900), (37.5310, 126.9850)]

OUT_S = [(37.5500, 126.9500), (37.5600, 126.9690), SUNGNYE, (37.5480, 126.9800), (37.5320, 126.9680), (37.5380, 126.9450)]   # Mapo/Yongsan road (≈)
OUT_E = [HEUNGIN, (37.5760, 127.0200), (37.5680, 127.0300), (37.5600, 127.0150), GWANGHUI]   # outside the east gate (≈)
OUT_W = [DONUI, (37.5730, 126.9640), (37.5740, 126.9530), (37.5620, 126.9520), SOUI]       # outside the west gate (≈)
COLONIAL_S = [(37.5520, 126.9650), (37.5700, 126.9650), (37.5690, 127.0100), (37.5560, 127.0100), (37.5500, 126.9950)]
YONGSAN_P = [(37.5260, 126.9550), (37.5480, 126.9550), (37.5500, 126.9950), (37.5300, 126.9980)]
YDP_P = [(37.5050, 126.8800), (37.5380, 126.8800), (37.5380, 126.9200), (37.5050, 126.9300)]
NE_1936 = [(37.5750, 127.0100), (37.6000, 127.0050), (37.6050, 127.0550), (37.5750, 127.0600), (37.5600, 127.0350)]
NW_1936 = [(37.5500, 126.9200), (37.5780, 126.9250), (37.5780, 126.9500), (37.5550, 126.9550)]
GANGBUK = [(37.5300, 126.8800), (37.5900, 126.8800), (37.6400, 126.9100), (37.6700, 127.0000), (37.6500, 127.0700),
           (37.6000, 127.1100), (37.5450, 127.1100), (37.5300, 127.0500), (37.5300, 126.9500)]
YEOUI_P = [(37.5180, 126.9200), (37.5330, 126.9120), (37.5330, 126.9330), (37.5230, 126.9450), (37.5170, 126.9380)]
GANGNAM_P = [(37.4800, 127.0000), (37.5270, 127.0050), (37.5270, 127.0700), (37.4900, 127.0750), (37.4700, 127.0400)]
JAMSIL_P = [(37.4950, 127.0750), (37.5250, 127.0750), (37.5250, 127.1200), (37.4950, 127.1200)]
SW_P = [(37.4700, 126.8500), (37.5150, 126.8500), (37.5150, 126.9900), (37.4700, 126.9900)]
WEST_P = [(37.5150, 126.8000), (37.5800, 126.8000), (37.5800, 126.8800), (37.5150, 126.8800)]
NE_P = [(37.5800, 127.0300), (37.6900, 127.0300), (37.6900, 127.1000), (37.5800, 127.1000)]
SE_P = [(37.4800, 127.0750), (37.5700, 127.0900), (37.5700, 127.1800), (37.4800, 127.1800)]
SEOUL_LIMIT = [(37.4300, 126.7900), (37.5700, 126.7700), (37.6900, 126.9000), (37.7000, 127.0900), (37.5800, 127.1900),
               (37.4500, 127.1600), (37.4300, 127.0000)]
REGION = [(37.3300, 126.6600), (37.7600, 126.6600), (37.7700, 127.2900), (37.3300, 127.2900)]


def D(name, style, poly, frm, to, dens, grain, grow_, **kw):
    d = {"name": name, "style": style, "poly": L(poly), "from": frm, "to": to, "density": dens, "grain_m": grain,
         "grow_from": list(grow_)}
    d.update(kw); return d


districts = [
 D("Hanyang, first city (≈)", "medieval", WALLP, 1394, 1430, 0.55, 48, CENTRE, holes=PALACES,
   fade=[1592.45, 1593.2, 0.4]),
 D("Outside the south gate (≈)", "medieval", OUT_S, 1450, 1560, 0.35, 60, SUNGNYE, fade=[1592.45, 1593.2, 0.4]),
 D("Hanseong rebuilt (≈)", "medieval", WALLP, 1600, 1720, 0.65, 46, CENTRE, holes=PALACES[1:]),
 D("Outside the south gate grows (≈)", "medieval", OUT_S, 1650, 1789, 0.5, 55, SUNGNYE),
 D("Outside the east gate (≈)", "medieval", OUT_E, 1680, 1789, 0.45, 55, HEUNGIN),
 D("Outside the west gate (≈)", "medieval", OUT_W, 1680, 1789, 0.45, 55, DONUI),
 D("Late Joseon city (≈)", "medieval", WALLP, 1865, 1905, 0.72, 44, CENTRE, holes=PALACES, fade=[1950.5, 1951.1, 0.5]),
 D("Colonial city centre (≈)", "georgian", COLONIAL_S, 1910, 1935, 0.7, 60, (37.5620, 126.9800), holes=[L(NAMSAN)],
   fade=[1950.5, 1951.1, 0.45]),
 D("Yongsan (≈)", "industrial", YONGSAN_P, 1906, 1940, 0.45, 80, (37.5400, 126.9650), holes=[L(BASE_P)],
   fade=[1950.5, 1951.1, 0.5]),
 D("Yeongdeungpo (≈)", "industrial", YDP_P, 1936, 1949, 0.5, 90, (37.5200, 126.9050), fade=[1950.5, 1951.1, 0.55]),
 D("North-east suburbs 1936 (≈)", "suburb", NE_1936, 1936, 1949, 0.45, 85, (37.5800, 127.0300), fade=[1950.5, 1951.1, 0.55]),
 D("Sincheon side 1936 (≈)", "suburb", NW_1936, 1936, 1949, 0.45, 85, (37.5650, 126.9400), fade=[1950.5, 1951.1, 0.55]),
 D("Rebuilt Gangbuk (≈)", "suburb", GANGBUK, 1953, 1968, 0.55, 100, CENTRE, holes=PALACES + [L(BASE_P)] + [L(p) for p in GREEN]),
 D("Yeouido (≈)", "highrise", YEOUI_P, 1970, 1986, 0.6, 120, (37.5250, 126.9300), holes=[L(YSQ_P)]),
 D("Yeongdong / Gangnam (≈)", "modern", GANGNAM_P, 1968, 1990, 0.6, 120, (37.5150, 127.0200), grid_deg=20),
 D("Jamsil (≈)", "highrise", JAMSIL_P, 1974, 1988, 0.55, 130, (37.5100, 127.0900)),
 D("South-west: Guro, Gwanak, Dongjak (≈)", "suburb", SW_P, 1965, 1990, 0.5, 130, (37.5050, 126.9300), holes=[L(GWANAK)]),
 D("West: Gangseo, Yangcheon (≈)", "highrise", WEST_P, 1975, 2000, 0.5, 150, (37.5350, 126.8700)),
 D("North-east: Nowon, Dobong, Jungnang (≈)", "highrise", NE_P, 1980, 1997, 0.5, 150, (37.6000, 127.0500),
   holes=[L(SURAK)]),
 D("South-east: Songpa, Gangdong (≈)", "highrise", SE_P, 1980, 2000, 0.5, 150, (37.5150, 127.1000),
   holes=[L(JAMSIL_P), L(ACHA)]),
 D("Capital region beyond the city (≈)", "suburb", REGION, 1985, 2024, 0.28, 240, (37.5500, 126.9900),
   holes=[L(SEOUL_LIMIT)] + [L(p) for p in GREEN]),
]

landmarks = [
 {"type": "temple", "name": T("Jongmyo", "Jongmyo"), "at": list(JONGMYO), "built": 1394.75,
  "removed": 1592.45, "rise_s": 4, "size_m": [100, 22, 12], "scale": 1.4, "colors": {"wall": "#b8473a", "roof": "#3f4a4c"}},
 {"type": "temple", "name": T("Jongmyo (rebuilt)", "Jongmyo (yeniden)"), "at": list(JONGMYO), "built": 1601, "rise_s": 4,
  "size_m": [100, 22, 12], "scale": 1.4, "colors": {"wall": "#b8473a", "roof": "#3f4a4c"}},
 {"type": "palace", "name": T("Gyeongbokgung", "Gyeongbokgung"), "at": list(GYEONG), "built": 1395, "removed": 1592.45,
  "rise_s": 6, "size_m": [220, 150, 18], "scale": 1.3, "rot_deg": 90, "colors": {"wall": "#c0503f", "roof": "#3f4a4c"}},
 {"type": "palace", "name": T("Gyeongbokgung (rebuilt)", "Gyeongbokgung (yeniden)"), "at": list(GYEONG), "built": 1865.3,
  "rise_s": 6, "size_m": [220, 150, 18], "scale": 1.3, "rot_deg": 90, "colors": {"wall": "#c0503f", "roof": "#3f4a4c"}},
 {"type": "palace", "name": T("Changdeokgung", "Changdeokgung"), "at": list(CHANGD), "built": 1405, "removed": 1592.45,
  "rise_s": 6, "size_m": [180, 120, 16], "scale": 1.3, "colors": {"wall": "#c0503f", "roof": "#3f4a4c"}},
 {"type": "palace", "name": T("Changdeokgung (restored)", "Changdeokgung (onarılmış)"), "at": list(CHANGD), "built": 1609,
  "rise_s": 6, "size_m": [180, 120, 16], "scale": 1.3, "colors": {"wall": "#c0503f", "roof": "#3f4a4c"}},
 {"type": "tower", "name": T("Sungnyemun", "Sungnyemun"), "at": list(SUNGNYE), "built": 1398, "rise_s": 4,
  "size_m": [30, 14, 21], "scale": 1.6, "colors": {"wall": "#9a8f80", "roof": "#3f4a4c"}},
 {"type": "tower", "name": T("Heunginjimun", "Heunginjimun"), "at": list(HEUNGIN), "built": 1398, "rise_s": 4,
  "size_m": [30, 14, 20], "scale": 1.6, "colors": {"wall": "#9a8f80", "roof": "#3f4a4c"}},
 {"type": "tower", "name": T("Donuimun", "Donuimun"), "at": list(DONUI), "built": 1396.5, "removed": 1915.5, "rise_s": 4,
  "size_m": [24, 12, 16], "scale": 1.6, "colors": {"wall": "#9a8f80", "roof": "#3f4a4c"}},
 {"type": "tower", "name": T("Souimun", "Souimun"), "at": list(SOUI), "built": 1396.5, "removed": 1914.5, "rise_s": 4,
  "size_m": [18, 10, 12], "scale": 1.5, "colors": {"wall": "#9a8f80", "roof": "#3f4a4c"}},
 {"type": "box", "name": T("Independence Gate", "Bağımsızlık Kapısı"), "at": list(INDEP), "built": 1897, "rise_s": 3,
  "size_m": [12, 8, 14], "scale": 1.6, "colors": {"wall": "#d8d2c4", "roof": "#a9a39a"}},
 {"type": "cathedral", "name": T("Myeongdong Cathedral", "Myeongdong Katedrali"), "at": list(MYEONG), "built": 1897,
  "rise_s": 6, "size_m": [70, 28, 45], "scale": 1.3, "rot_deg": 90, "colors": {"wall": "#9b4a36", "roof": "#4f4a48"}},
 {"type": "box", "name": T("Gyeongseong Prison", "Gyeongseong Hapishanesi"), "at": list(PRISON), "built": 1908.8,
  "rise_s": 3, "size_m": [120, 80, 8], "colors": {"wall": "#8c5b48", "roof": "#5d5a57"}},
 {"type": "palace", "name": T("Government-General Building", "Genel Valilik Binası"), "at": list(GOVGEN), "built": 1916.5,
  "removed": 1996, "rise_s": 9, "size_m": [130, 70, 28], "scale": 1.2, "colors": {"wall": "#d9d4c8", "roof": "#6f8f86"}},
 {"type": "station", "name": T("Gyeongseong Station", "Gyeongseong İstasyonu"), "at": list(STATION), "built": 1922,
  "rise_s": 6, "size_m": [90, 40, 18], "scale": 1.3, "rot_deg": 0, "colors": {"wall": "#a65a43", "roof": "#4f6a66"}},
 {"type": "stadium", "name": T("Keijō Stadium", "Keijō Stadyumu"), "at": list(STADIUM), "built": 1925.3, "removed": 2008,
  "rise_s": 5, "size_m": [220, 160, 14], "colors": {"wall": "#cfc8b8"}},
 {"type": "dome_arena", "name": T("Dongdaemun Design Plaza", "Dongdaemun Tasarım Plazası"), "at": list(DDP), "built": 2009,
  "rise_s": 8, "size_m": [200], "colors": {"wall": "#dfe3e6"}},
 {"type": "tower", "name": T("N Seoul Tower", "N Seul Kulesi"), "at": list(NTOWER), "built": 1969.95, "rise_s": 8,
  "size_m": [16, 16, 236], "colors": {"wall": "#e4e6e8", "roof": "#c9cdd1"}},
 {"type": "parliament", "name": T("National Assembly", "Millî Meclis"), "at": list(ASSEMBLY), "built": 1969, "rise_s": 10,
  "size_m": [120, 120, 40], "colors": {"wall": "#e2e0d8", "roof": "#6e8f88"}},
 {"type": "skyscraper", "name": T("63 Building", "63 Binası"), "at": list(B63), "built": 1981, "rise_s": 8,
  "size_m": [40, 40, 249], "colors": {"wall": "#d9b46a", "roof": "#c9a35a"}},
 {"type": "stadium", "name": T("Olympic Stadium", "Olimpiyat Stadı"), "at": list(OSTAD), "built": 1977.9, "rise_s": 12,
  "size_m": [300, 240, 40], "colors": {"wall": "#e3e7ea"}},
 {"type": "skyscraper", "name": T("Lotte World Tower", "Lotte World Tower"), "at": list(LOTTE), "built": 2012, "rise_s": 10,
  "size_m": [60, 60, 555], "colors": {"wall": "#dfe7ec", "roof": "#cfd9df"}},
]


def wall(name, path, built, removed, height="mid", towers=0, **kw):
    d = {"name": name, "path": L(path), "built": built, "height": height, "towers_m": towers}
    if removed is not None: d["removed"] = removed
    d.update(kw); return d


walls = [
 wall("City wall, mountain ridges (≈)", WALL_MTN_N, 1396, None, height="mid"),
 wall("City wall over Namsan (≈)", WALL_MTN_S, 1396, None, height="mid"),
 wall("City wall, west flat stretch (≈)", WALL_W_FLAT, 1396, 1915.5, height="mid"),
 wall("City wall, east flat stretch (≈)", WALL_E_FLAT, 1396, 1925, height="mid"),
]

RBR = [(37.5243, 126.9530), (37.5150, 126.9505)]   # ≈ line through the WP point 37.5196, 126.9518
HBR = [(37.5242, 126.9640), (37.5085, 126.9520)]   # ≈ line through the WP point 37.51583, 126.95778 (over Nodeulseom)
NBR = [(37.5300, 127.0110), (37.5180, 127.0175)]   # ≈ Third Hangang (Hannam) Bridge
bridges = [
 {"name": "Hangang Railway Bridge", "path": L(RBR), "built": 1900.5, "style": "iron", "width_m": 14},
 {"name": "Hangang Bridge (first)", "path": L(HBR), "built": 1917, "removed": 1950.49, "style": "iron", "width_m": 16},
 {"name": "Hangang Bridge (restored)", "path": L(HBR), "built": 1954, "style": "iron", "width_m": 20},
 {"name": "Third Hangang Bridge", "path": L(NBR), "built": 1969.9, "style": "modern", "width_m": 26},
]

roads = [
 {"name": "Seoul–Chemulpo railway (≈)", "path": L([STATION, (37.5450, 126.9690), (37.5300, 126.9620), RBR[0], RBR[1],
   (37.5135, 126.9420), (37.5160, 126.9060), (37.5000, 126.8600), (37.4850, 126.7500), (37.4750, 126.6700)]),
  "from": 1900.5, "kind": "rail", "width_m": 14},
 {"name": "Gyeongbu Expressway (≈)", "path": L([NBR[1], (37.5050, 127.0230), (37.4850, 127.0330), (37.4600, 127.0420),
   (37.4200, 127.0600), (37.3500, 127.1000)]), "from": 1970.5, "kind": "motorway", "width_m": 30},
 {"name": "Cheonggye Elevated Highway (≈)", "path": L([(37.5695, 126.9860), (37.5700, 127.0050), (37.5690, 127.0200),
   (37.5665, 127.0330), (37.5640, 127.0430)]), "from": 1975.5, "to": 2003.6, "kind": "motorway", "width_m": 16},
 {"name": "Sejong-daero (≈)", "path": L([(37.5755, 126.9768), (37.5660, 126.9772), SUNGNYE]), "from": 1395,
  "kind": "avenue", "width_m": 40},
 {"name": "Jongno (≈)", "path": L([(37.5705, 126.9770), (37.5703, 126.9900), (37.5712, 127.0000), HEUNGIN]),
  "from": 1395, "kind": "road", "width_m": 22},
]

FIRE_CITY = [(37.5620, 126.9700), (37.5800, 126.9700), (37.5830, 127.0000), (37.5650, 127.0080), (37.5580, 126.9850)]
fires = [
 {"year": 1592.45, "poly": L(FIRE_CITY), "duration_s": 6, "plumes": 7},
 {"year": 1950.5, "poly": L([(37.5550, 126.9600), (37.5780, 126.9650), (37.5760, 127.0150), (37.5550, 127.0150)]),
  "duration_s": 6, "plumes": 6},
]
smoke = [
 {"at": list(GYEONG), "from": 1592.4, "to": 1593.2, "scale": 0.4},
 {"at": list(CHANGD), "from": 1592.4, "to": 1593.2, "scale": 0.35},
 {"at": list(HANBR), "from": 1950.48, "to": 1950.75, "scale": 0.3},
 {"at": list(CENTRE), "from": 1950.6, "to": 1951.2, "scale": 0.45},
 {"at": list(SUNGNYE), "from": 2008.1, "to": 2008.6, "scale": 0.25},
]


def lab(en, tr, at, frm=None, to=None, kind="place", now=None, lift=None):
    d = {"text": T(en, tr), "at": list(at), "kind": kind}
    if frm is not None: d["from"] = frm
    if to is not None: d["to"] = to
    if now: d["now"] = T(*now)
    if lift: d["lift_m"] = lift
    return d


labels = [
 lab("HAN RIVER", "HAN NEHRİ", (37.5180, 126.9900), kind="water", to=1899),
 lab("HAN RIVER", "HAN NEHRİ", (37.5280, 127.0500), kind="water", frm=1963, to=1974),
 lab("Jongmyo", "Jongmyo", JONGMYO, 1394, 1394.9, lift=20),
 lab("Gyeongbokgung", "Gyeongbokgung", GYEONG, 1395, 1395.9, lift=30),
 lab("Mount Bugak", "Bugak Dağı", (37.5935, 126.9730), 1396, 1397, kind="region"),
 lab("Namsan", "Namsan", (37.5512, 126.9882), 1396, 1397, kind="region"),
 lab("Sungnyemun", "Sungnyemun", SUNGNYE, 1398, 1404, now=("Namdaemun", "Namdaemun"), lift=30),
 lab("Changdeokgung", "Changdeokgung", CHANGD, 1405, 1405.9, lift=30),
 lab("Cheonggyecheon", "Cheonggyecheon", (37.5695, 126.9950), 1406, 1427, kind="water"),
 lab("Gyeongbokgung (ruins)", "Gyeongbokgung (harabe)", GYEONG, 1601, 1703, lift=10),
 lab("Changdeokgung", "Changdeokgung", CHANGD, 1601, 1703, lift=30),
 lab("Gyeongbokgung", "Gyeongbokgung", GYEONG, 1865, 1868, lift=30),
 lab("Heunginjimun", "Heunginjimun", HEUNGIN, 1869, 1896, now=("Dongdaemun", "Dongdaemun"), lift=30),
 lab("Independence Gate", "Bağımsızlık Kapısı", INDEP, 1897, 1899, lift=20),
 lab("Myeongdong Cathedral", "Myeongdong Katedrali", MYEONG, 1897, 1899, lift=50),
 lab("Hangang Railway Bridge", "Hangang Demiryolu Köprüsü", RAILBR, 1900.5, 1907, lift=15),
 lab("Gyeongseong Prison", "Gyeongseong Hapishanesi", PRISON, 1908.8, 1909.99,
     now=("Seodaemun Prison History Hall", "Seodaemun Hapishane Tarihi Müzesi"), lift=15),
 lab("Donuimun (West Gate)", "Donuimun (Batı Kapısı)", DONUI, 1910, 1915.5,
     now=("a memorial marks the site", "yerinde bir anıt var"), lift=25),
 lab("Government-General Building", "Genel Valilik Binası", GOVGEN, 1926, 1935,
     now=("torn down 1995–96; palace restored", "1995–96'da yıkıldı; saray onarıldı"), lift=30),
 lab("Gyeongseong Station", "Gyeongseong İstasyonu", STATION, 1925, 1935,
     now=("Culture Station Seoul 284", "Kültür İstasyonu Seul 284"), lift=20),
 lab("Keijō Stadium", "Keijō Stadyumu", STADIUM, 1925.8, 1935, now=("Dongdaemun Design Plaza", "Dongdaemun Tasarım Plazası"), lift=15),
 lab("Yeouido airfield", "Yeouido havaalanı", YEOUIDO, 1936, 1968, now=("National Assembly", "Millî Meclis")),
 lab("Yeongdeungpo", "Yeongdeungpo", GU["Yeongdeungpo"], 1936),
 lab("Hangang Bridge", "Hangang Köprüsü", HANBR, 1950.48, 1950.7, lift=15),
 lab("Seongbuk", "Seongbuk", GU["Seongbuk"], 1949),
 lab("US Army base, Yongsan", "ABD Ordusu üssü, Yongsan", YONGSAN, 1953, 1991,
     now=("National Museum, Family Park", "Ulusal Müze, Aile Parkı")),
 lab("Yeongdong", "Yeongdong", GANGNAM, 1966, 1974, now=("Gangnam", "Gangnam")),
 lab("Cheonggye Overpass", "Cheonggye Üstgeçidi", (37.5700, 127.0050), 1976, 2004.9,
     now=("Cheonggyecheon stream", "Cheonggyecheon deresi")),
 lab("May 16 Square", "16 Mayıs Meydanı", YSQ, 1972, 1998, now=("Yeouido Park", "Yeouido Parkı")),
 lab("Gwanak", "Gwanak", GU["Gwanak"], 1973), lab("Dobong", "Dobong", GU["Dobong"], 1973),
 lab("Gangnam", "Gangnam", GU["Gangnam"], 1975),
 lab("Eunpyeong", "Eunpyeong", GU["Eunpyeong"], 1979), lab("Gangdong", "Gangdong", GU["Gangdong"], 1979),
 lab("Guro", "Guro", GU["Guro"], 1980), lab("Dongjak", "Dongjak", GU["Dongjak"], 1980),
 lab("Olympic Stadium", "Olimpiyat Stadı", OSTAD, 1984.7, 1991, lift=50),
 lab("Songpa", "Songpa", GU["Songpa"], 1988), lab("Jungnang", "Jungnang", GU["Jungnang"], 1988),
 lab("Nowon", "Nowon", GU["Nowon"], 1988), lab("Seocho", "Seocho", GU["Seocho"], 1988),
 lab("Yangcheon", "Yangcheon", GU["Yangcheon"], 1988),
 lab("Gangbuk", "Gangbuk", GU["Gangbuk"], 1995), lab("Geumcheon", "Geumcheon", GU["Geumcheon"], 1995),
 lab("Gwangjin", "Gwangjin", GU["Gwangjin"], 1995),
 lab("Sungnyemun", "Sungnyemun", SUNGNYE, 2008, 2013, lift=30),
 lab("Dongdaemun Design Plaza", "Dongdaemun Tasarım Plazası", DDP, 2014, 2016, lift=30),
 lab("Lotte World Tower", "Lotte World Tower", LOTTE, 2017, 2025, lift=580),
]

city = {
 "slug": "seoul", "seed": 1394, "long_ok": True,
 "name": T("Seoul", "Seul"),
 "intro": T("630 Years in 9 Minutes", "9 Dakikada 630 Yıl"), "intro_seconds": 3,
 "cold_open": {"seconds": 7, "hold": 4.5, "kicker": T("630 years · from a royal capital to a megacity", "630 yıl · bir kraliyet başkentinden megakente"),
               "camera": {"center": [37.5450, 126.9900], "dist_km": 18.0}},
 "people_notes": True,
 "closing_question": T("When did your family's story in Seoul begin?", "Ailenizin Seul hikâyesi hangi yıl başladı?"),
 "music": {"style": "eras"},
 "geo": {"bbox": [37.30, 126.60, 37.80, 127.35], "cell_m": 120, "core_bbox": [37.50, 126.90, 37.61, 127.06],
         "core_cell_m": 30, "lakes_from": 1971},
 "view": {"azimuth_deg": 0, "pitch_deg": 46, "fov": 34},
 "render": {"vertical_exaggeration": 1.4},
 "segments": S,
 "districts": districts,
 "walls": walls, "bridges": bridges, "roads": roads, "landmarks": landmarks,
 "fires": fires, "smoke": smoke,
 "open_spaces": [{"name": n, "poly": L(p)} for n, p in [
  ("Bugaksan (≈)", BUGAK), ("Inwangsan (≈)", INWANG), ("Namsan (≈)", NAMSAN), ("Bukhansan (≈)", BUKHAN),
  ("Suraksan (≈)", SURAK), ("Gwanaksan (≈)", GWANAK), ("Umyeonsan (≈)", UMYEON), ("Daemosan (≈)", DAEMO),
  ("Achasan (≈)", ACHA), ("Ansan (≈)", ANSAN), ("Gyeongbokgung grounds (≈)", GYEONG_P),
  ("Changdeokgung grounds (≈)", CHANGD_P), ("Jongmyo grounds (≈)", JONGMYO_P), ("Yeouido Square / Park (≈)", YSQ_P)]],
 "labels": labels,
 "youtube": {
  "title": T("Seoul: 630 Years in 9 Minutes (3D Timelapse)", "Seul: 9 Dakikada 630 Yıl (3D Timelapse)"),
  "description": T(
   "In 1394 King Taejo of Joseon moved his capital to Hanyang, between the Han River and four mountains. Watch Seoul grow "
   "from that walled royal city — Gyeongbokgung, Jongmyo, an 18.6 km wall and the Great South Gate — through the Japanese "
   "invasion of 1592, the rebuilding of the palaces, the first bridge over the Han in 1900, Japanese rule as Keijō, "
   "liberation, the Korean War, the expansion of 1963, the rise of Gangnam, Yeouido and Jamsil, the 1988 Olympics, the "
   "return of the Cheonggyecheon and the Lotte World Tower — up to about 9.3 million people today, with the year and the "
   "population on screen.",
   "1394'te Joseon Kralı Taejo başkentini Han Nehri ile dört dağ arasındaki Hanyang'a taşıdı. Seul'ün bu surlu kraliyet "
   "şehrinden — Gyeongbokgung, Jongmyo, 18,6 km'lik sur ve Büyük Güney Kapısı — 1592 Japon istilası, sarayların yeniden "
   "inşası, 1900'de Han üzerindeki ilk köprü, Keijō adıyla Japon yönetimi, kurtuluş, Kore Savaşı, 1963 genişlemesi, "
   "Gangnam, Yeouido ve Jamsil'in yükselişi, 1988 Olimpiyatları, Cheonggyecheon'un geri dönüşü ve Lotte World Tower "
   "üzerinden büyümesini izleyin — bugünkü yaklaşık 9,3 milyon kişiye kadar; yıl ve nüfus ekranda."),
  "tags": ["seoul history", "history of seoul", "hanyang", "joseon dynasty", "3d timelapse", "city evolution",
           "how seoul grew", "seoul timelapse", "korea history", "gyeongbokgung", "gangnam history", "urban history"],
  "hashtags": ["#Seoul", "#History", "#Timelapse"],
  "playlist": T("Cities of Asia", "Asya Şehirleri"),
  "thumb": {"line1": T("Seoul", "Seul"), "line2": T("1394 → TODAY", "1394 → BUGÜN"),
            "line3": T("From a royal capital to a megacity", "Kraliyet başkentinden megakente"),
            "extra": "&pitch=30&az=0&cam=37.5720,126.9850,4.0", "style": "v2"},
 },
 "sources": [],
}
total = sum(s_["seconds"] for s_ in S) + city["cold_open"]["seconds"]
mins = round(total / 60)
city["intro"] = T(f"630 Years in {mins} Minutes", f"{mins} Dakikada 630 Yıl")
city["youtube"]["title"] = T(f"Seoul: 630 Years in {mins} Minutes (3D Timelapse)",
                             f"Seul: {mins} Dakikada 630 Yıl (3D Timelapse)")
city["sources"] = json.load(open(os.path.join(HERE, "_sources.json")))
json.dump(city, open(os.path.join(HERE, "city.json"), "w"), ensure_ascii=False, indent=1)
print("segments", len(S), "duration", total, "s =", f"{int(total) // 60}:{int(total) % 60:02d}")
