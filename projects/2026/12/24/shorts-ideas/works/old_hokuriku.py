"""黒部川の大回り、親不知、富士山のふもとへ回った東京と甲府の国道。根拠は projects/_ideas/old-hokuriku/README.md。線は同じ場所の trial/01_paths.py で取り出す。"""

from kit import *
from why_shapes import top

C_EDO = "道：江戸主要街道データセット（CODH）"
C_KUROBE = "江戸主要街道データセット（CODH） ／ © OpenStreetMap ／ 地理院タイル"
C_K2 = "CODH ／ © OpenStreetMap ／ 地理院タイル"  # 資料の名前と並べるときの短い形
C_MLIT_K = "国土交通省の資料（黒部川扇状地）"
C_NIIKAWA = "Niikawa Promotion Organization"
C_ASAHI = "朝日新聞（2024年3月30日）"
C_TAKADA = "国土交通省 高田河川国道事務所"
C_KOFU = "国土交通省 甲府河川国道事務所"
C_STI = "社会技術研究論文集8巻（2011年）"
S_CODH = "江戸時代の街道の線　江戸主要街道データセット（ROIS-DS人文学オープンデータ共同利用センター）を加工、CC BY 4.0 doi:10.20676/00000452"
S_POST = "宿場の位置　江戸宿場データセット（ROIS-DS人文学オープンデータ共同利用センター）、CC BY 4.0 doi:10.20676/00000477"
S_DEM = f"標高　{S_GSI}（標高タイル）を加工"
ABOUT = "道の位置は目安"

