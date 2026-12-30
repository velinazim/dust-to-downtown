"""Builds cities/tokyo/city.json. Every date/figure is from research.md (sources listed there and in _sources.json).
Run: python3 cities/tokyo/_build.py
Landmark points are Wikipedia/Wikiwand/GeoNames/structurae/aroundus coordinates where research.md says so; districts,
fill zones and the few points marked ≈ are simplified reconstructions placed next to sourced points.
Landfill: the modern map is land where Tokyo has made land in the bay since 1590. Each fill zone below is the modern
land inside a rough zone polygon (earlier zones take precedence); zones are clipped against geo.json (modern land, core
layer) when it exists. Without geo.json (first preview) they are left out."""
import json, math, os

T = lambda en, tr: {"en": en, "tr": tr}
HERE = os.path.dirname(os.path.abspath(__file__))
LAT0 = 35.68
KX, KY = 111.32 * math.cos(math.radians(LAT0)), 110.574
rect = lambda s, w, n, e: [(s, w), (n, w), (n, e), (s, e)]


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
PALACE = (35.6825, 139.7521)        # Imperial Palace (Wikiwand Kōkyo) = site of Edo Castle
NIJU = (35.68004, 139.75468)        # Nijūbashi (aroundus)
NIHONBASHI = (35.68399, 139.77448)  # aroundus
SENSOJI = (35.71472, 139.79675)     # WP
KANEIJI = (35.71222, 139.77111)     # Ueno Park (Wikiwand) = grounds of the old Kan'ei-ji (NDL)
TOSHOGU = (35.7154, 139.7706)       # Ueno Tōshō-gū (WP)
SENJU_B = (35.73937, 139.79755)     # Senju Ōhashi (aroundus)
RYOGOKU_B = (35.69431, 139.78872)   # Ryōgoku Bridge (WP)
AZUMA_B = (35.71011, 139.79893)     # Azuma Bridge (aroundus)
HONGANJI = (35.66647, 139.77231)    # Tsukiji Hongan-ji (WP)
DAIBA3 = (35.63349, 139.77188)      # Daiba Park = battery No. 3 (aroundus)
SHIMBASHI = (35.66583, 139.76139)   # first Shimbashi station site (WP Shiodome Freight Terminal)
TOKYO_STN = (35.68083, 139.76694)   # aroundus
WAKO = (35.67170, 139.76500)        # Ginza Wakō (structurae)
HIBIYA = (35.67369, 139.75606)      # Hibiya Park (WP)
RYOUNKAKU = (35.71557, 139.79338)   # WP
YASUKUNI = (35.69396, 139.74269)    # WP
YOKOAMI = (35.69953, 139.79669)     # Yokoamichō Park (WP)
UENO_STN = (35.71341, 139.77654)    # mapcarta
BUDOKAN = (35.6933, 139.7500)       # WP
NAT_STAD = (35.67806, 139.71472)    # olympedia
YOYOGI_G = (35.6675, 139.7003)      # WP
RAINBOW = (35.63651, 139.76315)     # structurae (one point)
FUJITV = (35.62679, 139.77415)      # WP
HANEDA = (35.55333, 139.78111)      # WP
SHINJUKU = (35.69056, 139.69944)    # WP (station)
SHIBUYA = (35.65950, 139.70056)     # WP (crossing)
SUNSHINE = (35.72958, 139.71778)    # Wikiwand
TSUKIJI_M = (35.66536, 139.77053)   # aroundus
TOYOSU = (35.64333, 139.78167)      # WP
MORI_T = (35.66044, 139.72938)      # GeoNames
AZABUDAI = (35.66056, 139.74028)    # WP (complex)
GYOEN = (35.685, 139.710)           # WP (3 decimals)
FORUM = (35.67694, 139.76417)       # Wikiwand
NINGYOCHO = (35.68631, 139.78228)   # Ningyōchō station (WP) ≈ for the first Yoshiwara "near Nihonbashi"
SHIN_YOSHI = (35.72399, 139.79569)  # aroundus
AKIHABARA = (35.69820, 139.77400)   # structurae
IKEBUKURO = (35.73028, 139.71139)   # WP
SHINAGAWA = (35.62861, 139.73917)   # WP
TMG = (35.68972, 139.69222)         # Wikiwand 35°41′23″N 139°41′32″E
SKYTREE = (35.7101, 139.8107)       # Wikiwand
TOWER = (35.65861, 139.74556)       # ≈ Tokyo Tower, 4-2-8 Shiba-koen (skyscrapercenter address; point next to Zōjō-ji)
MEIJI = (35.6764, 139.6993)         # ≈ Meiji Shrine (no coordinates on the pages opened; placed in the Yoyogi forest
                                    #   north of the Yoyogi gymnasium point)
KEEP = (35.6878, 139.7544)          # ≈ keep base (Tenshudai) in the north of the castle (no coordinates found)

# ------------------------------------------------------------------ timeline
def seg(frm, to, sec, era, city, title=None, sub=None, pop=None, cam=None, chapter=None):
    d = {"from": frm, "to": to, "seconds": sec, "era": era, "city_name": city}
    if title: d["title"] = title; d["sub"] = sub
    if pop is not None: d["population"] = pop
    if cam: d["camera"] = {"center": [cam[0], cam[1]], "dist_km": cam[2]}
    if chapter: d["chapter"] = chapter
    return d


MED = T("Medieval Japan", "Orta Çağ Japonyası"); EDO_P = T("Edo Period", "Edo Dönemi")
MEIJI_E = T("Meiji and Taishō", "Meiji ve Taişo"); WAR = T("Earthquake and War", "Deprem ve Savaş")
POST = T("Postwar Boom", "Savaş Sonrası Patlama"); TODAY = T("Today", "Bugün")
EDO = T("Edo", "Edo"); TKY = T("Tokyo", "Tokyo")

# Population counter (research.md "Population"). Anchors are sourced; between them log-interpolated.
# 1600–1867 = Edo (scholars' estimates incl. samurai); 1869–1940 = the city (15 wards, 35 from 1932);
# from 1944 = Tokyo Metropolis (city + prefecture, merged 1943). No figure before 1600.
ANCH = [(1600, 60000), (1609, 150000), (1650, 430000), (1721, 1000000), (1750, 1220000), (1850, 1150000),
        (1867, 1150000), (1869, 674447), (1873, 600000), (1891, 1161800), (1898, 1440121), (1908, 2186079),
        (1920, 2173201), (1930, 2070913), (1932, 4900000), (1940, 6778804), (1944, 7271001), (1945.2, 7271001),
        (1945.75, 3488284), (1950, 6277500), (1955, 8037084), (1965, 10869244), (1995, 11773602), (2000, 12064101),
        (2005, 12576611), (2010, 13159417), (2015, 13515272), (2020, 14047594), (2025, 14246219), (2026, 14246219)]


def P(y):
    for (y0, p0), (y1, p1) in zip(ANCH, ANCH[1:]):
        if y0 <= y <= y1:
            u = (y - y0) / (y1 - y0); v = math.exp(math.log(p0) + (math.log(p1) - math.log(p0)) * u)
            return int(round(v, -2 if v < 100000 else -3))
    raise ValueError(y)


