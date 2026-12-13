# 3D clips again (credit), then every narrated section that draws maps, panoramas or 3D, then the release encode
cd "$(dirname "$0")/.."
T=trial; S=scenes/sun3d
for pair in 渋谷:渋谷 新橋:新橋 東京:東京 新宿:新宿 品川:品川 池袋:池袋 ueno:上野; do d=${pair%%:*}; l=${pair##*:}
  systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=400% -- python3 $T/sun3d.py \
    $T/out/sun3d/${d}_ortho_g0.6 $S/$l.mp4 "${l}駅" 12 $T/out/open_sky/$d/sunlit.npz > $T/logs/body/clip_$l.log 2>&1; echo "clip $l exit $?"
done
UV=(systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=400% -- uv run --no-project -q --with numpy --with shapely --with pyproj --with matplotlib --with pillow python)
(cd opening && "${UV[@]}" render_openings.py 4-5 > out/4-5.log 2>&1; echo "4-5 exit $?"; cp candidates/opening4-5.mp4 opening.mp4)
for s in sec2_method sec4_shade sec8_sunny sec9_common; do (cd body && "${UV[@]}" $s.py > out/$s.log 2>&1; echo "$s exit $?"); done
(cd body && systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=400% -- python3 sec6_major.py all > out/sec6.log 2>&1; echo "sec6 exit $?")
(cd body && "${UV[@]}" kana_check.py > out/kana_check.log 2>&1; echo "kana exit $?")
CRF=17 bash body/join_all.sh > body/out/join.log 2>&1; echo "join exit $?"
echo "== release done =="
