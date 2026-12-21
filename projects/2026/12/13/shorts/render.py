from voices import stories
from design import BG, MINT, CORAL, ICE, label
from PIL import Image, ImageDraw
from pathlib import Path
from functools import lru_cache
import sys
import subprocess
import shutil

base = Path("../../../../_release/_shorts")
K = Path("../tokyo-dominated-by-konbini/shorts")
S = Path("../tokyo-sky-view-factor/shorts")
meta = {
    "density": (
        "コンビニの山",
        "徒歩５分圏  /  東京23区",
        "技巧",
        MINT,
        "23区の250mメッシュ8,210地点で、道路を歩いて5分の範囲にある店舗数を高さにしました。各町の値は町内の測定地点の最大値。東池袋一丁目の35店は、同じ出発点から各店まで行けるという意味です。",
    ),
    "neighbors": (
        "どっちのコンビニ？",
        "品川区・旗の台駅前",
        "人",
        CORAL,
        "待ち合わせは架空の会話です。旗の台の２店の距離は店舗の登録座標間の直線距離で、入口間の実測ではありません。23区の別チェーン同士で30m以内の組は同じ建物の中も含めて56組でした。",
    ),
    "long-walk": (
        "牛乳１本の帰り道",
        "東京23区  /  近くの店まで",
        "人",
        ICE,
        "夜の買い物を想定した物語です。各町内の250mメッシュ中心から最寄りの対象店までの直線距離の最大値を表示。個別の家からの距離や道路の長さではありません。店舗の夜間営業は未確認です。",
    ),
    "shadow-race": (
        "影が渋谷を走る",
        "冬至  /  ３Ｄシミュレーション",
        "技巧",
        ICE,
        "渋谷駅前の影を早送りし、冬至の太陽の低さを図解しました。影の長さは高さ100mの建物を水平な地面に置いた模式計算。周囲の建物による遮蔽は模式図には含めていません。",
    ),
    "meeting": (
        "冬の待ち合わせ",
        "渋谷と池袋  /  冬至",
        "人",
        CORAL,
        "駅前で友達を待つなら、どちらが長く日なたになるでしょうか。駅ごとの最長地点で比較した累計です。駅前全体の平均や、任意の待ち合わせ時刻の日当たりを示す値ではありません。改札からの徒歩距離と駅の範囲からの距離は異なります。",
    ),
    "sky-duel": (
        "空の広さで決着",
        "冬至  /  山手線30駅",
        "技巧",
        MINT,
        "日暮里と原宿で、8時間すべて日が当たる地点がありました。同点なら天空率で順位を決める本編独自のルールです。空の図は測定地点から見た方位別の遮蔽物を天頂中心の円に投影。数値は東京都の点群による計算結果を丸めています。",
    ),
}
meta.update(
    {
        "office": (
            "昼休みの千代田区",
            "コンビニ  /  東京23区",
            "人",
            CORAL,
            "昼休みの会話は創作です。住民は2020年国勢調査、昼は国土交通省 人流オープンデータ（2019年平日11〜14時、CC BY 4.0）を加工。店舗と人口は集計年が異なります。",
        ),
        "chains": (
            "真ん中に穴？",
            "コンビニ勢力図  /  東京23区",
            "技巧",
            MINT,
            "区ごとの店舗数首位で色分けした模式図。",
        ),
        "kanda-lunch": (
            "日なたで一杯",
            "冬至  /  神田駅西口",
            "人",
            ICE,
            "コーヒーを飲む場面は創作です。神田駅周辺の最長地点で試算しました。時計は真太陽時です。",
        ),
        "six-stations": (
            "６駅の影を早送り",
            "冬至  /  山手線",
            "技巧",
            MINT,
            "各駅周辺で日照時間が最長の地点を比較。順位はこの６駅の中でのものです。",
        ),
    }
)
meta.update(
    {
        "ueno-excerpt": (
            "上野駅の日なた",
            "冬至  /  パンダ橋",
            "その他",
            MINT,
            "上野駅周辺の地上の最長地点と、別に計算したパンダ橋上の１地点を比較。橋上は地上の順位に含みません。天空率は見上げた半球を水平面に投影したときの空の割合です。",
        ),
        "yutenji-excerpt": (
            "駅前に何店？",
            "祐天寺駅と田町駅  /  半径100m",
            "その他",
            CORAL,
            "１日の乗降客数は駅全体の値。店舗数は祐天寺駅前と田町駅三田口付近の各集計中心から半径100mで比較しました。\n乗降客数　国土交通省 国土数値情報を加工\n写真（トリミング）Wikimedia Commons　MaedaAkihiko（CC0）https://commons.wikimedia.org/wiki/File:Yutenji-STA_South-Gate.jpg ／ Nesnad（CC BY 3.0）https://commons.wikimedia.org/wiki/File:Tamachistation-mitaentrance-westentrance-jan27-2015.jpg https://creativecommons.org/licenses/by/3.0/",
        ),
    }
)
sources = [
    "対象はセブン-イレブン、ファミリーマート、ローソン、ミニストップ、デイリーヤマザキの５チェーン。駅構内・上階も含みます。\n店舗　AllThePlaces（2026年12月5日取得、CC0）\nメッシュ　総務省統計局 国勢調査2020（e-Stat）\n歩行圏　© OpenStreetMap contributors（Valhalla） https://www.openstreetmap.org/copyright\n#コンビニ #東京",
    "晴れた冬至の真太陽時８〜16時（太陽が真南の時刻を12時）を10分刻みで試算。国土数値情報の駅の形から200m以内の地上の歩道・広場を約5m間隔で調べ、目の高さは1.5mとしました。樹木や高架の下は実際より日陰に寄る場合があります。\n東京都デジタルツイン実現プロジェクト 3D点群（2024、CC BY 4.0）を加工\n国土交通省 PLATEAU・国土数値情報（鉄道データ）を加工\n地図・歩道　© OpenStreetMap contributors https://www.openstreetmap.org/copyright\n#山手線 #冬至",
]


