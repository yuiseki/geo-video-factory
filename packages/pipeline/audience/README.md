# audience: BADM (Bayesian Audience Discovery Model)

**Studio 観測担当は、収集前に [観測手順書](STUDIO_OBSERVER.md) を確認してください。**

BADM は、再生数、高評価、登録を、最終目的ではなく、潜在需要を推定するための観測として扱う。目的は、長編の総再生時間 4,000 時間と登録者 1,000 人の両方に、できるだけ早く届くことである。考え方はお嬢様の構想メモ (BADM) による。

この文書は、いま実装されている第 1 段のモデルを、記号、数式、日本語の説明で書く。第 1 段は、共役分布で日ごとに事後分布を更新し、企画の候補を Thompson sampling で並べる。

- `store.py`: データの読み込みと値の検査。
- `observe.py`: 観測の予定 (Studio でいま読む動画、公開ページを読む間隔)。
- `badm.py`: 配信の状態、事後分布、動画ごとの登録と帰属不明の差分、再生時間の速報。
- `sources.py`: Studio と公開ページの 2 つの出どころを、値ごとに合わせる。
- `public.py`: 公開ページから再生数、高評価、コメント、登録者数を取り、速報として書く。
- `thompson.py`: 目標までのペース、候補の点、Thompson sampling。
- `conjugate.py`: ベータ分布とガンマ分布、事前分布。
- `report.py`: 日次の報告 (Markdown)。

## 1. 記号

### 動画と形式

- $v$: 1 本の動画。
- $\phi(v) \in \lbrace \mathrm{L}, \mathrm{S} \rbrace$: 動画 $v$ の形式。$\mathrm{L}$ は長編、$\mathrm{S}$ は Shorts。
- $T(v)$: 動画 $v$ に付けたタグの集合 (`tags`)。
- $\mathrm{src}(v)$: Short $v$ の元になった長編 (`source_long`)。
- $\mathrm{age}(v)$: 最新のスナップショットの時刻から、動画 $v$ の公開時刻を引いた経過時間。

### Studio から読む値 (公開からの累積)

- $n_v$: 再生 (`views`)。
- $m_v$: インプレッション (`impressions`、長編だけ)。
- $c_v$: クリック率 (`ctr`、長編だけ、0〜1)。
- $r_v$: スワイプされずに見られた割合 (`stayed_rate`、Shorts だけ、0〜1)。
- $\ell_v$: 高評価 (`likes`)。
- $q_v$: コメント (`comments`)。
- $u_v$: 動画 $v$ から生まれた登録 (`subs_gained`)。
- $z_v$: Shorts のフィードから長編 $v$ に来た再生 (`from_shorts`、長編だけ)。
- $\bar t_v$: 1 回あたりの平均視聴秒 (`avg_view_s`)。

### チャンネルと目標

- $H$: 直近 12 か月の長編の総再生時間 (`watch_hours_12m`、時間)。
- $N$: 登録者数 (`subscribers`)。
- $G_H = 4000$: 再生時間の目標 (時間)。
- $G_N = 1000$: 登録者の目標 (人)。

### 指標

- $j$: 指標。`click`、`stay`、`like`、`comment`、`sub`、`inflow` のどれか。
- $y_{v,j}$: 動画 $v$ の指標 $j$ の件数 (分子)。
- $e_{v,j}$: 動画 $v$ の指標 $j$ の分母 (試行の数、または露出の量)。
- $\theta_j$: 割合の指標 (`click`、`stay`) の真の値。
- $\lambda_j$: 稀な反応の指標 (`like`、`comment`、`sub`、`inflow`) の、分母 1 あたりの真の発生率。

## 2. 2 つの出どころと、最新の値

同じ数字を、2 つの出どころから読む。

- Studio (`snapshots/`): 全部の値がある。ただし、集めるのに 1 回 10 分以上かかり、Studio の画面をアップロードと取り合う。
- 公開ページ (`public/`): 再生数、高評価、コメント、チャンネルの登録者数だけがある。誰でも 1 分ほどで読める。ファイルには `"source": "public"` と書き、Studio の記録と混ぜない。

