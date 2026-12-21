# audience: BADM (Bayesian Audience Discovery Model)

BADM は、再生数、高評価、登録を、最終目的ではなく、潜在需要を推定するための観測として扱う。目的は、長編の総再生時間 4,000 時間と登録者 1,000 人の両方に、できるだけ早く届くことである。考え方はお嬢様の構想メモ (BADM) による。

この文書は、いま実装されている第 1 段のモデルを、記号、数式、日本語の説明で書く。第 1 段は、共役分布で日ごとに事後分布を更新し、企画の候補を Thompson sampling で並べる。

- `badm.py`: データの読み込み、配信の状態、事後分布、登録の配り方、再生時間の速報。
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

それぞれの最新の記録を $\mathcal{S}$ (Studio)、$\mathcal{P}$ (公開ページ) と書く。モデルが使う最新の値 $x$ は、値の種類ごとに次のように決める。

```math
x =
\begin{cases}
\max(x_{\mathcal{S}},\ x_{\mathcal{P}}) & \text{累積の件数 (再生、高評価、コメント)} \\
x_{\mathcal{S}} & \text{率と平均 (ctr、stayed\_rate、avg\_view\_s) と、Studio にしか無い値} \\
x \text{ の新しいほう} & \text{チャンネルの登録者数}
\end{cases}
```

- 累積の件数は、どちらの出どころも遅れて増えるので、大きいほうが真の値に近い。累積の件数は、迷惑な再生の取り消しなどの小さな訂正のほかは減らない。
- 率と平均は、公開ページに無い。
- 登録者数は、解除で減ることがあるので、新しいほうを使う。
- 片方の値が無ければ、もう片方を使う。たとえば Studio が「2.1万」と略して再生数を読めなかった回は、公開ページの再生数を使う。
- 最新の時刻 (配信の状態を決める $\mathrm{age}(v)$ の基準) は、2 つの記録の新しいほうである。

## 3. 配信の状態と、数に入れる動画

Shorts の推薦は、公開した Short を誰にも配らないことがある。配られていない Short の 0 回は、人が嫌った証拠ではない。そこで、Short $v$ の状態を次のように決める。

```math
\mathrm{status}(v) =
\begin{cases}
\text{delivered (配信あり)} & n_v \ge 10 \\
\text{undelivered (未配信)} & n_v < 10,\ \mathrm{age}(v) \ge 1\,\mathrm{h} \\
\text{pending (判定待ち)} & n_v < 10,\ \mathrm{age}(v) < 1\,\mathrm{h}
\end{cases}
```

- 未配信と判定待ちの Short は、どちらも、事後分布、平均、流入の分母から外す。
- 数に入れる動画の集合を $\mathcal{D}$ と書く。$\mathcal{D}$ は、最新のスナップショットにある長編の全部と、配信ありの Shorts である。
- 公開の順番の一覧は、Shorts を公開日 (JST) ごとに公開の順に並べ、それぞれの状態を出す。1 日の推薦予算の仮説 (チャンネルごとに 1 日 10 本、各約 1,000 回) を確かめるためである。

## 4. 観測: 件数と分母

Studio の値から、指標ごとに件数 $y_{v,j}$ と分母 $e_{v,j}$ を作る。Studio に出なかった値は、0 として数えない。その指標を、その動画の観測から外す。

### 長編 ($\phi(v) = \mathrm{L}$)

- click: $y = \mathrm{round}(m_v c_v)$、$e = m_v$。インプレッションのうちクリックされた数。$c_v$ が無ければ $y = \min(n_v, m_v)$ とする。$m_v$ が無ければ数えない。
- like: $y = \ell_v$、$e = n_v$。再生 1 回あたりの高評価。
- comment: $y = q_v$、$e = n_v$。
- sub: $y = u_v$、$e = n_v$。
- inflow: $y = z_v$、$e = \sum_{w \in \mathcal{D},\ \mathrm{src}(w) = v} n_w$。長編 $v$ を元にした配信ありの Shorts の再生 1 回あたり、Shorts から $v$ に来た再生。分母が 0 か、$z_v$ が無ければ数えない。