WORKS = {
    "kurobe": dict(
        title="北陸街道は、なぜ黒部川で山のほうへ大回りする？",
        sub="富山県 ｜ 江戸時代の北陸街道",
        head="なぜ山へ大回り？",
        lines=[
            ("江戸時代の北陸街道は、なぜ、黒部川で、山のほうへ大回りする？", "北陸街道は黒部川で|なぜ山へ大回り？", C_KUROBE),
            ("流れがたびたび変わる下流を避けて、川幅の狭い所に、橋を架けたからです。", "流れが変わる下流を|避けて橋を架けた", f"{C_NIIKAWA} ／ {C_K2}"),
            ("1662年、加賀藩が選んだのは、愛本。両側から、岩盤が迫る場所です。", "1662年 選んだのは|岩盤が迫る愛本", f"{C_MLIT_K} ／ {C_K2}"),
            ("急流で、橋の脚は立てられません。両岸から木を伸ばして、60メートル余りの橋にしました。", "脚を立てられず|両岸から木を伸ばす", f"{C_ASAHI} ／ 模式図"),
            ("山側の道は、約22キロ。海側の道より、6キロほど長く、海側を行く人もいました。", "山側の道は約22km|海側は約15km", "江戸主要街道データセット（CODH）から計測 ／ © OpenStreetMap ／ 地理院タイル"),
            ("あなたの町の大きな橋は、川の広い所と、狭い所、どちらにありますか？", "あなたの町の橋は|広い所？ 狭い所？", SKETCH),
        ],
        basis=["1. 黒部川", "1. 黒部川 (Niikawa Promotion Organization「黒部川の流れがたびたび変わる黒部川扇状地の下流域を避け」、国土交通省「岩盤が迫り川幅も狭くなる扇頂部の愛本に架橋し」)",
               "1. 黒部川 (国土交通省「寛文２年（１６６２年）に加賀藩５代藩主前田綱紀が」「岩盤が迫り川幅も狭くなる」)", "1. 黒部川 (朝日新聞「急流のため橋脚が建てられず、両岸から「刎木」という部材を伸ばし、全長60メートル余りの橋を支える」)",
               "1. 黒部川 (trial/01_paths.py で 21.7 km と 15.3 km、随筆「夏場でも下街道が渡河として利用されていた」)", "見た人への問い"],
        note="海側の道 (下街道) も使われ続けたので、「みんなが山へ回った」とは言わない。長さは線の形から測った概算。流れが変わる絵は模式図で、昔の川の跡ではない。橋を架けるまで架けなかった理由 (軍事など) には触れない。",
        description=f"""江戸時代の北陸街道には、富山県の黒部川で、海ぞいの平野から山のきわまで回る道がありました。

黒部川の下流は、流れがたびたび変わり、街道の難所でした。1662年（寛文2年）、加賀藩は、岩盤が迫って川幅が狭くなる愛本（黒部市）に橋を架けました。急流で橋の脚を立てられないため、両岸から木を伸ばして支える「刎橋」という形で、長さは60m余りありました。海側をまっすぐ行く下街道もあり、山側より近いため、使われ続けました。

三日市（黒部市）から泊（朝日町）まで、山側は約22km、海側は約15kmです。どちらも線の形から測った概算で、道の位置は目安です。川の位置は、いまの黒部川です。流れが変わる様子と橋の図は、模式図です。

出典・素材
国土交通省「黒部川扇状地地区」（平成29年度） https://nlftp.mlit.go.jp/kokjo/inspect/landclassification/water/w_underground/data/H29_toyama/H29_1_toyama.pdf
Niikawa Promotion Organization（2025年） https://www.kurobe-unazukionseneki.jp/2025/06/23/3052/
朝日新聞（2024年3月30日） https://www.asahi.com/articles/ASS3Y7FXKS3WPISC007.html
「北陸街道、黒部の風景と技術者の情念」（2021年） https://st294447.static.jp/essey/21hokuriku-kurobegawa.pdf
{S_CODH}
{S_POST}
川の形　{S_OSM}
{S_DEM}""",
    ),
    "oyashirazu": dict(
        title="新潟県の親不知で、北陸街道は、なぜ波打ち際を通った？",
        sub="新潟県糸魚川市 ｜ 江戸時代の北陸街道",
        head="なぜ波打ち際を？",
        lines=[
            ("江戸時代の北陸街道は、新潟県のオヤシラズで、なぜ、波打ち際を通った？", "新潟県の親不知|なぜ波打ち際？", f"{C_EDO} ／ {C_GSI}"),
            ("山が断崖になって海へ落ちこみ、その下の海岸を、進まねばならなかったからです。", "山が海へ落ちこみ|道は断崖の下", f"{C_TAKADA} ／ {C_GSI}"),
            ("旅人は、寄せる波の合間を見て、狭い砂浜を駆け抜けたといいます。", "波の合間を見て|狭い砂浜を走る", f"{C_TAKADA} ／ 模式図"),
            ("加賀藩の参勤交代も、松尾芭蕉も、このオヤシラズを、通りました。", "加賀藩の参勤交代も|松尾芭蕉も通った", f"{C_TAKADA} ／ 道：CODH ／ 地理院タイル"),
            ("明治16年、断崖を削った道が開通。その後、国道のトンネルと、高速道路もできました。", "明治16年に崖の道|のちに国道と高速", f"{C_TAKADA} ／ 道：{OSM}"),
            ("あなたの町に、昔は通るのが大変だった道は、ありますか？", "昔は大変だった道|あなたの町にもある？", SKETCH),
        ],
        basis=["2. 親不知", "2. 親不知 (高田河川国道事務所「北アルプスからの稜線が断崖をなして日本海に没する」「この断崖の下にある海岸線に沿って進まねばならず」、断面は標高タイル)", "2. 親不知 (高田河川国道事務所「寄せる波間を見計らって狭い砂浜を駆け抜け」)",
               "2. 親不知 (高田河川国道事務所「参勤交代のため加賀藩一行が往来したほか、元禄2年（1689）には」松尾芭蕉も通過)", "2. 親不知 (高田河川国道事務所「明治16年（1883）12月に断崖を削ってつくられた北陸街道」が開通、天嶮トンネル、昭和63年の北陸自動車道)", "見た人への問い"],
        note="遭難の話と、名前の由来の伝説には触れない。約 15 km は呼び名の範囲なので、「15 km ずっと波打ち際」とは言わない。古代に山の道が使われたという推定があるので、時代を江戸時代に限り、「ほかに道は無かった」とは言わない。",
        description=f"""新潟県糸魚川市の親不知は、北アルプスから続く山の尾根が、断崖になって日本海へ落ちこむ所です。江戸時代の北陸街道を行く旅人は、断崖の下の海岸線に沿って進まなければなりませんでした。寄せる波の合間を見て、狭い砂浜を駆け抜けたといいます。

加賀藩の参勤交代の行列も、松尾芭蕉も通りました。1883年（明治16年）に、断崖を削った新しい道が開通し、その後、国道8号のトンネルや、北陸自動車道ができました。途中には外波や歌という集落があり、全部が断崖だったわけではありません。古代には、波の荒い日に内陸の山の道が使われたとも推定されています。

地図の道の位置は目安です。断面は、東経137.695度のあたりの標高を、縦と横を同じ縮尺で描いたものです。砂浜の絵と、断崖を削った道の図は、模式図です。

出典・素材
国土交通省 高田河川国道事務所「国道8号 親不知に道をつくる 道を守る」 https://www.hrr.mlit.go.jp/takada/wp-content/uploads/2020/12/oyashirazu_michiwotukuru1.pdf
平凡社『月刊百科』「地名拾遺 親不知」（1986年8月号） https://japanknowledge.com/articles/blogjournal/howtoread/entry.html?entryid=44
{S_CODH}
{S_POST}
国道8号と北陸自動車道の線　{S_OSM}
{S_DEM}""",
    ),
    "misaka": dict(
        title="東京と甲府を結ぶ昔の国道は、なぜ富士山のふもとへ回った？",
        sub="山梨県 ｜ 昭和33年までの国道",
        head="なぜ富士山へ？",
        lines=[
            ("東京と甲府を結ぶ昔の国道は、なぜ、富士山のふもとへ回った？", "東京と甲府の国道|なぜ富士山へ回った？", f"昔の国道：地名を結んだ目安 ／ {C_GSI}"),
            ("近道のササゴ峠は、江戸時代から、甲州街道で、いちばんの難所だったからです。", "近道の笹子峠は|街道一の難所", f"{C_STI} ／ 道：CODH ／ 地理院タイル"),
            ("昭和の初めの国道は、大月から、富士吉田へ回り、ミサカ峠を越えて、甲府へ向かいました。", "昭和の初めの国道は|御坂峠を越えた", f"{C_STI} ／ {C_GSI}"),
            ("ササゴ峠の道は、昭和30年代の初めも、舗装がなく、ヘアピンカーブが、30か所。", "笹子峠は舗装なし|ヘアピンが30か所", f"{C_STI} ／ 模式図"),
            ("昭和33年、新しいトンネルが開通。ミサカ峠を回るより、1時間40分ほど短くなりました。", "昭和33年に新トンネル|1時間40分短く", f"{C_KOFU} ／ {C_STI}"),
            ("あなたの町に、山を避けて、遠回りする道は、ありますか？", "山を避けて遠回り|そんな道はある？", SKETCH),
        ],
        basis=["3. 笹子峠", "3. 笹子峠 (社会技術研究論文集「最短コースであったが」「江戸時代より，同街道の最大の難所であった」、甲府河川国道事務所「笹子峠越えがいかに困難なものだったかを物語っている」)",
               "3. 笹子峠 (社会技術研究論文集「大月〜吉田（現・富士吉田）を経由し，御坂峠を越え，石和〜甲府」)", "3. 笹子峠 (社会技術研究論文集「昭和30年代初頭でも，笹子峠の旧道は舗装されておらず，危険なヘアピン・カーブが30箇所もあった」)",
               "3. 笹子峠 (両方の資料が約 1 時間 40 分。距離は約 30 km と約 40 km で食い違うので言わない)", "見た人への問い"],
        note="江戸時代の甲州街道は笹子峠を越えていたので、「甲州街道が富士山へ回った」とは言わない。国道が御坂峠回りになった年は資料で違うので言わない。縮んだ距離は資料で 30 km と約 40 km に分かれるので、台詞では時間だけ。昔の国道の線は地名を結んだ目安。",
        description=f"""東京と甲府を結ぶ昭和の初めの国道は、山梨県の大月から富士吉田へ回り、御坂峠を越えて甲府へ向かっていました。当時の名前は国道8号です。

江戸時代の甲州街道は、もっと近い笹子峠を越えていました。笹子峠は街道でいちばんの難所で、昭和30年代の初めでも道は舗装されておらず、ヘアピンカーブが30か所ありました。このため、遠回りの御坂峠を通る自動車が多かったといいます。御坂峠の道も、坂が急で、曲がりの多い道でした。

1958年（昭和33年）12月、長さ2953mの新笹子トンネルが開通し、御坂峠を回るより、約1時間40分短くなりました。短くなった距離は、資料によって約30kmとも約40kmとも書かれています。

地図の昔の国道は、資料にある地名を結んだ線で、道の位置は目安です。甲州街道の線も目安です。カーブとトンネルの図は模式図です。

出典・素材
国土交通省 甲府河川国道事務所「山梨を拓く甲州街道とともに」 https://www.ktr.mlit.go.jp/koufu/koshu/
「交通システムの発展と社会的要因との関係：山梨県を事例に」社会技術研究論文集8巻（2011年） https://www.jstage.jst.go.jp/article/sociotechnica/8/0/8_0_11/_pdf
{S_CODH}
{S_POST}
{S_DEM}""",
    ),
}