どちらも、毎回すべての動画を読むわけではない。Studio は観測の時点が来た動画だけを読み、公開ページは古い動画を読む間隔を空ける。1 つのファイルには、その時刻に実際に読んだ値だけがある。

出どころごとに、すべての記録から、値ごとに最新の実測を集める (`sources.latest_state`)。記録を古い順に $r_1, \dots, r_n$、動画 $v$ の値 $k$ を持つ記録の番号の集まりを $I_{v,k}$ と書くと、

```math
x_{v,k} = r_{\max I_{v,k}}[v][k]
```

である。チャンネルの値 (登録者数、総再生時間) も同じように集める。こうして集めたものを $\mathcal{S}$ (Studio)、$\mathcal{P}$ (公開ページ) と書く。公開順などに使う速報値 $x$ は、値の種類ごとに次のように決める。

```math
x =
\begin{cases}
\max(x_{\mathcal{S}},\ x_{\mathcal{P}}) & \text{累積の件数 (再生、高評価、コメント)} \\
x_{\mathcal{S}} & \text{率と平均 (ctr、stayed\_rate、avg\_view\_s) と、Studio にしか無い値} \\
x \text{ の新しいほう} & \text{チャンネルの登録者数}
\end{cases}
```

- 累積の件数は、どちらの出どころも遅れて増えるので、大きいほうを速報に使う。訂正の反映が遅れる場合がある。累積の件数は、迷惑な再生の取り消しなどの小さな訂正のほかは減らない。
- 率と平均は、公開ページに無い。
- 登録者数は、解除で減ることがあるので、新しいほうを使う。
- 片方の値が無ければ、もう片方を使う。たとえば Studio が「2.1万」と略して再生数を読めなかった回は、公開ページの再生数を使う。
- 最新の時刻 (配信の状態を決める $\mathrm{age}(v)$ の基準) は、2 つの記録の新しいほうである。

## 3. 観測時刻と比較対象

速報の件数は経過時間別の比較や事後分布には使わない。共役更新は最新 Studio にある長編と100再生以上の Shorts を対象とする。公開順の表示では100回未満を公開1時間未満とそれ以降に分ける。既存 API の delivered と undelivered は再生数の便宜的な区分で、推薦の有無は観測できない。

### windows.py と分析用 JSON

- Studio と公開ページを別々に処理する。日付と投稿順は JST の公開時刻から決め、観測がない動画にも順番を割り当てる。同時刻は ID 順。登録漏れがあれば順番もずれる。
- 1、6、24、48時間の各時点に達した動画について、前後15分の最寄りの再生数付き記録を採用する。同距離なら早い方。観測時刻にはファイルの taken_at を使い、各動画の実際の取得時刻とは差があり得る。窓が閉じるまではより近い観測で更新される。
- rows の windows にキーがなければ時点未到達、null は経過済みで欠測。age_min は実際に採用した経過分。groups の due は経過済み本数、n は観測本数。latest は動画ごとの最終記録で経過時間が混在する。低再生もゼロも残す。
- 全体、公開日、投稿順1〜10と11以降、本編、タグ、実験区分ごとに集計。視聴選択率は動画の単純平均。再生数、フィード表示、平均視聴秒数は動画間中央値。最多再生の1本を外した平均と、合計再生が最大の本編系列を外した平均も出す。系列比較は source_long のある動画のみ。各指標の分母が異なるので件数も確認する。
- initial は1時間で100再生以上の割合。expansion は1時間で100〜2,999回かつ48時間も観測できた動画のうち48時間で3,000回以上の割合。at_least_3000 は各時点単独での到達割合。いずれも実験用の仮定。成功 k 本、対象 n 本のとき Beta(1+k,1+n−k) の平均と両側90%信用区間を出す。n=0 なら推定せず null。同じ本編や公開日に由来する相関、欠測の偏りを補正していない。
- paired は両時点を観測できた動画の増分。訂正による負値も残す。early_expanded と early_other は、expansion 対象の48時間の結果別に、1時間時点の特徴を比較する。事後的な関連であり因果効果ではない。

