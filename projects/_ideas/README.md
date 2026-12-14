# geo-video-factory: ideas

**以下を満たすまで、このディレクトリから出さないこと**

- タイトルを最低6案考えて3案の候補に絞る
- サムネイルを最低6案考えて3案の候補に絞る
- 冒頭30秒を徹底的に作り込む

# なぜこの基準なのか

- YouTube はタイトルとサムネイルを3つまで AB テストできる
- YouTube では冒頭30秒でのツカミと定着が最も重要

# 制作ファネルとの関係

このディレクトリは、制作ファネル (`AGENTS.md` の「制作ファネル」) の Ideation から Prototyping までの置き場である。上の 3 つの条件は、次の段階の通過条件にあたる。

- タイトルとサムネイルを 6 案以上から 3 案へ: Packaging の通過条件
- 冒頭 30 秒の作り込み: Prototyping の通過条件 (題の 3 案は、冒頭ができてから見直して確定する)

この 2 段階を通った企画だけが、`projects/YYYY/MM/DD/<slug>/` へ移って Production に進む。棄却、保留、差し戻しは正常な成果で、Reject の企画もディレクトリと `status.md` を消さずに残す。

## backlog.md

Ideation で出した企画は、`backlog.md` に 1 企画 1 行で足す。Selection の判断も同じ行に書き足す。

```
- 2026-12-14 東京の建物を全部縦に積み上げたらどうなる？ (思考実験) 見どころ: 雲を突き抜ける塔 / Selection 2026-12-15 Go: 問いだけで見たくなる、PLATEAU++ の体積で答えられる
```

## status.md

Selection で採った企画は、`<slug>/status.md` を作る。役割を終えるとき、手番を終えるとき、段階を移るときに書き直す。

```
# <企画の問い>

- 段階: Exploration
- 判断: Pending (Pending、Go、Hold、Reject、Revise のどれか)
- 理由: 
- 確かめた成果物: research/notes.md、trial/compute.py
- 未解決の課題: 
- 次の役割と作業: リサーチャー、23 区の延べ床面積を PLATEAU++ で合計する

## 履歴

- 2026-12-15 Selection Go: 問いだけで見たくなる、データで答えられる
```