### Shorts ($\phi(v) = \mathrm{S}$)

まず、スワイプされずに見た人の数を $s_v = \mathrm{round}(n_v r_v)$ とする。

- stay: $y = s_v$、$e = n_v$。表示 (再生) のうち、スワイプされずに見られた数。
- like: $y = \ell_v$、$e = s_v$。スワイプされずに見た人 1 人あたりの高評価。
- comment: $y = q_v$、$e = s_v$。
- sub: $y = u_v$、$e = n_v$。再生 1 回あたりの登録。

$r_v$ が無い Short は、stay、like、comment を数えない ($s_v$ が作れないため)。sub は数える。

sub の件数 $u_v$ は、チャンネルの登録者数が分かるときは、下の「登録の配り方」で $\hat u_v$ に置き換える。

$c_v$ と $r_v$ が 0〜1 の外 (たとえば 5.2% を 5.2 と書いた場合) なら、値の名前を出してエラーで止める。

### 登録の配り方

Studio は、動画ごとの登録 $u_v$ を、数時間から数日遅れて付ける。12-21 には、登録者が 14 人に増えたのに、動画ごとの登録は全部 0 だった。この 0 を「登録しなかった」と数えると、伸びた回ほど登録率が低く出る。そこで、速くて正確なチャンネルの登録者数 $N$ を使い、まだどの動画にも付いていない分を配る。

```math
U = \max\left(N - N_0 - \sum_{v} u_v,\ 0\right), \qquad
\hat u_v = u_v + U \frac{n_v\, \hat\lambda_{\phi(v)}}{\sum_{w \in \mathcal{D}} n_w\, \hat\lambda_{\phi(w)}}, \qquad
\hat\lambda_{\phi} = \frac{a_0 + \sum_{v \in \mathcal{D},\ \phi(v) = \phi} \hat u_v}{b_0 + \sum_{v \in \mathcal{D},\ \phi(v) = \phi} n_v}
```

- $N_0$: 動画を見ずに、チャンネルのページから登録した人数。データからは分からないので、お嬢様が知っている人数を `channel.json` に書く。ファイルが無ければ 0 とする。
- $u_v$: Studio が動画 $v$ に付けた登録。表示されなかった動画は 0 とする (全体 $N$ が抑えるので、0 と数えても率は下がらない)。
- $U$: まだどの動画にも付いていない登録。$\sum u_v$ は、最新の記録にある全部の動画にわたる。
- $\hat u_v$: 配ったあとの、動画 $v$ の登録。$\mathcal{D}$ の動画だけに配る。
- $\hat\lambda_{\phi}$: 形式 $\phi$ の登録率。$\hat u$ と $\hat\lambda$ を交互に 100 回計算し直す (ポアソン分布の分割に対する EM 法)。登録が多く付いている形式ほど、残りを多く受け取る。
- 同じ形式の中では、残りは再生数に比例して配る。タグの違いは、Studio が付けた $u_v$ を通してしか効かない。
- $N$ が分からないときは配らず、$u_v$ をそのまま使う。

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

候補の寄与を出すために、次の 3 つの平均を使う。どれも $\mathcal{D}$ の中で、値がある動画だけで取る。

```math
\bar n_{\mathrm{S}} = \frac{1}{|\mathcal{D}_{\mathrm{S}}|} \sum_{v \in \mathcal{D}_{\mathrm{S}}} n_v, \qquad
\bar m_{\mathrm{L}} = \frac{1}{|\mathcal{L}_m|} \sum_{v \in \mathcal{L}_m} m_v, \qquad
\bar t_{\mathrm{L}} = \frac{\sum_{v \in \mathcal{L}_t} n_v \bar t_v}{\sum_{v \in \mathcal{L}_t} n_v}
```