## 4. 観測: 件数と分母

Studio の値から、指標ごとに件数 $y_{v,j}$ と分母 $e_{v,j}$ を作る。Studio に出なかった値は、0 として数えない。その指標を、その動画の観測から外す。

### 長編 ($\phi(v) = \mathrm{L}$)

- click: $y = \mathrm{round}(m_v c_v)$、$e = m_v$。インプレッションのうちクリックされた数。CTR と表示回数が揃う場合だけ扱う。
- like: $y = \ell_v$、$e = n_v$。再生 1 回あたりの高評価。
- comment: $y = q_v$、$e = n_v$。
- sub: $y = u_v$、$e = n_v$。
- inflow: $y = z_v$、$e = \sum_{w:\ \mathrm{src}(w) = v} n_w$。長編 $v$ を元にした全 Shorts の再生 1 回あたり、Shorts から $v$ に来た再生。分母が 0 か、$z_v$ が無ければ数えない。

### Shorts ($\phi(v) = \mathrm{S}$)

- stay は shown_in_feed が正のときだけ、表示数×stayed_rate を丸めて選択件数を近似する。両指標の対象範囲の一致を仮定しており、厳密な二項試行数は未確認。率単独でも動画平均には含める。
- like と comment の分母は engaged_views（EV）の実測値のみ。EV が欠測または0なら算出しない。likes_per_ev は対になった値の合計同士を割る。
- sub は再生あたりの登録。共役更新では観測者の違いを考慮して動画別登録の過去最大を使う。訂正で過大になる可能性がある。一度も観測していない動画にはゼロを補わない。経過時間別の subs_per_view はその時点で観測した組だけを合算する。
- チャンネル登録者数から動画別最大値の合計を引いた非負の差分には未帰属・集計遅延・解除の影響があり得る。個別動画に配分しない。

## 5. 率のモデルと事後分布

### 割合の指標: ベータ・二項

```math
y \mid \theta \sim \mathrm{Binomial}(e, \theta), \qquad \theta \sim \mathrm{Beta}(\alpha_0, \beta_0)
```

```math
\theta \mid y \sim \mathrm{Beta}(\alpha_0 + y,\ \beta_0 + e - y)
```

$e$ 回の試行のうち $y$ 回が成功したとき、成功の割合 $\theta$ の事後分布はベータ分布のままである。成功を $\alpha$ に、失敗を $\beta$ に足すだけで求まる。$0 \le y \le e$ でなければエラーにする。

### 稀な反応の指標: ガンマ・ポアソン

```math
y \mid \lambda \sim \mathrm{Poisson}(\lambda e), \qquad \lambda \sim \mathrm{Gamma}(a_0, b_0)
```

```math
\lambda \mid y \sim \mathrm{Gamma}(a_0 + y,\ b_0 + e)
```

分母 $e$ に比例して、稀な反応が起きると見る。$a$ は形、$b$ は rate (尺度の逆数) である。件数を $a$ に、分母を $b$ に足すだけで求まる。

### 事前分布

どれも弱い事前分布である。少しの観測で上書きされる。

- click: $\mathrm{Beta}(1, 49)$。平均 2%。インプレッション 50 回分の重み。
- stay: $\mathrm{Beta}(1, 1)$。0〜1 の一様分布。
- like: $\mathrm{Gamma}(1, 200)$。平均 0.5%。分母 200 回分の重み。
- comment: $\mathrm{Gamma}(1, 1000)$。平均 0.1%。
- sub: $\mathrm{Gamma}(1, 1000)$。平均 0.1%。
- inflow: $\mathrm{Gamma}(1, 1000)$。平均 0.1%。

### 報告に出す要約

- 平均: ベータは $\alpha / (\alpha + \beta)$、ガンマは $a / b$。
- 90% 区間: 分布の 5% 点から 95% 点まで。

### 累積値で更新してよい理由

スナップショットの値は公開からの累積である。日ごとの差分を $\Delta y_t$、$\Delta e_t$ とすると、次が成り立つ。