PI = lambda a, b: [P(a), P(b)]
S = [
 seg(1180, 1456, 12, MED, EDO, T("The Edo Clan", "Edo Klanı"),
     T("1180: Edo Shigenaga, whose family took its name from this place, holds the shore of the bay",
       "1180: Ailesi adını bu yerden alan Edo Shigenaga körfez kıyısındaki toprakları elinde tutar"),
     cam=(35.6850, 139.7600, 4.5), chapter=T("Before the Shoguns", "Şogunlardan Önce")),
 seg(1457, 1523, 12, MED, EDO, T("Ōta Dōkan's Castle", "Ōta Dōkan'ın Kalesi"),
     T("1457: Ōta Dōkan builds Edo Castle on a bluff above a cove of Edo Bay",
       "1457: Ōta Dōkan, Edo Körfezi'ndeki bir koya bakan yamaçta Edo Kalesi'ni kurar"),
     cam=(35.6840, 139.7560, 3.2)),
 seg(1524, 1589, 11, MED, EDO, T("The Hōjō Take Edo", "Hōjō'lar Edo'yu Alıyor"),
     T("1524: the Later Hōjō clan wins the castle; Hideyoshi defeats the Hōjō in 1590",
       "1524: Sonraki Hōjō klanı kaleyi ele geçirir; Hideyoshi 1590'da Hōjō'ları yener"),
     cam=(35.6840, 139.7580, 3.6)),
 seg(1590, 1602, 12, EDO_P, EDO, T("Tokugawa Ieyasu Arrives", "Tokugawa Ieyasu Geliyor"),
     T("1590: Ieyasu makes Edo his base; it is not yet a town in any real sense",
       "1590: Ieyasu Edo'yu merkezi yapar; burası henüz gerçek anlamda bir kasaba bile değildir"),
     pop=60000, cam=(35.6820, 139.7620, 4.0), chapter=T("The Shogun's City", "Şogunun Şehri")),
 seg(1603, 1603.95, 12, EDO_P, EDO, T("The Shogun's Capital", "Şogunun Başkenti"),
     T("1603: Ieyasu becomes shogun; the cove in front of the castle is filled with earth",
       "1603: Ieyasu şogun olur; kalenin önündeki koy toprakla doldurulur"),
     pop=PI(1603, 1603.95), cam=(35.6800, 139.7600, 3.4)),
 seg(1604, 1611, 11, EDO_P, EDO, T("Nihonbashi", "Nihonbashi"),
     T("1604: the Nihonbashi bridge becomes the starting point of Japan's five great roads",
       "1604: Nihonbashi köprüsü Japonya'nın beş büyük yolunun başlangıç noktası olur"),
     pop=PI(1604, 1611), cam=(35.6830, 139.7700, 3.0)),
 seg(1612, 1616, 11, EDO_P, EDO, T("The Silver Mint", "Gümüş Darphanesi"),
     T("1612: the shogunate's silver-coin mint opens here; the district is still called Ginza",
       "1612: Şogunluğun gümüş sikke darphanesi burada açılır; semtin adı bugün hâlâ Ginza"),
     pop=PI(1612, 1616), cam=(35.6740, 139.7650, 2.6)),
 seg(1617, 1623, 11, EDO_P, EDO, T("Yoshiwara", "Yoshiwara"),
     T("1617: the licensed Yoshiwara quarter is laid out near Nihonbashi",
       "1617: Ruhsatlı Yoshiwara mahallesi Nihonbashi yakınında kurulur"),
     pop=PI(1617, 1623), cam=(35.6850, 139.7760, 2.8)),
 seg(1624, 1634, 11, EDO_P, EDO, T("Kan'ei-ji Temple", "Kan'ei-ji Tapınağı"),
     T("1624: under the monk Tenkai, work begins on the great Kan'ei-ji temple on Ueno hill",
       "1624: Keşiş Tenkai'nin yönetiminde Ueno tepesinde büyük Kan'ei-ji tapınağının yapımı başlar"),
     pop=PI(1624, 1634), cam=(35.7050, 139.7700, 4.0)),
 seg(1635, 1652, 11, EDO_P, EDO, T("The Lords Move In", "Beyler Edo'ya Taşınıyor"),
     T("1635: Japan's feudal lords must now live in Edo every other year; their estates ring the castle",
       "1635: Derebeyleri artık iki yılda bir Edo'da yaşamak zorunda; konakları kaleyi sarar"),
     pop=PI(1635, 1652), cam=(35.6850, 139.7550, 5.5)),
 seg(1653, 1657.1, 11, EDO_P, EDO, T("Water From the Tama", "Tama'dan Gelen Su"),
     T("1653: a 43 km waterway is planned to carry the Tama River to Edo",
       "1653: Tama Nehri'ni Edo'ya taşıyacak 43 km'lik bir su yolu planlanır"),
     pop=PI(1653, 1657.1), cam=(35.6900, 139.7400, 6.5)),
 seg(1657.15, 1657.3, 13, EDO_P, EDO, T("The Great Fire of Meireki", "Büyük Meireki Yangını"),
     T("March 1657: fire burns 60–70% of Edo and the castle keep; over 100,000 people die",
       "Mart 1657: yangın Edo'nun %60–70'ini ve kalenin ana kulesini yakar; 100.000'den fazla kişi ölür"),
     pop=430000, cam=(35.6880, 139.7650, 5.0), chapter=T("Fire and a Million People", "Yangın ve Bir Milyon İnsan")),
 seg(1657.4, 1660, 11, EDO_P, EDO, T("Rebuilding Edo", "Edo Yeniden Kuruluyor"),
     T("Wider streets and firebreaks follow; in 1659 work begins on Ryōgoku Bridge over the Sumida",
       "Sokaklar genişler, yangın boşlukları açılır; 1659'da Sumida'da Ryōgoku Köprüsü'ne başlanır"),
     pop=PI(1657.4, 1660), cam=(35.6930, 139.7820, 3.4)),
 seg(1661, 1720, 11, EDO_P, EDO, T("Temples on New Land", "Yeni Topraklarda Tapınaklar"),
     T("Hongan-ji, burned in 1657, rises again on filled marsh at Tsukiji: 'built land'",
       "1657'de yanan Hongan-ji, Tsukiji'de doldurulmuş bataklıkta yeniden yükselir: 'yapılmış toprak'"),
     pop=PI(1661, 1720), cam=(35.6750, 139.7700, 4.0)),
 seg(1721, 1749, 11, EDO_P, EDO, T("A Million People", "Bir Milyon İnsan"),
     T("By 1721 an estimated one million people live in Edo, more than in London",
       "1721'de Edo'da tahminen bir milyon kişi yaşar; Londra'dan daha fazla"),
     pop=PI(1721, 1749), cam=(35.6900, 139.7600, 8.0)),
 seg(1750, 1852, 11, EDO_P, EDO, T("Edo at Its Peak", "Zirvedeki Edo"),
     T("1774: Azuma Bridge opens at Asakusa; estimates for Edo reach 1.2 million people",
       "1774: Asakusa'da Azuma Köprüsü açılır; Edo için tahminler 1,2 milyon kişiye ulaşır"),
     pop=PI(1750, 1852), cam=(35.6950, 139.7700, 8.5)),
 seg(1853, 1867.9, 12, EDO_P, EDO, T("The Black Ships", "Kara Gemiler"),
     T("1853: Perry's American ships arrive; Edo builds gun-battery islands in the bay",
       "1853: Perry'nin Amerikan gemileri gelir; Edo körfeze top bataryası adacıkları yapar"),
     pop=PI(1853, 1867.9), cam=(35.6500, 139.7650, 6.5), chapter=T("From Edo to Tokyo", "Edo'dan Tokyo'ya")),
 seg(1868, 1868.99, 12, MEIJI_E, TKY, T("Edo Becomes Tokyo", "Edo, Tokyo Oluyor"),
     T("3 September 1868: Edo is renamed Tokyo, 'Eastern Capital'; the Emperor moves into the castle",
       "3 Eylül 1868: Edo'nun adı Tokyo, yani 'Doğu Başkenti' olur; İmparator kaleye taşınır"),
     pop=PI(1868, 1868.99), cam=(35.6900, 139.7600, 5.0)),
 seg(1869, 1871.9, 11, MEIJI_E, TKY, T("Capital of Japan", "Japonya'nın Başkenti"),
     T("1869: Yasukuni Shrine is founded and Tsukiji becomes a settlement for foreigners",
       "1869: Yasukuni Tapınağı kurulur, Tsukiji yabancıların yerleşim bölgesi olur"),
     pop=PI(1869, 1871.9), cam=(35.6850, 139.7550, 4.5)),
 seg(1872, 1875, 12, MEIJI_E, TKY, T("Trains and Bricks", "Trenler ve Tuğlalar"),
     T("1872: Japan's first railway opens to Yokohama; after a fire, Ginza is rebuilt in brick",
       "1872: İlk demiryolu Yokohama'ya açılır; yangından sonra Ginza tuğlayla yeniden yapılır"),
     pop=PI(1872, 1875), cam=(35.6700, 139.7620, 2.6)),
 seg(1876, 1888, 11, MEIJI_E, TKY, T("Ueno Park", "Ueno Parkı"),
     T("1876: Ueno Park opens on the grounds of Kan'ei-ji, which burned in the fighting of 1868",
       "1876: Ueno Parkı, 1868'deki çatışmada yanan Kan'ei-ji'nin arazisinde açılır"),
     pop=PI(1876, 1888), cam=(35.7130, 139.7740, 2.6)),
 seg(1889, 1902, 11, MEIJI_E, TKY, T("Tokyo City", "Tokyo Şehri"),
     T("1 May 1889: Tokyo City is created with 15 wards; Asakusa's 12-storey tower opens in 1890",
       "1 Mayıs 1889: 15 ilçeli Tokyo Şehri kurulur; Asakusa'nın 12 katlı kulesi 1890'da açılır"),
     pop=PI(1889, 1902), cam=(35.7000, 139.7700, 7.0), chapter=T("Imperial Capital", "İmparatorluk Başkenti")),
 seg(1903, 1913, 11, MEIJI_E, TKY, T("Hibiya Park", "Hibiya Parkı"),
     T("1 June 1903: Hibiya Park, Japan's first Western-style park, opens where the cove once was",
       "1 Haziran 1903: Japonya'nın ilk Batı tarzı parkı Hibiya, bir zamanlar koyun olduğu yerde açılır"),
     pop=PI(1903, 1913), cam=(35.6760, 139.7590, 2.6)),
 seg(1914, 1919, 11, MEIJI_E, TKY, T("Tokyo Station", "Tokyo İstasyonu"),
     T("20 December 1914: Tokyo Station opens, designed by the architect Tatsuno Kingo",
       "20 Aralık 1914: Mimar Tatsuno Kingo'nun tasarladığı Tokyo İstasyonu açılır"),
     pop=PI(1914, 1919), cam=(35.6810, 139.7640, 2.2)),
 seg(1920, 1923.6, 11, MEIJI_E, TKY, T("Meiji Shrine", "Meiji Tapınağı"),
     T("November 1920: Meiji Shrine is dedicated in a new forest of 100,000 donated trees",
       "Kasım 1920: Meiji Tapınağı, bağışlanan 100.000 ağaçlık yeni bir ormanda açılır"),
     pop=PI(1920, 1923.6), cam=(35.6800, 139.7100, 4.0)),
 seg(1923.66, 1923.75, 13, WAR, TKY, T("The Great Kantō Earthquake", "Büyük Kantō Depremi"),
     T("11:58, 1 September 1923: an M7.9 quake and firestorms kill 105,000–142,000 people",
       "1 Eylül 1923, 11.58: 7,9'luk deprem ve yangın fırtınaları 105.000–142.000 kişiyi öldürür"),
     pop=P(1923.66), cam=(35.6950, 139.7800, 6.0), chapter=T("Earthquake and War", "Deprem ve Savaş")),
 seg(1923.8, 1931, 11, WAR, TKY, T("Rebuilding the Capital", "Başkent Yeniden Kuruluyor"),
     T("Gotō Shinpei's plan adds roads and parks; Tokyo's first subway opens in 1927",
       "Gotō Shinpei'nin planı yeni yollar ve parklar ekler; Tokyo'nun ilk metrosu 1927'de açılır"),
     pop=PI(1923.8, 1931), cam=(35.7000, 139.7850, 4.5)),
 seg(1932, 1942, 11, WAR, TKY, T("Greater Tokyo", "Büyük Tokyo"),
     T("1932: Tokyo City absorbs its suburbs, growing to 35 wards and about 4.9 million people",
       "1932: Tokyo Şehri banliyölerini katarak 35 ilçeye ve yaklaşık 4,9 milyon kişiye ulaşır"),
     pop=PI(1932, 1942), cam=(35.6900, 139.7300, 16.0)),
 seg(1943, 1945.18, 11, WAR, TKY, T("Tokyo Metropolis", "Tokyo Metropolü"),
     T("1 July 1943: the city and the prefecture merge into today's Tokyo Metropolis",
       "1 Temmuz 1943: şehir ve vilayet birleşerek bugünkü Tokyo Metropolü'nü oluşturur"),
     pop=PI(1943, 1945.18), cam=(35.6900, 139.7400, 13.0)),
 seg(1945.19, 1945.21, 13, WAR, TKY, T("The Firebombing", "Yangın Bombardımanı"),
     T("9–10 March 1945: 279 B-29 bombers burn much of eastern Tokyo; 90,000–100,000 die",
       "9–10 Mart 1945: 279 B-29 uçağı doğu Tokyo'nun büyük kısmını yakar; 90–100 bin kişi ölür"),
     pop=P(1945.2), cam=(35.6950, 139.7950, 7.0)),
 seg(1945.3, 1949, 11, POST, TKY, T("After the War", "Savaştan Sonra"),
     T("By October 1945 Tokyo's population has fallen to about 3.5 million",
       "Ekim 1945'e gelindiğinde Tokyo'nun nüfusu yaklaşık 3,5 milyona düşmüştür"),
     pop=[P(1945.75), P(1949)], cam=(35.6950, 139.7700, 9.0), chapter=T("Rebuilding and Boom", "Yeniden Doğuş ve Patlama")),
 seg(1950, 1957, 11, POST, TKY, T("The City Returns", "Şehir Geri Dönüyor"),
     T("Tokyo is back to 6.3 million people in 1950 and passes 8 million by 1955",
       "Tokyo 1950'de yeniden 6,3 milyon kişiye ulaşır, 1955'te 8 milyonu geçer"),
     pop=PI(1950, 1957), cam=(35.6900, 139.7500, 14.0)),
 seg(1958, 1963, 11, POST, TKY, T("Tokyo Tower", "Tokyo Kulesi"),
     T("1958: the 333 m Tokyo Tower rises in Shiba Park; Meiji Shrine is rebuilt the same year",
       "1958: 333 m'lik Tokyo Kulesi Shiba Parkı'nda yükselir; Meiji Tapınağı aynı yıl yeniden yapılır"),
     pop=PI(1958, 1963), cam=(35.6620, 139.7480, 3.6)),
 seg(1964, 1964.99, 12, POST, TKY, T("The 1964 Olympics", "1964 Olimpiyatları"),
     T("10 October 1964: Asia's first Olympics open; the Shinkansen and the monorail start that year",
       "10 Ekim 1964: Asya'nın ilk Olimpiyatları açılır; Shinkansen ve monoray da aynı yıl başlar"),
     pop=PI(1964, 1964.99), cam=(35.6720, 139.7150, 4.5)),
 seg(1965, 1977, 11, POST, TKY, T("Ten Million", "On Milyon"),
     T("1965: Tokyo passes 10.8 million people, three times as many as in 1945",
       "1965: Tokyo 10,8 milyon kişiyi aşar; 1945'tekinin üç katı"),
     pop=PI(1965, 1977), cam=(35.6900, 139.7100, 7.0)),
 seg(1978, 1990, 11, POST, TKY, T("Building Into the Bay", "Körfeze Doğru"),
     T("1978: Sunshine 60 rises in Ikebukuro; in 1979 landfill No. 13, today's Odaiba, is finished",
       "1978: Sunshine 60 Ikebukuro'da yükselir; 1979'da bugünkü Odaiba olan 13 No.lu dolgu tamamlanır"),
     pop=PI(1978, 1990), cam=(35.6700, 139.7600, 14.0)),
 seg(1991, 1992, 11, TODAY, TKY, T("A New City Hall", "Yeni Belediye Binası"),
     T("1991: the 243 m Tokyo Metropolitan Government Building opens in Shinjuku",
       "1991: 243 m'lik Tokyo Büyükşehir Yönetimi Binası Shinjuku'da açılır"),
     pop=PI(1991, 1992), cam=(35.6900, 139.6950, 3.0), chapter=T("Tokyo Today", "Bugünün Tokyo'su")),
 seg(1993, 2002, 11, TODAY, TKY, T("Rainbow Bridge", "Gökkuşağı Köprüsü"),
     T("1993: Rainbow Bridge links central Tokyo with the new waterfront of Odaiba",
       "1993: Gökkuşağı Köprüsü Tokyo'nun merkezini Odaiba'nın yeni kıyısına bağlar"),
     pop=PI(1993, 2002), cam=(35.6350, 139.7680, 3.6)),
 seg(2003, 2011, 11, TODAY, TKY, T("Roppongi Hills", "Roppongi Hills"),
     T("2003: the Mori Tower of Roppongi Hills is completed in Minato",
       "2003: Roppongi Hills'in Mori Kulesi Minato'da tamamlanır"),
     pop=PI(2003, 2011), cam=(35.6620, 139.7330, 3.4)),
 seg(2012, 2017, 12, TODAY, TKY, T("Tokyo Skytree", "Tokyo Skytree"),
     T("22 May 2012: the 634 m Tokyo Skytree opens in Sumida",
       "22 Mayıs 2012: 634 m'lik Tokyo Skytree Sumida'da açılır"),
     pop=PI(2012, 2017), cam=(35.7080, 139.8050, 4.5)),
 seg(2018, 2022, 11, TODAY, TKY, T("Tsukiji Moves", "Tsukiji Taşınıyor"),
     T("October 2018: the Tsukiji fish market, opened in 1935, moves to Toyosu",
       "Ekim 2018: 1935'te açılan Tsukiji balık hali Toyosu'ya taşınır"),
     pop=PI(2018, 2022), cam=(35.6560, 139.7760, 3.6)),
 seg(2023, 2024, 11, TODAY, TKY, T("Azabudai Hills", "Azabudai Hills"),
     T("2023: the towers of Azabudai Hills are completed, near Tokyo Tower",
       "2023: Azabudai Hills kuleleri Tokyo Kulesi'nin yakınında tamamlanır"),
     pop=PI(2023, 2024), cam=(35.6620, 139.7400, 3.2)),
 seg(2025, 2026, 16, TODAY, TKY, T("Tokyo Today", "Bugünün Tokyo'su"),
     T("About 14.2 million people in Tokyo (2025) and over 37 million in the metropolitan area",
       "Tokyo'da yaklaşık 14,2 milyon kişi (2025), metropol alanında ise 37 milyondan fazla kişi yaşar"),
     pop=[14246219, 14246219], cam=(35.6850, 139.7450, 24.0)),
]

