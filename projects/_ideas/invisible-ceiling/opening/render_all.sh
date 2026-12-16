#!/bin/bash
# 冒頭の 3 カット (plate slope what) を、カットごとに別のプロセスで描く。CUTS="plate" で一部だけ。
# VTK (EGL) は描き始める前にときどきセグフォルト (終了コード 139) で落ちる。同じ条件で流し直すと通るので、
# 落ちたカットは 2 回まで流し直す。1 つのプロセスで続けて描くと落ちやすい。
cd "$(dirname "$0")"
for c in ${CUTS:-plate slope what}; do
  for try in 1 2 3; do
    systemd-run --user --scope -q -p MemoryMax=12G -p MemorySwapMax=0 -p CPUQuota=400% -- \
      uv run --no-project --with numpy --with pyvista --with pillow --with pyarrow python -I anim.py "$c" 2>&1 | grep -v "404\|WARN"
    rc=${PIPESTATUS[0]}
    echo "== $c try $try exit $rc =="
    [ "$rc" = 0 ] && break
  done
done
echo "== done =="