```math
y = \sum_t \Delta y_t, \qquad e = \sum_t \Delta e_t
```

共役分布の更新は足し算なので、事前分布に最新の累積値を 1 度足すことと、差分を毎日足すことは同じになる。同じ再生を二度数えない。Studio で値が訂正されたら、新しい累積値に置き換わるだけである。差分は `increments()` で見られる。訂正で減った値は、負の差分になる。

## 6. まとめ方: 動画、タグ、形式

事後分布を 3 つの単位で作る。どれも、まとめる動画の件数と分母を足してから、事前分布に足す。

```math
Y_{\mathcal{G},j} = \sum_{v \in \mathcal{G}} y_{v,j}, \qquad
E_{\mathcal{G},j} = \sum_{v \in \mathcal{G}} e_{v,j}
```

- 動画ごと: $\mathcal{G} = \lbrace v \rbrace$。
- タグごと: $\mathcal{G}_{\phi,\tau}$ は、$\mathcal{D}$ のうち、形式が $\phi$ で、タグ $\tau$ を持つ動画の全部。長編と Shorts は別にまとめる。
- 形式ごと: $\mathcal{G}_{\phi}$ は、$\mathcal{D}$ のうち、形式が $\phi$ の動画の全部。
- チャンネル全体の流入率: inflow を数えた長編の全部にわたって足す。

```math
\Lambda \sim \mathrm{Gamma}\left(a_0 + \sum_v z_v,\ b_0 + \sum_v e_{v,\mathrm{inflow}}\right)
```

タグごとの事後分布は、階層モデルの代わりである。1 本の反応が、同じタグを持つ次の企画に効く。

## 7. チャンネルの平均値

次の3つの平均を集計する。Shorts の累積平均は参考値。どれも $\mathcal{D}$ の中で、値がある動画だけで取る。

```math
\bar n_{\mathrm{S}} = \frac{1}{|\mathcal{D}_{\mathrm{S}}|} \sum_{v \in \mathcal{D}_{\mathrm{S}}} n_v, \qquad
\bar m_{\mathrm{L}} = \frac{1}{|\mathcal{L}_m|} \sum_{v \in \mathcal{L}_m} m_v, \qquad
\bar t_{\mathrm{L}} = \frac{\sum_{v \in \mathcal{L}_t} n_v \bar t_v}{\sum_{v \in \mathcal{L}_t} n_v}
```

- $\bar n_{\mathrm{S}}$: 100回以上の Short 1 本あたりの平均再生。$\mathcal{D}_{\mathrm{S}}$ は100回以上の Shorts。
- $\bar m_{\mathrm{L}}$: 長編 1 本あたりの平均インプレッション。$\mathcal{L}_m$ は $m_v$ がある長編。
- $\bar t_{\mathrm{L}}$: 長編 1 回あたりの平均視聴秒。再生で重みを付ける。$\mathcal{L}_t$ は $\bar t_v$ がある長編。
- 値のある動画が 1 本も無ければ、$\bar n_{\mathrm{S}} = 1000$、$\bar m_{\mathrm{L}} = 2000$、$\bar t_{\mathrm{L}} = 420$ 秒を使う。

## 8. 目標までのペース

期限を $D$ 日とする。

```math
R_H = \max(G_H - H,\ 0), \qquad R_N = \max(G_N - N,\ 0), \qquad
V = \frac{3600\, R_H}{\bar t_{\mathrm{L}}}
```

- $R_H$: 残りの再生時間 (時間)。
- $R_N$: 残りの登録者 (人)。
- $V$: 残りの再生時間を、長編 1 回あたりの平均視聴時間で割った、要る長編の再生回数。
- $H$ は、Studio の直近 12 か月の総再生時間 $H_{\mathcal{S}}$ と、長編ごとの速報 $H_{\mathrm{fast}}$ の大きいほうを使う。$H_{\mathcal{S}}$ は数日遅れる (12-21 の記録で、データの日付は 12-16 だった)。

