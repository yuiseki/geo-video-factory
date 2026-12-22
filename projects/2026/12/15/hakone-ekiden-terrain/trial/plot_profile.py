"""Draw the outbound (legs 1-5) elevation profile with relay boundaries.

データ: REPO/tmp/.cache/hakone-ekiden-terrain/profile.parquet (profile.py)
出力: <このプロジェクト>/research/profile_outbound.png (確認用の下絵。本編の画ではない)
使い方: systemd-run --user --scope -q -p MemoryMax=3G -p MemorySwapMax=0 -p CPUQuota=100% -- \
        uv run --no-project --with numpy --with pyarrow --with matplotlib python -I plot_profile.py
"""
from pathlib import Path
import numpy as np, pyarrow.parquet as pq, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = Path(__file__).resolve().parent
t = pq.read_table(next(p for p in HERE.parents if (p / 'AGENTS.md').exists()) / 'tmp/.cache/hakone-ekiden-terrain/profile.parquet').to_pydict()
s = np.array(t['cum_m']) / 1000; z = np.array(t['z'])
fig, ax = plt.subplots(figsize=(12, 4), dpi=120)
ax.fill_between(s, 0, z, color='#8fb3d9'); ax.plot(s, z, color='#1f4e79', lw=1)
for b, name in zip([21.74, 44.84, 66.36, 87.35], ['Tsurumi', 'Totsuka', 'Hiratsuka', 'Odawara']):
    ax.axvline(b, color='gray', ls=':'); ax.text(b, 900, name, ha='center', fontsize=8)
i = int(np.argmax(z)); ax.annotate(f'{z[i]:.0f} m', (s[i], z[i]), (s[i] - 15, z[i] - 50), arrowprops=dict(arrowstyle='->'))
ax.set_xlim(0, s[-1]); ax.set_ylim(0, 950); ax.set_xlabel('km from Otemachi (OSM roads)'); ax.set_ylabel('m (GSI DEM5A/10B)')
ax.set_title('Hakone Ekiden outbound course elevation (legs 1-5)')
fig.tight_layout(); fig.savefig(HERE.parent / 'research/profile_outbound.png')