# ------------------------------------------------------------------ fill zones (≈, research.md "Landfill")
# (name, year it is land, rough zone). Order = precedence. Zones are cut to the modern land.
ZONES = [
 ("Hibiya cove", 1603.5, [(35.6640, 139.7520), (35.6700, 139.7530), (35.6760, 139.7545), (35.6815, 139.7585),
                          (35.6870, 139.7610), (35.6875, 139.7650), (35.6800, 139.7635), (35.6740, 139.7615),
                          (35.6640, 139.7590)]),
 ("Daiba battery No. 3", 1853.9, oval(DAIBA3, 160, 160, n=12)),
 ("Edo-period shore: Hatchōbori, Tsukiji, Shiodome", 1660, [(35.6520, 139.7555), (35.6590, 139.7590), (35.6650, 139.7620),
                          (35.6720, 139.7700), (35.6790, 139.7760), (35.6850, 139.7790), (35.6890, 139.7840),
                          (35.6800, 139.7850), (35.6700, 139.7800), (35.6620, 139.7780), (35.6560, 139.7690),
                          (35.6500, 139.7600)]),
 ("Edo-period shore: Fukagawa", 1700, [(35.6870, 139.7900), (35.6900, 139.8000), (35.6880, 139.8300), (35.6650, 139.8300),
                          (35.6650, 139.7950), (35.6740, 139.7890)]),
 ("Meiji fill: Tsukishima, Kachidoki", 1900, [(35.6700, 139.7760), (35.6700, 139.7880), (35.6500, 139.7880), (35.6500, 139.7720)]),
 ("Meiji fill: Shibaura", 1905, [(35.6500, 139.7500), (35.6500, 139.7640), (35.6300, 139.7600), (35.6300, 139.7480)]),
 ("Taishō–Shōwa fill: Toyosu, Harumi, Shinonome", 1937, [(35.6640, 139.7700), (35.6640, 139.8300), (35.6370, 139.8300),
                          (35.6370, 139.7700)]),
 ("Landfill No. 13 (Odaiba)", 1979, [(35.6370, 139.7600), (35.6370, 139.8000), (35.6100, 139.8000), (35.6100, 139.7600)]),
 ("Postwar fill: Shinagawa, Ōi, Tatsumi, Ariake", 1971, [(35.6600, 139.7480), (35.6600, 139.8500), (35.5900, 139.8500),
                          (35.5900, 139.7480)]),
 ("Central breakwater", 1996, [(35.6100, 139.7900), (35.6100, 139.8500), (35.5700, 139.8500), (35.5700, 139.7900)]),
]