```math
H = \max\left(H_{\mathcal{S}},\ H_{\mathrm{fast}}\right), \qquad
H_{\mathrm{fast}} = \sum_{v:\ \phi(v) = \mathrm{L}} h_v, \qquad
h_v = \begin{cases} w_v & \text{Studio が } w_v \text{ を出した} \\ n_v\, \bar t_v / 3600 & \text{それ以外} \end{cases}
```

- $H_{\mathrm{fast}}$: 長編ごとの再生時間の和。Studio がその長編の総再生時間 $w_v$ (`watch_hours`) を出していればそれを使い、無ければ再生回数 $n_v$ と平均視聴秒 $\bar t_v$ の積で代える。値は Studio の最新の実測である。
- 目標の重み (次の節) も、この $H$ で計算する。
- 1 日に要る量: 長編の再生 $V / D$、再生時間 $R_H / D$、登録者 $R_N / D$。報告では $D = 30, 180, 365$ を出す。

## 9. 候補の点: 目標への寄与

### 重み

2 つの目標は、遅いほうが届いたときに届く。そこで、残っている割合が大きい目標を重くする。

```math
f_H = \frac{R_H}{G_H}, \qquad f_N = \frac{R_N}{G_N}, \qquad
w_H = \frac{f_H}{f_H + f_N}, \qquad w_N = \frac{f_N}{f_H + f_N}
```

- $f_H$、$f_N$: それぞれの目標の、残っている割合 (0〜1)。
- $w_H$、$w_N$: 重み。足して 1 になる。両方の目標に届いていれば、どちらも 0 にする。

### 点

企画 1 本が増やす再生時間を $\Delta H$ (時間)、登録者を $\Delta N$ (人) とする。点 $S$ は、それぞれを目標に対する割合に直し、重みを付けて足したものである。

```math
S = w_H \frac{\Delta H}{G_H} + w_N \frac{\Delta N}{G_N}
```

たとえば再生時間が目標の 10%、登録者が 90% まで来ているとき、$f_H = 0.9$、$f_N = 0.1$ なので、$w_H = 0.9$、$w_N = 0.1$ になる。再生時間の 1% (40 時間) の前進は $0.9 \times 0.01 = 0.009$、登録者の 1% (10 人) の前進は $0.1 \times 0.01 = 0.001$ と数える。

### 企画 1 本の寄与

ある抽選で引いた率に波線を付ける ($\tilde\theta$、$\tilde\lambda$、$\tilde\Lambda$)。引き方は次の節に書く。

長編の候補は、平均のインプレッションにクリック率を掛けた再生 $\Delta V$ を得ると見る。

```math
\Delta V = \bar m_{\mathrm{L}}\, \tilde\theta_{\mathrm{click}}, \qquad
\Delta H = \frac{\Delta V\, \bar t_{\mathrm{L}}}{3600}, \qquad
\Delta N = \Delta V\, \tilde\lambda_{\mathrm{sub}}
```

Shorts の候補には Studio で48時間時点を観測できた動画の再生数を使う。各抽選で各動画に独立な指数分布 Exp(1) の重みを与え、全候補で共有する。候補とタグを1つ以上共有するなら重みに (1 + 3/N)、それ以外なら 3/N を掛け、再生数の加重平均を取る。N は全観測動画数。全体3本分を加える設定は暫定で、未検証の平滑化である。N=0 では従来の初期値1,000回を仮置きする。

予測再生数にタグ別登録率を掛けて登録への寄与を、全体の流入率と長編平均秒数を掛けて3600で割り長編時間への寄与を求める。登録率と流入率は累積モデルを流用する。長編の予測と短編の予測は時間軸が異なるため、異なる形式を混ぜた順位は参考値。

## 10. Thompson sampling

$K$ 回 (既定 2,000 回) 抽選する。1 回の抽選を、事後分布から引いた 1 つの「世界」と見る。

### 1 回の抽選で引くもの

- $\tilde\Lambda$ を 1 度だけ引く。
- 候補の形式 $\phi$ とタグの集合 $T$ の組ごとに、使うタグ $\tau \in T$ を 1 つ、一様に選ぶ。同じ形式で同じタグの集合を持つ候補は、同じ $\tau$ を使う。タグが無い候補は、形式の全体を使う。
- 形式、タグ、指標の組 $(\phi, \tau, j)$ ごとに、率を 1 度だけ引く。どの分布から引くかは、次の規則で決める ($\tilde\lambda$ も同じ)。

