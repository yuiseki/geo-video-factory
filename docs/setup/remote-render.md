# 重い描画を別の機械 (macOS) で実行する

母艦は CPU に上限を掛けて使うので、重い書き出しは ssh で入れる macOS の機械に任せられる。
接続先などの機械固有の値は、環境変数で渡し、リポジトリには書かない。

## 前提

- 描画機に ssh の BatchMode で入れること。
- 描画機に Homebrew の `python3.12`、`ffmpeg`、`fribidi` があること。
- 母艦に Noto CJK (`/usr/share/fonts/opentype/noto/`) があること。

## 準備 (最初の 1 回と、要件を変えたとき)

```bash
GEO_RENDER_HOST=<user@host> scripts/remote_render_setup.sh
```

描画機に venv を作り、`scripts/remote_render_requirements.txt` のパッケージ、
母艦と同じ Noto CJK のファイル、`scripts/remote_font_redirect.py` を入れる。
`GEO_RENDER_PYTHON` で venv を作る Python を変えられる。

## 使い方

```bash
GEO_RENDER_HOST=<user@host> scripts/remote_render.sh <project-path> \
  [--cache <tmp/.cache の下の名前>]... [--extra <リポジトリ相対パス>]... -- <コマンド...>

GEO_RENDER_HOST=<user@host> scripts/remote_render.sh projects/2026/12/15/joya-no-kane \
  --cache joya-no-kane -- python3 projects/2026/12/15/joya-no-kane/body/ch03/render.py
```

1. `AGENTS.md`、`packages/pipeline/`、`scripts/`、プロジェクトのフォルダ、指定した
   `tmp/.cache/<名前>/` と `--extra` を、描画機の写しの同じ相対パスへ送る。
2. 写しのルートでコマンドを実行する。`python3` は venv の Python になる。
3. プロジェクトの下の `candidates/` をすべて持ち帰る (母艦側が新しいファイルは上書きしない)。
4. コマンドの終了コードを返す。送受信の失敗は 0 以外になる。

| 環境変数 | 意味 | 既定 |
| :--- | :--- | :--- |
| `GEO_RENDER_HOST` | 接続先 | (必須) |
| `GEO_RENDER_ROOT` | 写しの置き場 (ホームからの相対) | `geo-video-work/render-mirror` |
| `GEO_RENDER_VENV` | venv (ホームからの相対) | `geo-video-work/render-venv` |

## 注意

- 持ち帰るのは `candidates/` だけ。`out/` などに書いた出力は描画機に残る。
- 同じプロジェクトで同時に複数本を流さない。別の実行が描きかけのファイルを持ち帰ると、終了コードが 0 でも mp4 が壊れて見える。章の並列は、1 回の遠隔実行の中のシェルスクリプトで行い、描きかけは `candidates/` の外に書いて、できあがってから移す。プロジェクトの送信は `-u` 付きで、写しの側の新しいファイルを古い写しで上書きしない。
- ほかのプロジェクトの素材 (地球の画像など) を読むスクリプトは、`--extra` で足す。
- 写しは消さずに足していく (`--delete` なし)。母艦で消した `candidates/` のファイルは、
  写しに残っていると次の実行で戻ってくる。要らないものは両方で消す。
- 音声合成 (VOICEVOX) は母艦で行い、できた音声をプロジェクトのフォルダごと送る。
- 母艦の側でコマンドを中断しても、描画機の側の処理は続くことがある。
- DuckDB の `INSTALL spatial` は、描画機のホームの `.duckdb/` に拡張を保存する。
- `/usr/share/zoneinfo` は描画機の版が使われる。
- 描画機の `ffmpeg` に `drawtext` があるとは限らない。文字は Pillow で描く。