def build_fill():
    gp = os.path.join(HERE, 'geo.json')
    if not os.path.exists(gp):
        return [], False
    import base64
    import numpy as np
    from shapely.geometry import Polygon, box
    from shapely.ops import unary_union
    g = json.load(open(gp)); c = g['core']; lat0, lon0 = g['origin']
    k = 111.32 * math.cos(math.radians(lat0)); KZ = 110.574
    sd = np.frombuffer(base64.b64decode(c['sd_b64']), dtype='<i2').reshape(c['nz'], c['nx'])
    land = sd > 0
    cell = c['cell_km']

    def cell_poly(j, i0, i1):
        x0 = c['x0'] + (i0 - 0.5) * cell; x1 = c['x0'] + (i1 + 0.5) * cell
        z0 = c['z0'] + (j - 0.5) * cell; z1 = c['z0'] + (j + 0.5) * cell
        return box(lon0 + x0 / k, lat0 - z1 / KZ, lon0 + x1 / k, lat0 - z0 / KZ)

    def to_xy(poly):
        return Polygon([(b, a) for a, b in poly]).buffer(0)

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

    out, taken = [], unary_union([])
    smooth = lambda g_: g_.buffer(0.00012).buffer(-0.00020).buffer(0.00008) if g_ is not None and not g_.is_empty else None
    for name, year, zp in ZONES:
        z = to_xy(zp).difference(taken)
        taken = taken.union(to_xy(zp))
        geom = smooth(land_in(z))
        if geom is None or geom.is_empty: continue
        geom = geom.simplify(0.00006)
        parts = [geom] if geom.geom_type == 'Polygon' else list(getattr(geom, 'geoms', []))
        for i, p in enumerate(parts):
            if p.geom_type != 'Polygon' or p.area < 3e-7: continue
            ring = [(round(y, 5), round(x, 5)) for x, y in p.exterior.coords][:-1]
            out.append({"name": name + (f" #{i + 1}" if len(parts) > 1 else ""), "fill": True, "from": 1180, "to": year,
                        "poly": L(ring)})
    return out, True


FILL, HAVE_GEO = build_fill()

# ------------------------------------------------------------------ geography of growth (≈ reconstructions, research.md)
VILLAGE = oval((35.6870, 139.7600), 260, 200, n=12)
DOKAN_TOWN = oval((35.6880, 139.7630), 420, 320, n=14)
CASTLE_GROUNDS = oval(PALACE, 900, 800, rot_deg=10, n=16)
# townsmen's quarters on the old Edomaejima peninsula and in Kanda (east of the castle)
SHITAMACHI = [(35.6640, 139.7600), (35.6730, 139.7650), (35.6870, 139.7660), (35.6960, 139.7640), (35.7000, 139.7720),
              (35.6960, 139.7830), (35.6880, 139.7860), (35.6800, 139.7820), (35.6700, 139.7740), (35.6630, 139.7660)]
# samurai and daimyō estates (≈ 70% of Edo's area) on the plateau around the castle
YAMANOTE = [(35.6500, 139.7300), (35.6600, 139.7150), (35.6850, 139.7150), (35.7050, 139.7250), (35.7200, 139.7450),
            (35.7230, 139.7650), (35.7100, 139.7800), (35.6950, 139.7660), (35.6800, 139.7620), (35.6640, 139.7580),
            (35.6520, 139.7500)]