```math
\tilde\theta_{\phi,\tau,j} \sim
\begin{cases}
p(\theta_j \mid \mathcal{G}_{\phi,\tau}) & \text{タグ } \tau \text{ に観測がある} \\
p(\theta_j \mid \mathcal{G}_{\phi}) & \text{タグ } \tau \text{ に観測が無く、形式 } \phi \text{ にはある} \\
p(\theta_j) & \text{どちらにも無い (事前分布)}
\end{cases}
```

### この引き方の理由

1 つ目の理由: 同じ世界で比べるためである。同じ形式とタグの候補は、同じ抽選で必ず同じ点になる。点に違いが出るのは、本当に違う候補だけになる。

2 つ目の理由: タグの数でばらつきを縮めないためである。タグを 1 つ選んでから引くので、タグが複数の候補の率は、タグごとの事後分布の混合分布に従う。

```math
\tilde\theta \sim \frac{1}{|T|} \sum_{\tau \in T} p(\theta \mid \mathcal{G}_{\phi,\tau})
```

タグごとに引いた率の平均を取ると、ばらつきがおよそ $1/|T|$ に縮む。そうすると、タグの多い候補が探索されにくくなる。混合分布なら、そうならない。

3 つ目の理由: 試していないタグをひいきしないためである。観測の無いタグは、広い事前分布ではなく、同じ形式の全体を借りる。事前分布を使うと、分からないタグほど点が大きく出ることがある。

### 最良になる確率と、平均の点

抽選 $k$ での候補 $c$ の点を $S_{k,c}$ とし、抽選 $k$ で点が最大の候補の集合を $B_k$ とする。

```math
\hat P(c) = \frac{1}{K} \sum_{k=1}^{K} \frac{\mathbf{1}[c \in B_k]}{|B_k|}, \qquad
\bar S_c = \frac{1}{K} \sum_{k=1}^{K} S_{k,c}
```

- $\hat P(c)$: 候補 $c$ が最良になる確率。同点のときは、同点の候補で等分する。
- $\bar S_c$: 候補 $c$ の点の平均。報告では $10^6$ 倍 (百万分率) で出す。
- 候補は $\hat P(c)$ の大きい順に並べ、同じなら $\bar S_c$ の大きい順に並べる。

## 11. このモデルが置いている仮定

- タグは独立の証拠ではない。タグを 2 つ持つ動画は、2 つのタグのまとめの両方に入る。ただし、1 回の抽選では候補ごとに 1 つのタグしか使わないので、同じ動画を 1 回の点で二度数えることはない。
- 動画の間の違いは、タグのまとめ方でしか表していない。同じ形式で同じタグの動画は、同じ率を持つと見なす。
- Studio の登録 (`subs_gained`) の最大の値は、その動画で登録した人の数と見なす。
- 率は時間で変わらないと見なす。古い観測も新しい観測も、同じ重さで足す。

## 12. まだ入っていないもの

- 推薦の露出を負の二項分布で表すモデル。未配信の確率 $Z$ の推定。
- 動画ごとのばらつきを持つ階層モデル (いまはタグのまとめで代える)。
- 題、サムネ、尺の効果。
- 視聴時間の分布。いまは長編の加重平均 $\bar t_{\mathrm{L}}$ を使っている。

## 13. データの置き場と形

リポジトリは公開なので、Studio の数字は git に入れない。置き場は `tmp/.cache/badm/` (無視される) とする。

- `public/<YYYY-MM-DDTHHMM>.json`: 公開ページを読んだ 1 回分。`python3 -m audience.public --data <置き場>` が書く。
  - 形は `{source: "public", taken_at, channel: {subscribers}, videos: {id: {views, likes, comments}}}`。
  - `source` が `"public"` でないファイルがあると、読み込みをエラーで止める。
  - 公開ページに出なかった値は書かない。
  - 1 回に読むのは、間隔が来た動画だけである。間隔は公開からの時間で決まる。3 時間まで 5 分、24 時間まで 15 分、72 時間まで 30 分、7 日まで 1 時間、28 日まで 6 時間、その後は 1 日。`--all` を付けると全部を読む。