relief("oh-kurobe", 137.38, 36.76, 137.68, 37.02, zoom=13, high=1500)
relief("oh-aimoto", 137.49, 36.82, 137.62, 36.91, zoom=14, high=900)
relief("oh-oya", 137.60, 36.92, 137.86, 37.09, zoom=13, high=1200)
relief("oh-fuji-wide", 138.42, 35.18, 139.20, 35.80, zoom=12, high=2600)
relief("oh-sasago-wide", 138.66, 35.52, 138.95, 35.76, zoom=13, high=1700)


@lru_cache(1)
def paths():
    return json.loads((HERE / "out/data/old-hokuriku-paths.json").read_text())


@lru_cache(None)
def way(name):
    return np.array(paths()[name], float)


def post(name):
    return np.array(paths()["posts"][name], float)


def grow(u, a, b):
    return 0.03 + 0.97 * seg(u, a, b)


def walkers(a, p, u, n, gap=0.03, speed=1.0, color=WHITE, r_=14):
    """道を行く人の列。"""
    for i in range(n):
        f = u * speed - gap * i
        if 0.005 < f < 1:
            dot(a, *cut(p, 0, f)[-1], r_, color, 3)


# ---- 黒部川
AIMOTO = np.array([137.5540, 36.8623])  # 街道の線が黒部川を渡る所
MOUTHS = [(137.430, 36.895), (137.425, 36.922), (137.462, 36.943), (137.500, 36.955), (137.533, 36.962)]  # 流れが変わる絵 (模式) の行き先