ASAKUSA = [(35.7030, 139.7880), (35.7250, 139.7880), (35.7280, 139.8000), (35.7060, 139.8000)]
HONJO = [(35.7150, 139.8000), (35.7150, 139.8200), (35.6880, 139.8200), (35.6880, 139.7930), (35.7030, 139.7990)]
FUKAGAWA = [(35.6880, 139.7930), (35.6880, 139.8200), (35.6680, 139.8200), (35.6680, 139.7960)]
SHINAGAWA_T = oval((35.6180, 139.7420), 500, 260, rot_deg=60, n=12)
EDO_1850 = [(35.6350, 139.7250), (35.6550, 139.7050), (35.6950, 139.6950), (35.7250, 139.7150), (35.7400, 139.7500),
            (35.7420, 139.7900), (35.7300, 139.8150), (35.6950, 139.8250), (35.6680, 139.8200), (35.6600, 139.7800),
            (35.6450, 139.7500)]
GINZA_BRICK = [(35.6660, 139.7610), (35.6750, 139.7680), (35.6730, 139.7710), (35.6640, 139.7645)]
FIRE_1657 = [(35.6640, 139.7600), (35.6950, 139.7450), (35.7100, 139.7650), (35.7000, 139.7850), (35.6850, 139.7860),
             (35.6680, 139.7720)]
CITY_1920 = [(35.6250, 139.7200), (35.6500, 139.6950), (35.7000, 139.6900), (35.7400, 139.7100), (35.7550, 139.7600),
             (35.7500, 139.8100), (35.7200, 139.8400), (35.6750, 139.8400), (35.6600, 139.7900), (35.6400, 139.7550)]
EAST_IND = [(35.7300, 139.8000), (35.7350, 139.8450), (35.6800, 139.8500), (35.6750, 139.8100), (35.7000, 139.8000)]
FIRE_1923 = [(35.6650, 139.7620), (35.6950, 139.7580), (35.7200, 139.7800), (35.7230, 139.8100), (35.6950, 139.8250),
             (35.6700, 139.8150), (35.6640, 139.7800)]
FIRE_1945 = [(35.6650, 139.7750), (35.7000, 139.7720), (35.7300, 139.7900), (35.7350, 139.8250), (35.7050, 139.8450),
             (35.6680, 139.8350)]
WARDS_35 = [(35.5600, 139.6700), (35.6300, 139.6100), (35.7200, 139.6100), (35.7900, 139.6700), (35.8000, 139.7600),
            (35.7800, 139.8700), (35.7100, 139.9000), (35.6400, 139.8700), (35.5800, 139.7500)]
SPRAWL = [(35.4700, 139.4500), (35.6200, 139.4000), (35.8300, 139.4600), (35.8900, 139.6500), (35.8900, 139.9500),
          (35.7700, 140.0200), (35.6500, 140.0300), (35.6000, 139.9300), (35.6300, 139.8800), (35.5500, 139.7700),
          (35.4800, 139.6600)]
SHINJUKU_W = [(35.6860, 139.6880), (35.6950, 139.6880), (35.6950, 139.6990), (35.6860, 139.6990)]
MARUNOUCHI = [(35.6740, 139.7600), (35.6880, 139.7620), (35.6880, 139.7700), (35.6740, 139.7680)]
SHIODOME = [(35.6600, 139.7570), (35.6680, 139.7570), (35.6680, 139.7650), (35.6600, 139.7640)]
WATERFRONT_T = [(35.6600, 139.7780), (35.6600, 139.7980), (35.6380, 139.7980), (35.6380, 139.7780)]
ODAIBA_T = [(35.6320, 139.7700), (35.6320, 139.7900), (35.6200, 139.7900), (35.6200, 139.7700)]
SUBCENTRES = [oval(IKEBUKURO, 500, 400, n=10), oval(SHIBUYA, 600, 450, n=10), oval(MORI_T, 700, 500, n=10),
              oval(SHINAGAWA, 500, 400, n=10)]
PARKS = {
 "Imperial Palace grounds (≈)": oval(PALACE, 650, 700, rot_deg=10, n=16),
 "Hibiya Park": oval(HIBIYA, 230, 180, n=10),
 "Ueno Park": oval(KANEIJI, 450, 400, n=12),
 "Shinjuku Gyoen": oval(GYOEN, 600, 350, n=12),
 "Meiji Shrine forest (≈)": oval(MEIJI, 550, 650, n=12),
 "Yoyogi Park (≈)": oval((35.6700, 139.6950), 450, 300, n=10),
 "Haneda Airport (≈)": oval(HANEDA, 2200, 1500, rot_deg=-30, n=14),
}
OPEN_POLYS = [L(p) for p in PARKS.values()]
CORE_HOLES = [L(PARKS["Imperial Palace grounds (≈)"]), L(PARKS["Hibiya Park"]), L(PARKS["Ueno Park"])]


def D(name, style, poly, frm, to, dens, grain, grow, **kw):
    d = {"name": name, "style": style, "poly": L(poly), "from": frm, "to": to, "density": dens, "grain_m": grain,
         "grow_from": list(grow)}
    d.update(kw); return d


districts = [
 D("Edo village (≈)", "medieval", VILLAGE, 1180, 1300, 0.35, 60, (35.6870, 139.7600)),
 D("Dōkan's castle town (≈)", "medieval", DOKAN_TOWN, 1457, 1500, 0.5, 55, (35.6880, 139.7630)),
 D("Asakusa temple town (≈)", "medieval", oval(SENSOJI, 450, 400, n=12), 1300, 1600, 0.45, 60, SENSOJI),
 D("Townsmen's Edo (≈)", "medieval", SHITAMACHI, 1592, 1630, 0.85, 50, NIHONBASHI, holes=[L(CASTLE_GROUNDS)]),
 D("Daimyō estates (≈)", "suburb", YAMANOTE, 1603, 1650, 0.55, 75, PALACE, holes=[L(CASTLE_GROUNDS), L(SHITAMACHI)]),
 D("Shinagawa post town (≈)", "medieval", SHINAGAWA_T, 1601, 1650, 0.5, 55, (35.6180, 139.7420)),
 D("Asakusa (≈)", "medieval", ASAKUSA, 1610, 1680, 0.7, 55, SENSOJI),
 D("Edo rebuilt after 1657 (≈)", "medieval", FIRE_1657, 1657.4, 1662, 0.85, 50, NIHONBASHI,
   holes=[L(CASTLE_GROUNDS)]),
 D("Honjo (≈)", "medieval", HONJO, 1660, 1700, 0.7, 55, RYOGOKU_B),
 D("Fukagawa (≈)", "medieval", FUKAGAWA, 1665, 1720, 0.65, 55, (35.6800, 139.7980)),
 D("Greater Edo (≈)", "medieval", EDO_1850, 1680, 1760, 0.5, 60, (35.6900, 139.7600),
   holes=[L(CASTLE_GROUNDS), L(YAMANOTE), L(SHITAMACHI), L(ASAKUSA), L(HONJO), L(FUKAGAWA)] + CORE_HOLES),
 D("Ginza brick town (≈)", "georgian", GINZA_BRICK, 1872.5, 1877, 0.9, 45, WAKO, grid_deg=-40),
 D("Meiji Tokyo (≈)", "victorian", EDO_1850, 1880, 1915, 0.45, 70, TOKYO_STN,
   holes=[L(CASTLE_GROUNDS), L(GINZA_BRICK)] + CORE_HOLES),
 D("Tokyo City outskirts (≈)", "suburb", CITY_1920, 1895, 1922, 0.5, 80, (35.6950, 139.7400),
   holes=[L(EDO_1850)] + OPEN_POLYS),
 D("Eastern factories (≈)", "industrial", EAST_IND, 1895, 1922, 0.45, 100, (35.7050, 139.8200), holes=[L(HONJO)]),
 D("Rebuilt after 1923 (≈)", "victorian", FIRE_1923, 1924, 1931, 0.7, 65, (35.6950, 139.7900),
   holes=[L(CASTLE_GROUNDS)] + CORE_HOLES),
 D("Greater Tokyo, 35 wards (≈)", "suburb", WARDS_35, 1932, 1942, 0.45, 110, (35.6900, 139.7300),
   holes=[L(CITY_1920)] + OPEN_POLYS),
 D("Rebuilt after 1945 (≈)", "suburb", FIRE_1945, 1946, 1956, 0.65, 75, (35.7000, 139.8000)),
 D("Postwar city (≈)", "modern", CITY_1920, 1955, 1975, 0.35, 130, (35.6900, 139.7500),
   holes=[L(CASTLE_GROUNDS)] + OPEN_POLYS),
 D("Suburbs of the metropolis (≈)", "suburb", SPRAWL, 1955, 2000, 0.4, 230, (35.6900, 139.7400),
   holes=[L(WARDS_35)] + OPEN_POLYS),
 D("Shinjuku skyscrapers (≈)", "highrise", SHINJUKU_W, 1971, 1995, 0.6, 140, TMG),
 D("Waterfront towers (≈)", "highrise", WATERFRONT_T, 1995, 2018, 0.25, 160, TOYOSU),
 D("Odaiba (≈)", "modern", ODAIBA_T, 1990, 2000, 0.4, 130, FUJITV),
 D("Shiodome (≈)", "highrise", SHIODOME, 2002, 2006, 0.6, 130, SHIMBASHI),
 D("Marunouchi towers (≈)", "highrise", MARUNOUCHI, 1995, 2020, 0.45, 140, TOKYO_STN, holes=[L(oval(TOKYO_STN, 180, 60, n=8))]),
] + [D(f"Sub-centre towers {i + 1} (≈)", "highrise", p, 1978 + 4 * i, 2010, 0.3, 160, p[0]) for i, p in enumerate(SUBCENTRES)]


