from experiment import BASE, K, S
import subprocess
import shutil
from pathlib import Path


def excerpt(slug, source, duration, title, desc):
    out = Path("out") / slug
    out.mkdir(parents=True, exist_ok=True)
    dest = BASE / slug
    dest.mkdir(exist_ok=True, parents=True)
    speed = duration / 30
    common = ["ffmpeg", "-loglevel", "error", "-y", "-threads", "2"]
    subprocess.run(
        common
        + [
            "-t",
            str(duration),
            "-i",
            source,
            "-vn",
            "-af",
            f"atempo={speed},apad,atrim=duration=30,loudnorm=I=-17:TP=-1.6:LRA=7",
            "-ar",
            "48000",
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            out / "mix.mp3",
        ],
        check=True,
    )
    vf = f"setpts=PTS/{speed},fps=30,scale=1080:608,pad=1080:1920:0:656:0x16161d,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=900,setpts=N,setsar=1"
    subprocess.run(
        common
        + [
            "-t",
            str(duration),
            "-i",
            source,
            "-i",
            out / "mix.mp3",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-vf",
            vf,
            "-c:v",
            "libx264",
            "-threads",
            "3",
            "-preset",
            "veryfast",
            "-crf",
            "17",
            "-c:a",
            "copy",
            "-movflags",
            "+faststart",
            out / "video.mp4",
        ],
        check=True,
    )
    shutil.copyfile(out / "video.mp4", dest / "video.mp4")
    (dest / "title.md").write_text(title + "\n")
    (dest / "description.txt").write_text(
        desc
        + "\n本編の一部を抜粋し、30秒に収まるよう再生速度を調整しました。\n声　VOICEVOX:雀松朱司\n#Shorts\n"
    )


if __name__ == "__main__":
    excerpt(
        S + "ueno-excerpt",
        "../tokyo-sky-view-factor/body/out/sec8_ueno.mp4",
        985 / 30,
        "冬至の上野駅前、パンダ橋の日当たりは？",
        "冬至の真太陽時８〜16時、晴天を想定した本編の計算です。橋の上は駅前の地上歩道の順位から除外しています。\n東京都デジタルツイン実現プロジェクト 3D点群（2024、CC BY 4.0）、国土交通省 PLATEAU・国土数値情報、国土地理院 地理院タイルを加工。© OpenStreetMap contributors https://www.openstreetmap.org/copyright",
    )
    excerpt(
        K + "yutenji-excerpt",
        "../tokyo-dominated-by-konbini/chapters/candidates/ch06.mp4",
        33.9,
        "祐天寺と田町、駅前100mのコンビニは何店？",
        "本編の駅前比較から。祐天寺駅と田町駅三田口の周辺で５チェーンを集計。\n店舗 AllThePlaces（CC0）・国土交通省 国土数値情報（駅別乗降客数）・国土地理院 地理院タイル加工・© OpenStreetMap contributors https://www.openstreetmap.org/copyright\n写真 Yutenji-STA Central-Gate、South-Gate：MaedaAkihiko（CC0）／Tamachi station Mita entrance：Nesnad（CC BY 3.0）https://creativecommons.org/licenses/by/3.0/ いずれもWikimedia Commons。",
    )