- `videos.json`: 動画の一覧。
  - 項目は `id`、`format` (`long` か `short`)、`published_at` (ISO 8601、時差つき)、`duration_s`、`tags`、`title`。
  - Shorts には、元の長編の `source_long` も書く。
- `snapshots/<YYYY-MM-DDTHHMM>.json`: Studio を読んだ 1 回分。
  - 形は `{taken_at, observer, channel: {subscribers, watch_hours_12m}, videos: {id: {...}}}`。
  - `observer` は、Studio を誰がどの状態で読んだか。たとえば `{"account": "editor", "acting_as": "geo-video-factory"}`。動画ごとの登録は観測者によって違うので、必ず書く。
  - 値はどれも公開からの累積である。
  - 1 回に書くのは、その時刻に実際に読んだ動画だけである。前の値を写さない。
  - 長編の値: `views`、`watch_hours`、`impressions`、`ctr`、`avg_view_s`、`likes`、`comments`、`subs_gained`、`from_shorts`。
  - Shorts の値: `shown_in_feed`、`engaged_views`、`views`、`stayed_rate`、`avg_view_s`、`completion_rate` (最後まで見た割合。記録だけで、モデルはまだ使わない)、`likes`、`comments`、`subs_gained`。
  - Studio に出なかった値は書かない。0 と書くと、0 件の観測として数えてしまう。
  - `ctr`、`stayed_rate`、`completion_rate` は 0〜1 の割合で書く (5.2% は 0.052)。
- `candidates.json`: 企画の候補。項目は `slug`、`format`、`tags`。

- 任意の features.json は動画 ID をキーとする辞書。例は {"video-id":{"arm":"人","history_hook":true,"terrain_opening":false}}。未判定はキーを省く。公開前に決めた実験群と観測後の分類を混同しない。タグと独立に集計し、抽選には使わない。既存の収集処理はこれらの属性を自動判定しない。

## 14. タグ

構想メモの分類に、`visual3d` を足して使う。

- `transport` (鉄道、交通)
- `city` (都市、建築)
- `history` (歴史、文化)
- `nature` (自然地理)
- `anomaly` (異常、矛盾)
- `human` (人間による地理の制約の克服)
- `myth` (常識を覆す事実)
- `thought` (思考実験)
- `quantitative` (定量的な発見)
- `visual3d` (3D の仕掛け)

## 15. 毎日の流れ

1. Studio 観測担当は観測手順書に従い、各動画の公開後1・6・24・48時間と、Shorts の公開後3時間を優先して `snapshots/` に記録する。
   - 公開ページの速報は、`python3 -m audience.public` が `public/` に 5 分おきに足す (母艦の abeat の `geo-video-badm-public`)。
   - 長編は、必須の時点のほかに毎日 1 回読む。いま読む動画は `python3 -m audience.observe --data <置き場>` が出す。
2. 新しく公開した動画を `videos.json` に、新しい企画を `candidates.json` に足す。
3. 報告を書き出す。

```
cd packages/pipeline
D=../../tmp/.cache/badm
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- python3 -m audience.badm --data "$D" --out "$D/report-$(date +%Y%m%d).md" --analysis-out "$D/analysis.json" --seed 0
```

`--seed` を渡すと抽選を再現できる。`--draws` で抽選の回数 $K$ を変えられる。

6時間おきの Studio 記録だけでは各窓が欠けやすい。実験対象は公開時刻に合わせて追加観測する。公開ページは表示数や EV の欠測を補えない。既定シードは0。入力とコードを固定して再計算する。

過去時点の再集計には `--as-of 2026-12-21T18:40:00+09:00` を指定する。両系列の将来の記録と未公開動画を除く。タグ、実験区分、候補は現在のファイルを使用するため、過去の企画判断の再現にはメタデータも別途固定する。