def lm(t, en, tr, at, built, size, removed=None, **kw):
    d = {"type": t, "name": T(en, tr), "at": list(at), "built": built, "size_m": size, "rise_s": kw.pop("rise_s", 5)}
    if removed is not None: d["removed"] = removed
    d.update(kw); return d


DARK = "#3e3a37"
landmarks = [
 lm("temple", "Sensō-ji", "Sensō-ji", SENSOJI, 1100, [60, 40, 20], removed=1945.195, colors={"wall": "#c0392b", "roof": DARK}),
 lm("temple", "Sensō-ji", "Sensō-ji", SENSOJI, 1958, [60, 40, 22], colors={"wall": "#c0392b", "roof": DARK}),
 lm("castle", "Ōta Dōkan's castle", "Ōta Dōkan'ın kalesi", PALACE, 1457, [180, 140, 10], removed=1600, colors={"wall": "#b9ad94"}),
 lm("castle", "Edo Castle", "Edo Kalesi", PALACE, 1604, [900, 700, 14], rise_s=10, colors={"wall": "#d9d4c8"}),
 lm("tower", "Castle keep", "Kalenin ana kulesi", KEEP, 1607, [40, 34, 58], removed=1657.2, scale=1.4,
    colors={"wall": "#f1efe8", "roof": DARK}),
 lm("temple", "Kan'ei-ji", "Kan'ei-ji", KANEIJI, 1625, [90, 60, 22], removed=1868.45, colors={"wall": "#b33b2b", "roof": DARK}),
 lm("temple", "Ueno Tōshō-gū", "Ueno Tōshō-gū", TOSHOGU, 1627, [40, 30, 14], colors={"wall": "#d4a640", "roof": DARK}),
 lm("temple", "Tsukiji Hongan-ji", "Tsukiji Hongan-ji", HONGANJI, 1662, [70, 50, 20], colors={"wall": "#cbb99a", "roof": DARK}),
 lm("fort", "Daiba battery No. 3", "3 No.lu Daiba bataryası", DAIBA3, 1853.95, [160, 160, 6], colors={"wall": "#8f8a7c"}),
 lm("temple", "Yasukuni Shrine", "Yasukuni Tapınağı", YASUKUNI, 1869.5, [50, 30, 16], colors={"wall": "#d8d2c3", "roof": DARK}),
 lm("station", "Shimbashi Station", "Shimbashi İstasyonu", SHIMBASHI, 1872.78, [90, 30, 14], colors={"wall": "#d8d2c3", "roof": "#5d6165"}),
 lm("station", "Ueno Station", "Ueno İstasyonu", UENO_STN, 1883.5, [120, 40, 14], colors={"wall": "#cfc5b4", "roof": "#5d6165"}),
 lm("tower", "Ryōunkaku", "Ryōunkaku", RYOUNKAKU, 1890.8, [16, 16, 52], removed=1923.665, scale=1.3, colors={"wall": "#a4513c"}),
 lm("station", "Tokyo Station", "Tokyo İstasyonu", TOKYO_STN, 1914.97, [335, 30, 22], rot_deg=-70, scale=1.0,
    colors={"wall": "#a8553f", "roof": "#4a4f55"}),
 lm("temple", "Meiji Shrine", "Meiji Tapınağı", MEIJI, 1920.84, [70, 50, 18], removed=1945.4, colors={"wall": "#c9b48e", "roof": "#4d5a4a"}),
 lm("temple", "Meiji Shrine", "Meiji Tapınağı", MEIJI, 1958.8, [70, 50, 18], colors={"wall": "#c9b48e", "roof": "#4d5a4a"}),
 lm("box", "Haneda Airport", "Haneda Havalimanı", HANEDA, 1931, [800, 300, 12], colors={"wall": "#d8d6cf"}),
 lm("box", "Tsukiji fish market", "Tsukiji balık hali", TSUKIJI_M, 1935, [350, 250, 12], removed=2018.8, rot_deg=30, colors={"wall": "#cfccc4"}),
 lm("spire_tower", "Tokyo Tower", "Tokyo Kulesi", TOWER, 1958.95, [90, 90, 333], scale=1.0, rise_s=8, colors={"wall": "#e2582b"}),
 lm("dome_arena", "Nippon Budokan", "Nippon Budokan", BUDOKAN, 1964.75, [110, 110, 30], colors={"wall": "#d8d2c3", "roof": "#6b7568"}),
 lm("dome_arena", "Yoyogi National Gymnasium", "Yoyogi Ulusal Spor Salonu", YOYOGI_G, 1964.75, [200, 120, 40], colors={"wall": "#d8d6cf"}),
 lm("skyscraper", "Sunshine 60", "Sunshine 60", SUNSHINE, 1978.3, [70, 50, 240], colors={"wall": "#b9bcbf"}),
 lm("skyscraper", "Metropolitan Government Building", "Büyükşehir Yönetimi Binası", TMG, 1991.2, [110, 60, 243], rise_s=8,
    colors={"wall": "#9da3a8"}),
 lm("box", "Fuji TV building", "Fuji TV binası", FUJITV, 1996.5, [120, 80, 123], colors={"wall": "#c9ccd0"}),
 lm("box", "Tokyo International Forum", "Tokyo Uluslararası Forumu", FORUM, 1996.9, [200, 60, 60], rot_deg=-70, colors={"wall": "#b7c3cc"}),
 lm("skyscraper", "Mori Tower", "Mori Kulesi", MORI_T, 2003.3, [70, 70, 238], colors={"wall": "#7e8b94"}),
 lm("spire_tower", "Tokyo Skytree", "Tokyo Skytree", SKYTREE, 2012.39, [60, 60, 634], scale=1.0, rise_s=10, colors={"wall": "#e8eef2"}),
 lm("box", "Toyosu Market", "Toyosu Hali", TOYOSU, 2018.78, [400, 250, 20], colors={"wall": "#d8d6cf"}),
 lm("stadium", "Japan National Stadium", "Japonya Ulusal Stadyumu", NAT_STAD, 2019.9, [300, 260, 47], colors={"wall": "#a07a5a"}),
 lm("skyscraper", "Azabudai Hills Mori JP Tower", "Azabudai Hills Mori JP Kulesi", AZABUDAI, 2023.5, [70, 70, 325],
    colors={"wall": "#c7ccd0"}),
]

