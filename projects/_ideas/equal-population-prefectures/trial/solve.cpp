// 47 に割る。となり合う 2 県を合わせて、つながりの木を切って割り直す (焼きなまし)。決まりは 00_rules.md の方法 2 と 3
// 使い方: solve 入力 出力 県の数 許すずれ 目的(moment|border) 種 回数 [始めの割り方]
#include <bits/stdc++.h>
using namespace std;
int n, m, K; double tol, Q; bool border;
vector<double> w, x, y; struct E { int a, b; double km; }; vector<E> es; vector<vector<pair<int, double>>> adj;
mt19937_64 rg; double U() { return uniform_real_distribution<double>(0, 1)(rg); }
vector<int> D;
// 1 県の費用。moment: 人口 x 距離の 2 乗 (人あたりの km2)、border: 県の外側の線の半分 (km)
double cost(const vector<int>& v, int d) {
  double s = 0, sx = 0, sy = 0, s2 = 0, b = 0;
  for (int i : v) { s += w[i]; sx += w[i] * x[i]; sy += w[i] * y[i]; s2 += w[i] * (x[i] * x[i] + y[i] * y[i]); if (border) for (auto& p : adj[i]) if (D[p.first] != d) b += p.second; }
  double r = fabs(s / Q - 1), pen = r > tol ? 30 * (r - tol) + 1 : 0;
  if (border) return b / 2 / 100 + pen * 3;             // 100 km を 1 とする
  return (s ? (s2 - (sx * sx + sy * sy) / s) / Q / 1000 : 0) + (r > tol ? 400 * (r - tol) + 3 : 0);  // 1,000 km2 を 1 とする
}
int main(int c, char** v) {
  ifstream f(v[1]); K = atoi(v[3]); tol = atof(v[4]); border = string(v[5]) == "border"; rg.seed(atoll(v[6])); long N = atol(v[7]);
  f >> n >> m; w.resize(n); x = y = w; for (int i = 0; i < n; i++) f >> w[i] >> x[i] >> y[i];
  es.resize(m); adj.resize(n); for (auto& e : es) { f >> e.a >> e.b >> e.km; adj[e.a].push_back({e.b, e.km}); adj[e.b].push_back({e.a, e.km}); }
  Q = accumulate(w.begin(), w.end(), 0.0) / K; D.assign(n, 0);
  vector<vector<int>> M(K);
  // 木を作り、いちばん目標に近い辺で a : b に切る
  vector<int> par(n), ord, uf(n); vector<double> sub(n); vector<vector<int>> t(n);
  function<int(int)> fd = [&](int i) { while (uf[i] != i) i = uf[i] = uf[uf[i]]; return i; };
  auto tree = [&](const vector<int>& S) {
    vector<pair<double, pair<int, int>>> l; for (int i : S) { uf[i] = i; t[i].clear(); }
    int d = D[S[0]]; for (int i : S) for (auto& p : adj[i]) if (i < p.first && D[p.first] == d) l.push_back({U(), {i, p.first}});
    sort(l.begin(), l.end()); for (auto& e : l) { int a = fd(e.second.first), b = fd(e.second.second); if (a != b) { uf[a] = b; t[e.second.first].push_back(e.second.second); t[e.second.second].push_back(e.second.first); } }
    ord.clear(); ord.push_back(S[0]); par[S[0]] = -1; for (size_t q = 0; q < ord.size(); q++) for (int j : t[ord[q]]) if (j != par[ord[q]]) { par[j] = ord[q]; ord.push_back(j); }
    for (int i : S) sub[i] = w[i]; for (size_t q = ord.size(); q-- > 1;) sub[par[ord[q]]] += sub[ord[q]];
  };
  auto cut = [&](int r) { vector<int> o{r}; for (size_t q = 0; q < o.size(); q++) for (int j : t[o[q]]) if (j != par[o[q]]) o.push_back(j); return o; };
  if (c > 8) { ifstream g(v[8]); for (int i = 0; i < n; i++) g >> D[i]; }
  else { // 始め: 全体を木で半分ずつに切る
    function<void(vector<int>, int, int)> rec = [&](vector<int> S, int k, int id) {
      for (int i : S) D[i] = id; if (k == 1) return; double T = 0; for (int i : S) T += w[i]; int best = -1, bk = 1; double bd = 1e18;
      vector<int> bs; for (int tr = 0; tr < 30; tr++) { tree(S); for (size_t q = 1; q < ord.size(); q++) { double s = sub[ord[q]] / (T / k); int kk = max(1, min(k - 1, (int)round(s))); double dd = fabs(s - kk) / min(kk, k - kk) + (min(kk, k - kk) < k / 4 ? .02 : 0); if (dd < bd) { bd = dd; best = ord[q]; bk = kk; bs = cut(best); } } }
      vector<char> in(n, 0); for (int i : bs) in[i] = 1; vector<int> R; for (int i : S) if (!in[i]) R.push_back(i);
      for (int i : bs) D[i] = id + k - bk; rec(R, k - bk, id); rec(bs, bk, id + k - bk);
    };
    vector<int> all(n); iota(all.begin(), all.end(), 0); rec(all, K, 0);
  }
  for (int i = 0; i < n; i++) M[D[i]].push_back(i);
  vector<double> C(K); double tot = 0; for (int d = 0; d < K; d++) tot += C[d] = cost(M[d], d);
  double best = tot; vector<int> B = D; double T0 = .8, T1 = .004;
  for (long it = 0; it < N; it++) {
    double T = T0 * pow(T1 / T0, (double)it / N);
    E& e = es[rg() % m]; int a = D[e.a], b = D[e.b]; if (a == b) continue;
    if (U() < .6) { // 1 つの単位を移す
      int u = e.a; if (U() < .5) { u = e.b; swap(a, b); } if (M[a].size() == 1) continue;
      // u を抜いても a が連なるか
      static vector<int> seen; seen.resize(n); static int st = 0; st++; int s0 = -1; for (auto& p : adj[u]) if (D[p.first] == a) { s0 = p.first; break; }
      if (s0 < 0) continue; vector<int> o{s0}; seen[s0] = st; seen[u] = st; for (size_t q = 0; q < o.size(); q++) for (auto& p : adj[o[q]]) if (D[p.first] == a && seen[p.first] != st) { seen[p.first] = st; o.push_back(p.first); }
      if (o.size() + 1 != M[a].size()) continue;
      vector<int> nb = M[b]; nb.push_back(u); D[u] = b; double ca = cost(o, a), cb = cost(nb, b), dl = ca + cb - C[a] - C[b];
      if (dl <= 0 || U() < exp(-dl / T)) { M[a] = o; M[b] = nb; C[a] = ca; C[b] = cb; tot += dl; } else D[u] = a;
    } else { // 2 県を合わせて割り直す
      vector<int> S = M[a]; S.insert(S.end(), M[b].begin(), M[b].end()); for (int i : M[b]) D[i] = a;
      double T2 = 0; for (int i : S) T2 += w[i]; tree(S); vector<pair<double, int>> l; for (size_t q = 1; q < ord.size(); q++) { double s = sub[ord[q]]; l.push_back({max(fabs(s / Q - 1), fabs((T2 - s) / Q - 1)), ord[q]}); }
      sort(l.begin(), l.end()); int cnt = 0; while (cnt < (int)l.size() && l[cnt].first <= tol) cnt++; int r = l[cnt ? rg() % cnt : 0].second;
      vector<int> o = cut(r); for (int i : o) D[i] = b; vector<int> R; for (int i : S) if (D[i] == a) R.push_back(i);
      double ca = cost(R, a), cb = cost(o, b), dl = ca + cb - C[a] - C[b];
      if (dl <= 0 || U() < exp(-dl / T)) { M[a] = R; M[b] = o; C[a] = ca; C[b] = cb; tot += dl; } else { for (int i : M[a]) D[i] = a; for (int i : M[b]) D[i] = b; }
    }
    if (tot < best - 1e-9) { best = tot; B = D; }
  }
  ofstream g(v[2]); vector<double> s(K, 0); for (int i = 0; i < n; i++) { g << B[i] << "\n"; s[B[i]] += w[i]; }
  double mx = 0; int bad = 0; for (double q : s) { mx = max(mx, fabs(q / Q - 1)); bad += fabs(q / Q - 1) > tol; }
  printf("%s seed=%s tol=%s best=%.4f maxdev=%.4f bad=%d\n", v[5], v[6], v[4], best, mx, bad);
}
