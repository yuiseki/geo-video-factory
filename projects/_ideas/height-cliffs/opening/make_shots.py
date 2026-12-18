"""冒頭 3D カット (PLATEAU++ 実寸) のショット JSON を生成する。

Usage:
    python3 projects/_ideas/height-cliffs/opening/make_shots.py

前提:
    out/voice/timing.json が narration.py で生成済みであること。
    PLATEAU++ v0.3.0 の共有キャッシュ (麻布台 2 ボックス・西新宿 2 ボックス) を
    out/plateau-* に相対リンクして参照する。
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

# 既存の PLATEAU++ v0.3.0 キャッシュ (2025年度 LOD2 テクスチャ付き)
AZABU_BOXES = {
    "azabu-w": "84d0c06c826a51ae",  # [139.7039, 35.6462, 139.7446, 35.6740]
    "azabu-e": "c0583236f8688f4a",  # [139.7446, 35.6462, 139.7820, 35.6740]
}
SHINJUKU_BOXES = {
    "shinjuku-w": "44e60508b6e29861",  # [139.6622, 35.6726, 139.7067, 35.7035]
    "shinjuku-e": "200b3f76fbcc4a5a",  # [139.7040, 35.6740, 139.7430, 35.7017]
}

ANOMALY_RED = "#D9141E"


def ensure_links() -> None:
    out = HERE / "out"
    out.mkdir(parents=True, exist_ok=True)
    for name, box_id in {**AZABU_BOXES, **SHINJUKU_BOXES}.items():
        p = out / f"plateau-{name}"
        if p.exists() or p.is_symlink():
            continue
        target = Path("../../../../../tmp/.cache/plateau-pp/v0.3.0/boxes") / box_id
        p.symlink_to(target)


def make_spec(duration: float, boxes: dict[str, str], shot: dict, *, draw_dist: int = 4500) -> dict:
    pb = [{"manifest": f"out/plateau-{k}/manifest.json", "heightOffset": -39} for k in boxes]
    return {
        "width": 1920,
        "height": 1080,
        "fps": 30,
        "base": "seamlessphoto",
        "dem": "gsi5a",
        "hillshade": 0.25,
        "saturation": -0.06,
        "contrast": 0.08,
        "creditBar": True,
        "credits": [],
        "drawDistanceM": draw_dist,
        "plateauBuildings": pb,
        "shots": [shot | {"duration": round(duration, 3)}],
    }


def main() -> None:
    ensure_links()
    tl = json.loads((HERE / "out/voice/timing.json").read_text(encoding="utf-8"))
    cuts = tl["cuts"]

    shots_dir = HERE / "shots"
    shots_dir.mkdir(exist_ok=True)

    # Cut 1: 麻布台ヒルズ森 JP タワー (312.1 m) と道 1 本東の低層市街地 (平均 12.4 m, 24.8 倍)
    # 塔の頂部までフレームに収めつつ、道 1 本を挟んだ東側の低層街区と赤い境界線を明瞭に見せる
    d1 = cuts["azabudai_3d"][1] - cuts["azabudai_3d"][0] + 0.45
    azabu_line = [
        [139.74142, 35.65910],
        [139.74132, 35.66010],
        [139.74126, 35.66105],
        [139.74120, 35.66210],
        [139.74115, 35.66310],
    ]
    spec1 = make_spec(
        d1,
        AZABU_BOXES,
        {
            "ease": "inOut",
            "from": {"center": [139.74145, 35.66115], "zoom": 15.95, "pitch": 58, "bearing": -18},
            "to":   {"center": [139.74125, 35.66125], "zoom": 16.25, "pitch": 56, "bearing": -4},
            "overlays": [
                {
                    "type": "line",
                    "coords": azabu_line,
                    "color": ANOMALY_RED,
                    "width": 11,
                    "show": [0.34, 1.0],
                    "draw": [0.35, 0.64],
                    "fade": 0.04,
                },
            ],
        },
    )
    (shots_dir / "azabudai.json").write_text(json.dumps(spec1, ensure_ascii=False, indent=2), encoding="utf-8")

    # Cut 2: 西新宿 5 丁目 (183.1 m 超高層と道 1 本西の 7.3 m 住宅街, 25.1 倍)
    # 右に超高層ビル群の壁、左に一面の低層住宅街。黒い空が出ないピッチ (55->53) で画面全面を都市にする
    d2 = cuts["shinjuku_3d"][1] - cuts["shinjuku_3d"][0] + 0.45
    shinjuku_line = [
        [139.68595, 35.69020],
        [139.68605, 35.69160],
        [139.68612, 35.69300],
        [139.68620, 35.69420],
        [139.68632, 35.69560],
        [139.68648, 35.69680],
    ]
    spec2 = make_spec(
        d2,
        SHINJUKU_BOXES,
        {
            "ease": "inOut",
            "from": {"center": [139.68690, 35.69310], "zoom": 15.90, "pitch": 55, "bearing": 16},
            "to":   {"center": [139.68660, 35.69380], "zoom": 16.20, "pitch": 53, "bearing": 26},
            "overlays": [
                {
                    "type": "line",
                    "coords": shinjuku_line,
                    "color": ANOMALY_RED,
                    "width": 11,
                    "show": [0.20, 1.0],
                    "draw": [0.22, 0.60],
                    "fade": 0.04,
                },
            ],
        },
    )
    (shots_dir / "shinjuku.json").write_text(json.dumps(spec2, ensure_ascii=False, indent=2), encoding="utf-8")

    # Cut 5 (Finale): 西新宿の超高層と低層住宅街の絶壁をやや引いた俯瞰でゆっくり引く背景
    d5 = cuts["finale"][1] - cuts["finale"][0] + 0.45
    spec5 = make_spec(
        d5,
        SHINJUKU_BOXES,
        {
            "ease": "linear",
            "tint": 0.44,
            "from": {"center": [139.68730, 35.69300], "zoom": 15.70, "pitch": 54, "bearing": 24},
            "to":   {"center": [139.68700, 35.69260], "zoom": 15.40, "pitch": 52, "bearing": 18},
            "overlays": [
                {
                    "type": "line",
                    "coords": shinjuku_line,
                    "color": ANOMALY_RED,
                    "width": 10,
                    "show": [0.0, 1.0],
                    "fade": 0.02,
                },
            ],
        },
    )
    (shots_dir / "finale.json").write_text(json.dumps(spec5, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Wrote shots: azabudai ({d1:.2f}s), shinjuku ({d2:.2f}s), finale ({d5:.2f}s)")


if __name__ == "__main__":
    main()