bridges = [
 {"name": "Senju Ōhashi (≈ ends)", "path": L([(SENJU_B[0] + 0.0016, SENJU_B[1]), (SENJU_B[0] - 0.0016, SENJU_B[1])]), "built": 1594, "style": "wood", "width_m": 12},
 {"name": "Ryōgoku Bridge (≈ ends)", "path": L([(RYOGOKU_B[0], RYOGOKU_B[1] - 0.0024), (RYOGOKU_B[0], RYOGOKU_B[1] + 0.0024)]), "built": 1659.5, "style": "wood", "width_m": 12},
 {"name": "Azuma Bridge (≈ ends)", "path": L([(AZUMA_B[0], AZUMA_B[1] - 0.0016), (AZUMA_B[0], AZUMA_B[1] + 0.0016)]), "built": 1774, "style": "wood", "width_m": 12},
 {"name": "Rainbow Bridge (≈ ends)", "path": L([(35.6404, 139.7595), (35.6351, 139.7665)]), "built": 1993.65, "style": "modern", "width_m": 30},
]

roads = [
 {"name": "Tōkaidō (≈)", "path": L([NIHONBASHI, (35.6720, 139.7660), (35.6600, 139.7570), (35.6450, 139.7480), SHINAGAWA_T[0]]),
  "from": 1604, "kind": "road", "width_m": 14},
 {"name": "Shimbashi–Yokohama railway (≈)", "path": L([SHIMBASHI, (35.6450, 139.7470), (35.6200, 139.7380), (35.5800, 139.7300)]),
  "from": 1872.78, "kind": "rail", "width_m": 12},
]


def lab(en, tr, at, frm=None, to=None, kind="place", now=None, lift=None):
    d = {"text": T(en, tr), "at": list(at), "kind": kind}
    if frm is not None: d["from"] = frm
    if to is not None: d["to"] = to
    if now: d["now"] = T(*now)
    if lift: d["lift_m"] = lift
    return d


labels = [
 lab("EDO BAY", "EDO KÖRFEZİ", (35.6400, 139.7900), kind="water", frm=1180, to=1867),
 lab("TOKYO BAY", "TOKYO KÖRFEZİ", (35.6100, 139.8100), kind="water", frm=1868),
 lab("SUMIDA RIVER", "SUMIDA NEHRİ", (35.7020, 139.7940), kind="water", frm=1180),
 lab("Edo", "Edo", (35.6870, 139.7600), 1180, 1456),
 lab("Edo Castle", "Edo Kalesi", PALACE, 1457, 1523, now=("Imperial Palace", "İmparatorluk Sarayı"), lift=20),
 lab("Sensō-ji", "Sensō-ji", SENSOJI, 1524, 1589, lift=25),
 lab("Hibiya cove", "Hibiya koyu", (35.6760, 139.7560), 1590, 1603.4, now=("Hibiya Park", "Hibiya Parkı")),
 lab("Edo Castle", "Edo Kalesi", PALACE, 1603.5, 1611, lift=20),
 lab("Nihonbashi", "Nihonbashi", NIHONBASHI, 1604, 1611),
 lab("Silver mint", "Gümüş darphanesi", WAKO, 1612, 1616, now=("Ginza", "Ginza")),
 lab("Yoshiwara", "Yoshiwara", NINGYOCHO, 1617, 1623, now=("near Nihonbashi", "Nihonbashi yakını")),
 lab("Kan'ei-ji", "Kan'ei-ji", KANEIJI, 1624, 1634, now=("Ueno Park", "Ueno Parkı"), lift=25),
 lab("Inside the outer moat", "Dış hendeğin içi", (35.6780, 139.7650), 1635, 1652, now=("Marunouchi, Tokyo Station", "Marunouchi, Tokyo İstasyonu")),
 lab("Naitō-Shinjuku", "Naitō-Shinjuku", GYOEN, 1653, 1657.1),
 lab("Castle keep", "Ana kule", KEEP, 1657.15, 1657.3, lift=60),
 lab("Ryōgoku Bridge", "Ryōgoku Köprüsü", RYOGOKU_B, 1659.5, 1660),
 lab("Tsukiji", "Tsukiji", HONGANJI, 1661, 1720, lift=25),
 lab("Shin-Yoshiwara", "Shin-Yoshiwara", SHIN_YOSHI, 1661, 1720),
 lab("Naitō estate", "Naitō konağı", GYOEN, 1721, 1749, now=("Shinjuku Gyoen", "Shinjuku Gyoen")),
 lab("Azuma Bridge", "Azuma Köprüsü", AZUMA_B, 1774, 1852),
 lab("Asakusa", "Asakusa", SENSOJI, 1750, 1852),
 lab("Battery No. 3", "3 No.lu batarya", DAIBA3, 1853.95, 1867.9, now=("Daiba Park, Odaiba", "Daiba Parkı, Odaiba"), lift=15),
 lab("Shinagawa", "Shinagawa", SHINAGAWA_T[4], 1853, 1867.9),
 lab("Imperial residence", "İmparatorluk ikametgâhı", PALACE, 1868, 1871.9, lift=20),
 lab("Yasukuni Shrine", "Yasukuni Tapınağı", YASUKUNI, 1869.5, 1871.9, lift=20),
 lab("Shimbashi Station", "Shimbashi İstasyonu", SHIMBASHI, 1872.78, 1875, lift=20),
 lab("Ginza", "Ginza", WAKO, 1872.5, 1875),
 lab("Ueno Park", "Ueno Parkı", KANEIJI, 1876, 1888),
 lab("Ueno Station", "Ueno İstasyonu", UENO_STN, 1883.5, 1888, lift=20),
 lab("Ryōunkaku", "Ryōunkaku", RYOUNKAKU, 1890.8, 1902, lift=70),
 lab("Tokyo City Hall", "Tokyo Belediye Binası", FORUM, 1894, 1902, now=("Tokyo International Forum", "Tokyo Uluslararası Forumu")),
 lab("Hibiya Park", "Hibiya Parkı", HIBIYA, 1903, 1913),
 lab("Tokyo Station", "Tokyo İstasyonu", TOKYO_STN, 1914.97, 1919, lift=30),
 lab("Meiji Shrine", "Meiji Tapınağı", MEIJI, 1920.84, 1923.6, lift=25),
 lab("Army Clothing Depot", "Ordu Giyim Deposu", YOKOAMI, 1923.66, 1923.75, now=("Yokoamichō Park", "Yokoamichō Parkı")),
 lab("Asakusa", "Asakusa", SENSOJI, 1923.8, 1931),
 lab("Shinjuku", "Shinjuku", SHINJUKU, 1932, 1942),
 lab("Shibuya", "Shibuya", SHIBUYA, 1932, 1942),
 lab("Ikebukuro", "Ikebukuro", IKEBUKURO, 1932, 1942),
 lab("Sensō-ji", "Sensō-ji", SENSOJI, 1945.19, 1945.21, lift=25),
 lab("Tsukiji fish market", "Tsukiji balık hali", TSUKIJI_M, 1945.3, 1957, now=("moved to Toyosu, 2018", "2018'de Toyosu'ya taşındı")),
 lab("Shinjuku Gyoen", "Shinjuku Gyoen", GYOEN, 1950, 1957),
 lab("Tokyo Tower", "Tokyo Kulesi", TOWER, 1958.95, 1963, lift=340),
 lab("Nippon Budokan", "Nippon Budokan", BUDOKAN, 1964.75, 1964.99, lift=35),
 lab("Yoyogi National Gymnasium", "Yoyogi Ulusal Spor Salonu", YOYOGI_G, 1964.75, 1964.99, lift=45),
 lab("Shinjuku", "Shinjuku", SHINJUKU, 1965, 1977),
 lab("Sunshine 60", "Sunshine 60", SUNSHINE, 1978.3, 1990, lift=250),
 lab("Landfill No. 13", "13 No.lu dolgu", (35.6250, 139.7800), 1979, 1990, now=("Odaiba", "Odaiba")),
 lab("Metropolitan Government", "Büyükşehir Yönetimi", TMG, 1991.2, 1992, lift=250),
 lab("Rainbow Bridge", "Gökkuşağı Köprüsü", RAINBOW, 1993.65, 2002, lift=60),
 lab("Odaiba", "Odaiba", (35.6270, 139.7790), 1993, 2002),
 lab("Roppongi Hills", "Roppongi Hills", MORI_T, 2003.3, 2011, lift=245),
 lab("Tokyo Skytree", "Tokyo Skytree", SKYTREE, 2012.39, 2017, lift=640),
 lab("Toyosu Market", "Toyosu Hali", TOYOSU, 2018.78, 2022, lift=30),
 lab("Tsukiji", "Tsukiji", TSUKIJI_M, 2018.78, 2022),
 lab("Azabudai Hills", "Azabudai Hills", AZABUDAI, 2023.5, 2024, lift=330),
 lab("Tokyo Tower", "Tokyo Kulesi", TOWER, 2023, 2024, lift=340),
 # today's districts
 lab("Shinjuku", "Shinjuku", SHINJUKU, 2025),
 lab("Shibuya", "Shibuya", SHIBUYA, 2025),
 lab("Ikebukuro", "Ikebukuro", IKEBUKURO, 2025),
 lab("Asakusa", "Asakusa", SENSOJI, 2025),
 lab("Ueno", "Ueno", UENO_STN, 2025),
 lab("Ginza", "Ginza", WAKO, 2025),
 lab("Marunouchi", "Marunouchi", TOKYO_STN, 2025),
 lab("Roppongi", "Roppongi", MORI_T, 2025),
 lab("Odaiba", "Odaiba", (35.6270, 139.7790), 2025),
 lab("Shinagawa", "Shinagawa", SHINAGAWA, 2025),
 lab("Akihabara", "Akihabara", AKIHABARA, 2025),
]