def fan_map(u, s=0.04):
    cam = drift(fit(137.425, 36.845, 137.590, 36.965, (60, 290, 930, 990)), u, s)
    a = ground("oh-kurobe", cam)
    return cam, a


def river(a, cam, q=1.0, w=18):
    for g in paths()["river"]:
        line(a, xy(cam, np.array(g)), WATER if q < 1 else ICE, w)


def ends(a, cam):
    pin(a, xy(cam, post("三日市")), "三日市", 0, 84, 92)
    pin(a, xy(cam, post("泊")), "泊", 38, -6, 92)


def rocks(a, u):
    """峡谷の両岸の岩と急流。"""
    waves(a, 930, u * 2, WATER, 16)
    x = np.linspace(180, 800, 60)
    for k in range(4):
        y = 965 + 28 * k + 7 * np.sin(x / 38 + u * 60 + k)
        line(a, np.stack([x, y], 1), ICE, 6, 1, (50, 40), False)
    c = mix(BROWN, BG, 0.25)
    poly(a, [(0, 640), (190, 640), (215, 760), (185, 860), (240, 1080), (0, 1080)], c)
    poly(a, [(1080, 640), (790, 640), (765, 760), (795, 860), (740, 1080), (1080, 1080)], c)


def kurobe(j, u):
    if j == 3:
        a = blank()
        rocks(a, u)
        q = seg(u, 0.05, 0.4)
        for i in range(4):  # 刎木。下から順に、長く張り出す
            g = seg(q, 0.2 * i, 0.2 * i + 0.4)
            if g > 0:
                n, y = (90 + 55 * i) * g, 800 - 42 * i
                for x0, d in ((120, 1), (860, -1)):
                    line(a, [(x0, y + 45), (x0 + d * (75 + n), y - 10 * g)], BROWN, 26, halo=True)
        g = seg(u, 0.38, 0.5)
        if g > 0:
            line(a, [(490 - 470 * g, 632), (490 + 470 * g, 632)], HIGH, 26)
            for i in range(3):
                f = (u * 0.7 + 0.33 * i) % 1
                if u > 0.5:
                    person(a, 60 + 880 * f, 622, 0.8)
        put(a, 490, 290, "60m余り", 190, MINT, seg(u, 0.42, 0.55))
        top(a, "橋の脚が無い", 150)
        note(a, SKETCH, 60, 1046)
        return a
    if j == 5:
        a = blank()
        box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))
        t = np.linspace(0, 1, 120)
        half = 62 + 200 * np.interp(t, [0.45, 0.68], [0, 1])
        mid = 640
        poly(a, np.vstack([np.stack([1080 * t, mid - half], 1), np.stack([1080 * t, mid + half], 1)[::-1]]), WATER)
        for k in range(5):
            g = (u * 1.3 + k / 5) % 1
            line(a, [(1080 * g, mid - 30 + 15 * k), (1080 * g + 80, mid - 30 + 15 * k)], ICE, 7, halo=False)
        for x, h in ((230, 120), (790, 300)):
            line(a, [(x, mid - h), (x, mid + h)], HIGH, 44)
            f = 0.5 - 0.5 * math.cos(u * 9)
            car(a, x, mid - h + 2 * h * f + 30, 0.45)
        put(a, 230, 860, "狭い所", 100, WHITE)
        put(a, 590, 985, "広い所", 100, WHITE)
        ask(a, 500, 400, 200, WHITE, seg(u, 0.1, 0.25), u)
        top(a, "橋はどちらに？", 150)
        note(a, SKETCH, 60, 1046)
        return a
    if j == 2:
        cam = drift(fit(137.515, 36.838, 137.595, 36.890, (30, 230, 950, 1040)), u, 0.06)
        a = ground("oh-aimoto", cam)
        river(a, cam, 1, 26)
        h = xy(cam, way("hill"))
        line(a, h, CORAL, 24)
        p = xy(cam, AIMOTO)
        q = seg(u, 0.35, 0.6)
        k = 1 + 0.12 * math.sin(u * 22)
        for d in (np.array([0.80, -0.60]), np.array([-0.80, 0.60])):  # 両側から迫る岩
            arrow(a, p + d * 290 * k, p + d * 75 * k, WHITE, 22, q)
        dot(a, *p, 30, HIGH, 6)
        pulse(a, p, u, HIGH, 60)
        run(a, h, u, WHITE)
        put(a, p[0] + 165, p[1] + 215, "愛本", 150, HIGH, seg(u, 0.12, 0.25), "l")
        put(a, 60, 330, "岩盤が迫る", 100, WHITE, seg(u, 0.5, 0.62), "l")
        top(a, "1662年", 190)
        note(a, ABOUT, 60, 1046)
        return a
    cam, a = fan_map(u)
    h, s = xy(cam, way("hill")), xy(cam, way("sea"))
    if j == 0:
        river(a, cam)
        line(a, s, GREY, 14, 1, DASH, False)
        line(a, h, CORAL, 28, grow(u, 0, 0.4))
        if u > 0.4:
            run(a, h, (u - 0.4) / 0.6, WHITE)
        put(a, *xy(cam, (137.472, 36.903)), "黒部川", 88, ICE)
        put(a, 60, 330, "日本海", 88, ICE, 1, "l")
        top(a, "なぜ山のほうへ？", 150)
        ends(a, cam)
    elif j == 1:
        river(a, cam, 0.5, 14)
        m = xy(cam, AIMOTO)
        for i, e in enumerate(MOUTHS):  # 流れが入れ替わる
            v = math.exp(-((((u * 1.6 - i * 0.2) % 1) - 0.5) ** 2) / 0.02)
            e = xy(cam, e)
            t = np.linspace(0, 1, 60)[:, None]
            n = np.array([-(e - m)[1], (e - m)[0]]) / np.hypot(*(e - m))
            p = m + (e - m) * t + n * 26 * np.sin(t * 9 + i) * t
            if v > 0.05:
                line(a, p, ICE, int(6 + 26 * v), halo=False)
        line(a, h, CORAL, 28, grow(u, 0.35, 0.75))
        dot(a, *m, 30, HIGH, 6)
        pulse(a, m, u, HIGH, 60)
        put(a, m[0] + 40, m[1] - 90, "橋", 130, HIGH, seg(u, 0.5, 0.62), "l")
        if u < 0.5:
            top(a, "流れが変わる", 150, ICE)
        else:
            top(a, "狭い所に橋", 165, CORAL, seg(u, 0.5, 0.6))
        ends(a, cam)
        note(a, "流れの変化は模式図、道の位置は目安", 60, 1046)
        return a
    else:
        river(a, cam, 0.5, 14)
        line(a, h, CORAL, 26)
        line(a, s, MINT, 26)
        for p, km, c in ((h, 21.7, CORAL), (s, 15.3, MINT)):  # 同じ速さで歩く
            f = min(u * 1.12 * 21.7 / km, 1)
            q = cut(p, 0, max(f, 0.01))[-1]
            dot(a, *q, 26 + 3 * math.sin(u * 45), WHITE, 6)
        put(a, 490, 120, "山側 約22km", 140, CORAL, seg(u, 0.0, 0.12))
        put(a, 60, 262, "海側 約15km", 100, MINT, seg(u, 0.3, 0.42), "l")
        put(a, *xy(cam, (137.505, 36.905)), "6kmほど長い", 100, WHITE, seg(u, 0.42, 0.54))
        ends(a, cam)
    note(a, ABOUT, 60, 1046)
    return a


