# コンビニの試算 (2026-12-12)

`../feasibility.md` の数字を出したスクリプト。どれもリポジトリのルートから、ホストの資源制限 (systemd-run の MemoryMax と CPUQuota) を掛けて、DuckDB 1.5.5 以上で流す。

```sh
uv run --with 'duckdb>=1.5.5' python -I <スクリプト> <OSM の parquet のディレクトリ> [<メッシュの parquet>]
```

- `konbini_count.py`: `shop=convenience` の件数を、点と面、`brand:wikidata`、区ごとに数える。
- `cover.py`: 区ごとの大手 3 社の件数を、店舗検索の集計と比べる。比べる相手は `uub_23ku.tsv` (区名、セブン、ファミマ、ローソン、8 チェーン合計の 5 列、タブ区切り) で、uub.jp の「コンビニエンスストア 市区町村データランキング」の表から作る。第三者のページの写しなので commit しない。
- `trial.py`: 国勢調査 2020 の 250 m メッシュ (T001102、JGD2000) の中心から直線 400 m 以内の店の数、大手の会社の数、人口を出し、`res.csv` に書く。
- `iso_count.py`: Valhalla の徒歩 5 分の到達圏 (`iso.json`) の中の店を数える。

入力:

- OSM: 東京 23 区の凍結データ (planet-260831 から切り出し、osm2pgsql の列構成の parquet)
- 人口: e-Stat の国勢調査 2020 の 250 m メッシュ (CC BY 4.0 互換)
- 到達圏: 自前の Valhalla の `/isochrone`、`costing=pedestrian`、`contours=[{"time":5}]`