YEARS = 2026 - 1180
city = {
 "slug": "tokyo", "seed": 1457, "long_ok": True,
 "name": T("Tokyo", "Tokyo"),
 "intro": T("", ""), "intro_seconds": 3,
 "cold_open": {"seconds": 7, "hold": 4.5, "kicker": T(f"{YEARS:,} years · from Edo to Tokyo", f"{YEARS:,} yıl · Edo'dan Tokyo'ya".replace(",", ".")),
               "camera": {"center": [35.6800, 139.7550], "dist_km": 14.0}},
 "people_notes": True,
 "closing_question": T("When did your family's story in Tokyo begin?", "Ailenizin Tokyo hikâyesi hangi yıl başladı?"),
 "music": {"style": "eras"},
 "geo": {"manual": True, "bbox": [35.45, 139.40, 35.95, 140.10], "cell_m": 120, "core_bbox": [35.57, 139.68, 35.75, 139.86],
         "core_cell_m": 30, "rivers_keep": ["Sumida", "隅田川", "Arakawa", "荒川", "Ara River", "Edogawa", "江戸川", "Edo River",
                                            "Tama River", "多摩川", "Nakagawa", "中川"], "lakes_from": 1900},
 "view": {"azimuth_deg": 0, "pitch_deg": 46, "fov": 34},
 "render": {"vertical_exaggeration": 1.5},
 "segments": S,
 "districts": districts,
 "walls": [], "roads": roads, "bridges": bridges, "landmarks": landmarks,
 "timed_water": FILL,
 "fires": [{"year": 1657.17, "poly": L(FIRE_1657), "duration_s": 8, "plumes": 7},
           {"year": 1923.67, "poly": L(FIRE_1923), "duration_s": 8, "plumes": 8},
           {"year": 1945.195, "poly": L(FIRE_1945), "duration_s": 8, "plumes": 8}],
 "smoke": [{"at": list(KANEIJI), "from": 1868.4, "to": 1868.6, "scale": 0.8},
           {"at": list(YOKOAMI), "from": 1923.67, "to": 1923.75, "scale": 1.2}],
 "open_spaces": [{"name": n, "poly": L(p)} for n, p in PARKS.items()],
 "labels": labels,
 "youtube": {
  "title": T("How a Fishing Village Became Tokyo (3D Timelapse)", "Bir Balıkçı Köyü Nasıl Tokyo Oldu? (3D Timelapse)"),
  "description": T(
   "Edo was a fishing village on a marshy bay when Ōta Dōkan built a castle there in 1457. Watch Tokugawa Ieyasu arrive in 1590, "
   "fill the cove in front of the castle and turn Edo into the shogun's capital: Nihonbashi, the silver mint of Ginza, Kan'ei-ji in "
   "Ueno and the lords' estates around the castle. Then the Great Fire of Meireki in 1657, Ryōgoku Bridge and a city of a million "
   "people; Perry's black ships and the gun batteries of Odaiba; Edo renamed Tokyo in 1868, the first railway, Ginza's brick town, "
   "Tokyo Station and Meiji Shrine; the Great Kantō Earthquake of 1923 and the firebombing of March 1945; Tokyo Tower, the 1964 "
   "Olympics, Shinjuku's skyscrapers, the landfill of Odaiba, Rainbow Bridge and the Tokyo Skytree — up to about 14.2 million "
   "people in Tokyo and over 37 million in the metropolitan area today, with the year and the population on screen.",
   "Ōta Dōkan 1457'de buraya bir kale yaptırdığında Edo, bataklık bir körfezin kıyısında bir balıkçı köyüydü. Tokugawa Ieyasu'nun "
   "1590'da gelişini, kalenin önündeki koyu doldurmasını ve Edo'yu şogunun başkentine çevirmesini izleyin: Nihonbashi, Ginza'nın "
   "gümüş darphanesi, Ueno'daki Kan'ei-ji ve kaleyi saran derebeyi konakları. Ardından 1657 Büyük Meireki Yangını, Ryōgoku Köprüsü ve "
   "bir milyon kişilik şehir; Perry'nin kara gemileri ve Odaiba'nın top bataryaları; 1868'de Tokyo adını alan Edo, ilk demiryolu, "
   "Ginza'nın tuğla mahallesi, Tokyo İstasyonu ve Meiji Tapınağı; 1923 Büyük Kantō Depremi ve Mart 1945 yangın bombardımanı; Tokyo "
   "Kulesi, 1964 Olimpiyatları, Shinjuku'nun gökdelenleri, Odaiba dolgusu, Gökkuşağı Köprüsü ve Tokyo Skytree — bugün Tokyo'da "
   "yaşayan yaklaşık 14,2 milyon, metropol alanında 37 milyonu aşan kişiye kadar; yıl ve nüfus ekranda."),
  "tags": ["tokyo history", "history of tokyo", "edo", "edo period", "3d timelapse", "city evolution", "how tokyo grew",
           "tokyo timelapse", "edo castle", "japan history", "tokyo bay landfill", "urban history"],
  "hashtags": ["#Tokyo", "#History", "#Timelapse"],
  "playlist": T("Cities of Asia", "Asya Şehirleri"),
  "thumb": {"line1": T("Tokyo", "Tokyo"), "line2": T("1180 → TODAY", "1180 → BUGÜN"),
            "line3": T("From a fishing village to a megacity", "Balıkçı köyünden megakente"),
            "extra": "&pitch=34&cam=35.6800,139.7600,6.0", "style": "v3", "before_year": 1640,
            "hook": T("From a fishing village", "Bir balıkçı köyünden")},
 },
 "sources": [],
}
total = sum(s_["seconds"] for s_ in S) + city["cold_open"]["seconds"]
mins = round(total / 60)
city["intro"] = T(f"{YEARS:,} Years in {mins} Minutes", f"{mins} Dakikada {YEARS:,} Yıl".replace(",", "."))
city["sources"] = json.load(open(os.path.join(HERE, "_sources.json")))
json.dump(city, open(os.path.join(HERE, "city.json"), "w"), ensure_ascii=False, indent=1)
print("segments", len(S), "duration", total, "s =", f"{int(total) // 60}:{int(total) % 60:02d}",
      "| fill polys", len(FILL), "(geo.json present)" if HAVE_GEO else "(no geo.json yet: fills left out)")