# ---- 親不知
@lru_cache(1)
def cliff():
    """海岸から内陸への標高の断面 (東経 137.695 度のまわり約 50 m の平均)。m の (距離, 高さ)。"""
    g, lon, lat = Dem(14).grid(137.68, 36.975, 137.71, 37.0)
    c = np.nan_to_num(g)[:, np.abs(lon - 137.695) < 3e-4].mean(1)
    y0 = lat[c > 1].max()
    d = (y0 - lat) * 110950
    k = (d >= -5) & (d <= 1150)
    o = np.argsort(d[k])
    return np.stack([d[k][o], c[k][o]], 1)


SHORE, SEA, PX = 230, 900, 0.9  # 断面の海岸の x、海面の y、1 m あたりの画素 (縦横同じ)


def cliff_section(u, px=PX):
    a = blank()
    waves(a, SEA, u, WATER, 9)
    p = cliff()
    q = np.stack([SHORE + p[:, 0] * px, SEA - p[:, 1] * px], 1)
    poly(a, np.vstack([[(SHORE - 70, 1080), (SHORE - 25, SEA + 6)], q, [(1080, q[-1, 1]), (1080, 1080)]]), mix(GREEN, BG, 0.25))
    return a, q


def coast_map(u, near=False):
    cam = drift(fit(137.672, 36.978, 137.765, 37.030, (30, 250, 950, 980)) if near else fit(137.640, 36.950, 137.812, 37.055, (50, 250, 930, 1000)), u, 0.05)
    return cam, ground("oh-oya", cam), xy(cam, way("oya"))


