#!/bin/bash
# engine.py を、メモリと CPU の上限を掛けて流す。引数はそのまま渡す。
cd "$(dirname "$0")" || exit 1
exec systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- env NUMPY_MADVISE_HUGEPAGE=0 OMP_NUM_THREADS=1 python3 engine.py "$@"