@lru_cache(42)
def card(slug, j):
    name = slug.split("/")[1]
    title, sub, _, accent, _ = meta[name]
    im = Image.new("RGB", (1080, 1920), BG)
    d = ImageDraw.Draw(im)
    label(d, 512, 100, sub, 40, accent)
    label(d, 512, 215, title, 82)
    lines = stories[slug][1][j][1].split("|")
    for i, msg in enumerate(lines):
        label(
            d,
            507,
            1460 + i * 108 + 54 * (2 - len(lines)),
            msg,
            80,
            accent if i else "#ffffff",
            900,
        )
    store = slug.startswith("tokyo-konbini")
    label(
        d,
        513,
        1686,
        "対象５チェーン  /  AllThePlaces"
        if store
        else "真太陽時  /  晴天のシミュレーション",
        32,
        "#dedee2",
    )
    label(
        d,
        515,
        1743,
        "地理院タイル加工・© OpenStreetMap contributors"
        if store
        else "東京都3D点群・PLATEAU・地理院タイル加工・© OpenStreetMap contributors",
        25,
        "#bfbfc8",
    )
    if meta[name][2] == "人":
        label(d, 510, 1792, "イラスト　いらすとや", 28)
    return im


def frame(slug, i):
    j, f = divmod(i, 150)
    name = slug.split("/")[1]
    if slug.startswith("tokyo-konbini"):
        from stores import scene
    else:
        from sun import scene
    im = card(slug, j).copy()
    key = stories[slug][1][j][2]
    if name.endswith("-excerpt"):
        import excerpts

        pic = excerpts.frame(key, f / 149)
    elif name in ("office", "chains", "six-stations", "kanda-lunch"):
        from extra import special

        pic = special(key, f / 149)
    else:
        pic = scene(key, f)
    im.paste(pic, (0, 296))
    ImageDraw.Draw(im).rectangle(
        (0, 1376, 1080 * (i + 1) / 900, 1383), fill=meta[name][3]
    )
    return im


def render(slug):
    p = Path("out") / slug
    target = base / slug
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1080x1920",
        "-r",
        "30",
        "-i",
        "-",
        "-i",
        str(p / "mix.mp3"),
        "-c:v",
        "libx264",
        "-threads",
        "3",
        "-preset",
        "veryfast",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "copy",
        "-movflags",
        "+faststart",
        str(p / "video.mp4"),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for i in range(900):
            proc.stdin.write(frame(slug, i).tobytes())
        proc.stdin.close()
        assert proc.wait() == 0
    target.mkdir(exist_ok=True, parents=True)
    shutil.copyfile(p / "video.mp4", target / "video.mp4")
    metadata(slug)
    print(slug, flush=True)


def metadata(slug):
    target = base / slug
    name = slug.split("/")[1]
    (target / "title.md").write_text(stories[slug][0] + "\n")
    (target / "description.txt").write_text(
        meta[name][-1]
        + "\n\n"
        + (
            "空中写真　国土地理院 地理院タイルを加工\n"
            if name
            not in (
                "density",
                "sky-duel",
                "office",
                "chains",
                "kanda-lunch",
                "six-stations",
            )
            else ""
        )
        + (
            "イラスト　いらすとや（みふねたかし） https://www.irasutoya.com/\n"
            if meta[name][2] == "人"
            else ""
        )
        + sources[int(slug.startswith("tokyo-sunshine"))]
        + " #Shorts\n声　VOICEVOX:雀松朱司\n"
    )


if __name__ == "__main__":
    for s in sys.argv[1:] or stories:
        render(s)