def oyashirazu(j, u):
    if j == 0:
        cam, a, p = coast_map(u)
        line(a, p, CORAL, 24, grow(u, 0, 0.35))
        run(a, p, u, WHITE)
        pin(a, xy(cam, post("市振")), "市振", 0, 90, 92)
        pin(a, xy(cam, post("青海")), "青海", 0, 95, 92)
        m = xy(cam, (137.705, 36.9965))
        pulse(a, m, u, HIGH, 60)
        put(a, m[0] - 40, m[1] - 145, "親不知", 140, HIGH)
        put(a, 60, 330, "日本海", 96, ICE, 1, "l")
        top(a, "なぜ波打ち際？", 160)
        note(a, ABOUT, 60, 1046)
    elif j == 1:
        a, q = cliff_section(u)
        line(a, q, HIGH, 14, grow(u, 0.0, 0.4), halo=False)
        x = SHORE - 18
        person(a, x, SEA + 2 - 5 * abs(math.sin(u * 24)), 0.75, CORAL)
        arrow(a, (x, 540), (x, SEA - 130), CORAL, 18, seg(u, 0.45, 0.6))
        put(a, 40, 480, "街道", 120, CORAL, seg(u, 0.45, 0.6), "l")
        put(a, 100, 962, "海", 84, WHITE)
        k = seg(u, 0.25, 0.4)
        put(a, 930, 340, "1km先で", 88, WHITE, k, "r")
        put(a, 930, 445, "高さ約400m", 104, WHITE, k, "r")
        top(a, "山が海へ落ちこむ", 120)
        note(a, "標高の断面。縦と横は同じ縮尺", 250, 1046)
    elif j == 2:
        a = blank()
        poly(a, [(0, 230), (1080, 230), (1080, 640), (0, 640)], mix(BROWN, BG, 0.35))
        for i in range(12):  # 断崖の岩肌
            x = 40 + 92 * i
            line(a, [(x, 240), (x + 26 * math.sin(i * 2.1), 420), (x - 18 * math.cos(i), 640)], mix(BROWN, BG, 0.62), 12, halo=False)
        box(a, 0, 640, 1080, 1080, HIGH)
        tide = 0.5 - 0.5 * math.cos(u * 4 * math.pi)  # 寄せては返す波。2 回
        edge = 930 - 190 * (1 - tide)
        x = np.linspace(0, 1080, 120)
        for d, c in ((0, WHITE), (26, WATER)):
            poly(a, np.vstack([np.stack([x, edge + d + 16 * np.sin(x / 60 + u * 14)], 1), [(1080, 1080), (0, 1080)]]), c)
        for i in range(3):  # 波が引いた間に走る
            f = 0.08 + 0.60 * (seg(u, 0.08, 0.42) * 0.5 + seg(u, 0.58, 0.92) * 0.5) - 0.13 * i
            person(a, 1000 * f + 260, 725 - 12 * abs(math.sin(u * 60 + i)), 0.95, CORAL)
        put(a, 490, 420, "断崖", 130, WHITE)
        put(a, 490, 1000, "日本海", 96, ICE)
        top(a, "波の合間に走る", 145)
        note(a, SKETCH, 60, 1046)
    elif j == 3:
        cam, a, p = coast_map(u, True)
        line(a, p, CORAL, 22)
        walkers(a, p, 0.25 + u, 24, 0.016, 0.62, WHITE, 15)
        put(a, 60, 330, "加賀藩の行列", 108, WHITE, seg(u, 0.02, 0.12), "l")
        put(a, 60, 470, "松尾芭蕉", 108, MINT, seg(u, 0.4, 0.52), "l")
        put(a, *xy(cam, (137.725, 36.987)), "断崖の続く山", 88, HIGH)
        top(a, "殿様も芭蕉も", 160)
        note(a, ABOUT, 60, 1046)
    elif j == 4 and u < 0.5:
        a, q = cliff_section(u, 2.2)
        v = u / 0.5
        i = int(np.argmin(np.abs(q[:, 1] - (SEA - 200))))
        c = q[i]
        g = seg(v, 0.1, 0.4)
        poly(a, [(c[0] - 60, c[1]), (c[0] + 190 * g, c[1]), (c[0] + 190 * g, c[1] - 170 * g), (c[0] - 60, c[1] - 170 * g)], BG)
        line(a, [(c[0], c[1]), (c[0] + 190 * g, c[1])], CORAL, 18, halo=False)
        if g > 0.9:
            person(a, c[0] + 40 + 100 * seg(v, 0.4, 1), c[1] - 8 - 5 * abs(math.sin(v * 20)), 0.95)
        put(a, 60, 480, "崖を削る", 120, WHITE, seg(v, 0.2, 0.4), "l")
        put(a, 100, 962, "海", 84, WHITE)
        top(a, "明治16年", 180, CORAL)
        note(a, "削った道の位置は模式図", 250, 1046)
    elif j == 4:
        cam, a, p = coast_map(u, True)
        v = (u - 0.5) / 0.5
        for key, c, name, y, t0 in (("r8", MINT, "国道8号", 330, 0.0), ("exp", CORAL, "北陸自動車道", 470, 0.35)):
            for g in paths()[key]:
                m = xy(cam, np.array(g))
                m = m if m[0, 0] < m[-1, 0] else m[::-1]
                m = m[(m[:, 0] > -300) & (m[:, 0] < 1380)]
                if len(m) > 1 and v > t0:
                    line(a, m, c, 16, grow(v, t0, t0 + 0.3))
                    run(a, m, (v * 1.3) % 1, WHITE, 0.08, 9)
            put(a, 60, y, name, 108, c, seg(v, t0, t0 + 0.12), "l")
        top(a, "のちの2本の道", 145)
        note(a, ABOUT, 60, 1046)
    else:
        a = blank()
        mountain(a, 300, 900, 760, 560, mix(GREEN, BG, 0.2))
        mountain(a, 800, 900, 700, 440, mix(GREEN, BG, 0.35))
        box(a, 0, 895, 1080, 1080, mix(BROWN, BG, 0.4))
        t = np.linspace(0, 1, 160)
        w = np.stack([40 + 1000 * t, 880 - 330 * np.sin(np.pi * t) + 38 * np.sin(t * 42)], 1)
        line(a, w, HIGH, 30, halo=False)
        for i in range(3):
            q = cut(w, 0, min(max(0.06 + 0.78 * u + 0.07 * (1 - i), 0.02), 0.98))[-1]
            person(a, q[0], q[1] - 5 * abs(math.sin(u * 50 + i)), 0.85, CORAL if i == 0 else WHITE)
        ask(a, 830, 370, 250, WHITE, 1, u)
        top(a, "昔は大変だった道", 125)
        note(a, SKETCH, 60, 1046)
    return a