- $\bar n_{\mathrm{S}}$: 配信ありの Short 1 本あたりの平均再生。$\mathcal{D}_{\mathrm{S}}$ は配信ありの Shorts。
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
H_{\mathrm{fast}} = \frac{1}{3600} \sum_{v:\ \phi(v) = \mathrm{L}} n_v\, \bar t_v
```

- $H_{\mathrm{fast}}$: 長編ごとの、再生回数と平均視聴秒の積の和。再生回数は公開ページの新しい値、平均視聴秒は Studio の値を使うことがある。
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

Shorts の候補は、平均の再生 $\bar n_{\mathrm{S}}$ を得ると見る。

```math
\Delta V = \bar n_{\mathrm{S}}, \qquad
\Delta H = \frac{\bar n_{\mathrm{S}}\, \tilde\Lambda\, \bar t_{\mathrm{L}}}{3600}, \qquad
\Delta N = \bar n_{\mathrm{S}}\, \tilde\lambda_{\mathrm{sub}}
```

- Shorts のフィードで見られた時間は、目標の再生時間に数えない。$\Delta H$ に入るのは、Shorts から長編に流れた再生 ($\bar n_{\mathrm{S}} \tilde\Lambda$) が長編で見られる時間だけである。
- $\tilde\Lambda$ はチャンネル全体の流入率で、タグによらない。
- $\tilde\lambda_{\mathrm{sub}}$ は、候補と同じ形式のタグのまとめから引く。長編の候補は長編の登録率、Shorts の候補は Shorts の登録率を使う。

stay、like、comment は、点に入れない。報告で、人の反応として読むために出す。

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

- 推薦が配る量は、モデルの外にある。長編は平均のインプレッション $\bar m_{\mathrm{L}}$、Shorts は平均の再生 $\bar n_{\mathrm{S}}$ を、どの候補にも同じに使う。候補の違いは、率 (クリック、登録、流入) にだけ出る。
- タグは独立の証拠ではない。タグを 2 つ持つ動画は、2 つのタグのまとめの両方に入る。ただし、1 回の抽選では候補ごとに 1 つのタグしか使わないので、同じ動画を 1 回の点で二度数えることはない。
- 動画の間の違いは、タグのまとめ方でしか表していない。同じ形式で同じタグの動画は、同じ率を持つと見なす。
- Studio の登録 (`subs_gained`) は、その動画で登録した人の数と見なす。
- 動画を見ずに登録した人は、`channel.json` に書いた $N_0$ 人だけと見なす。書いていない人がいると、その分は動画に配られ、登録率が高く出る。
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

- `videos.json`: 動画の一覧。
  - 項目は `id`、`format` (`long` か `short`)、`published_at` (ISO 8601、時差つき)、`duration_s`、`tags`、`title`。
  - Shorts には、元の長編の `source_long` も書く。
- `snapshots/<YYYY-MM-DDTHHMM>.json`: Studio を読んだ 1 回分。
  - 形は `{taken_at, channel: {subscribers, watch_hours_12m}, videos: {id: {...}}}`。
  - 値はどれも公開からの累積である。
  - 長編の値: `views`、`impressions`、`ctr`、`avg_view_s`、`likes`、`comments`、`subs_gained`、`from_shorts`。
  - Shorts の値: `views`、`stayed_rate`、`avg_view_s`、`likes`、`comments`、`subs_gained`。
  - Studio に出なかった値は書かない。0 と書くと、0 件の観測として数えてしまう。
  - `ctr` と `stayed_rate` は 0〜1 の割合で書く (5.2% は 0.052)。
- `candidates.json`: 企画の候補。項目は `slug`、`format`、`tags`。
- `channel.json` (無くてもよい): `{"direct_subscribers": N0}`。動画を見ずに登録した人数 $N_0$。お嬢様が知っている人数を書く。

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

1. Studio が見られるエージェントが、上の形で `snapshots/` に 1 ファイルを足す (6 時間おき)。
   - 公開ページの速報は、`python3 -m audience.public` が `public/` に 30 分おきに足す (母艦の abeat の `geo-video-badm-public`)。
2. 新しく公開した動画を `videos.json` に、新しい企画を `candidates.json` に足す。
3. 報告を書き出す。

```
cd packages/pipeline
python3 -m audience.badm --data ../../tmp/.cache/badm --out ../../tmp/.cache/badm/report-$(date +%Y%m%d).md
```

`--seed` を渡すと抽選を再現できる。`--draws` で抽選の回数 $K$ を変えられる。