# ---- 笹子峠と御坂峠
SASAGO, MISAKA, YOSHIDA, FUJI = (138.7805, 35.6127), (138.779, 35.5590), (138.808, 35.487), (138.7274, 35.3606)
ROUTE8 = [(138.9437, 35.6129), (138.930, 35.590), (138.905, 35.552), (138.860, 35.525), YOSHIDA, (138.780, 35.505), (138.772, 35.530), MISAKA,
          (138.760, 35.578), (138.728, 35.602), (138.690, 35.630), (138.6467, 35.6536), (138.5724, 35.6605)]  # 昔の国道。大月、富士吉田、御坂峠、石和、甲府を、谷にそって結んだ目安  # fmt: skip


@lru_cache(1)
def route8():
    p = np.array(ROUTE8)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    q = np.stack([np.interp(np.linspace(0, d[-1], 260), d, p[:, i]) for i in (0, 1)], 1)
    for _ in range(30):
        q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    return q


def kofu_map(u):
    cam = drift(fit(138.535, 35.325, 138.990, 35.690, (30, 240, 950, 975)), u, 0.03)
    return cam, ground("oh-fuji-wide", cam), xy(cam, route8()), xy(cam, way("koshu"))


def misaka(j, u):
    if j in (0, 2):
        cam, a, n, k = kofu_map(u)
        o, f = xy(cam, post("大月")), xy(cam, FUJI)
        line(a, k, GREY, 14, 1, DASH, False)
        line(a, n, CORAL, 28, grow(u, 0, 0.35) if j == 0 else grow(u, 0.05, 0.7))
        put(a, f[0] - 30, f[1] - 105, "富士山", 120, WHITE)
        pin(a, xy(cam, post("甲府柳町")), "甲府", 10, 85, 96)
        if j == 0:
            if u > 0.35:
                run(a, n, (u - 0.35) / 0.65, WHITE)
            pin(a, o, "大月", 0, 85, 92)
            put(a, 935, o[1] - 100, "東京へ", 84, WHITE, 1, "r")
            arrow(a, o + (25, -10), o + (125, -30), WHITE, 13)
            top(a, "なぜ富士山へ？", 160)
        else:
            pin(a, o, "大月", 0, -80, 96)
            pin(a, xy(cam, YOSHIDA), "富士吉田", 50, 35, 88, WHITE, seg(u, 0.25, 0.35))
            m = xy(cam, MISAKA)
            pin(a, m, "御坂峠", -35, 45, 110, HIGH, seg(u, 0.45, 0.55), 24)
            run(a, n, max(0.01, (u - 0.05) / 0.65) if u < 0.7 else (u - 0.7) / 0.3, WHITE)
            top(a, "昭和の初めの国道", 125, CORAL)
        note(a, "昔の国道は、地名を結んだ目安", 60, 1046)
        return a
    if j == 1:
        cam = drift(fit(138.700, 35.575, 138.900, 35.690, (20, 250, 960, 1000)), u, 0.05)
        a = ground("oh-sasago-wide", cam)
        k = xy(cam, way("koshu"))
        line(a, k, MINT, 24)
        walkers(a, k, u + 0.4, 5, 0.03, 0.55)
        s = xy(cam, SASAGO)
        dot(a, *s, 30, HIGH, 6)
        pulse(a, s, u, HIGH, 62)
        put(a, s[0], s[1] + 140, "笹子峠", 150, HIGH)
        pin(a, xy(cam, post("勝沼")), "勝沼", 0, -85, 96)
        put(a, 930, 440, "江戸時代の甲州街道", 66, MINT, seg(u, 0.3, 0.42), "r")
        top(a, "いちばんの難所", 145, CORAL)
        note(a, ABOUT, 60, 1046)
        return a
    if j == 3:
        a = blank()
        poly(a, [(0, 1080), (0, 860), (300, 420), (490, 270), (690, 420), (1080, 880), (1080, 1080)], mix(GREEN, BG, 0.3))
        n = 8  # つづら折り
        t = np.linspace(0, 1, 500)
        half = 330 - 210 * t
        w = np.stack([490 + half * np.arcsin(np.sin(t * math.pi * n)) / (math.pi / 2), 1000 - 620 * t], 1)
        w = np.stack([np.convolve(np.pad(w[:, i], 6, "edge"), np.ones(13) / 13, "valid") for i in (0, 1)], 1)
        line(a, w, BROWN, 40)
        f = 0.03 + 0.92 * u
        run(a, w, f, HIGH, 0.12, 14)
        q = cut(w, 0, f)[-1]
        car(a, q[0], q[1] + 22, 0.62, CORAL)
        number(a, u, 30, "か所", 130, 200, CORAL, start=0.1, end=0.5)
        put(a, 60, 340, "舗装なし", 100, WHITE, seg(u, 0.25, 0.38), "l")
        note(a, "模式図。カーブの数と形は実際と違う", 60, 1046)
        return a
    if j == 4:
        a = blank()
        poly(a, [(0, 1080), (0, 830), (230, 690), (430, 440), (510, 420), (720, 660), (1080, 850), (1080, 1080)], mix(GREEN, BG, 0.3))
        p = np.array([(60, 880), (930, 880)], float)
        line(a, p, BG, 104, halo=False)
        line(a, p + (0, 34), HIGH, 14, grow(u, 0.05, 0.3), halo=False)
        for i in range(3):
            f = (u * 1.4 + i / 3) % 1
            if u > 0.25:
                car(a, 100 + 790 * f, 912, 0.62, CORAL if i else MINT)
        put(a, 490, 745, "新笹子トンネル", 100, WHITE, seg(u, 0.1, 0.22))
        put(a, 490, 300, "約1時間40分短く", 114, MINT, seg(u, 0.42, 0.55))
        top(a, "昭和33年", 180)
        note(a, SKETCH, 60, 1046)
        return a
    a = blank()  # 見た人への問い。山を避けて回る道
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.55))
    t = np.linspace(0, 1, 120)
    w = np.stack([60 + 860 * t, 520 + 400 * np.sin(np.pi * t) ** 0.8], 1)
    line(a, w, HIGH, 44, halo=False)
    line(a, [(60, 520), (920, 520)], GREY, 12, 1, DASH, False)
    mountain(a, 490, 760, 470, 400, GREEN)
    q = cut(w, 0, 0.04 + 0.9 * u)[-1]
    car(a, q[0], q[1] + 20, 0.95)
    ask(a, 490, 650, 200, WHITE, 1, u)
    top(a, "遠回りする道は？", 130)
    note(a, SKETCH, 60, 1046)
    return a
