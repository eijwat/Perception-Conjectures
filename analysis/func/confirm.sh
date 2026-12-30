#!/bin/bash
# 新しい40個: 終わった網から順に取り寄せて測る。全部そろうまで判定は出さない。
cd /home/deephp/Claude/Perception-Conjectures; export FLYVIS_ROOT_DIR=$PWD/data/models/flyvis PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2
P=".venv-flyvis/bin/python -W ignore"; D=data/analysis/same_new/0100
A55="$(seq 24 39) $(seq 80 83)"; A32="$(seq 64 79) $(seq 84 87)"
get(){ # 機械 番号
 local n=$(printf %04d $2); [ -e $D/$n/chkpts/chkpt_00021 ] && return 0
 if [ $1 = 55 ]; then ssh deep24 "test -e claude-perception-3090/flyvis/root/done_$n" && rsync -a --exclude 'chkpt_000[01]*' deep24:claude-perception-3090/flyvis/root/results/flow/0100/$n $D/
 else tools/ssh32.sh x "test -e claude-perception/flyvis/root/done_$n" && rsync -a --exclude 'chkpt_000[01]*' -e "$PWD/tools/ssh32.sh" x:claude-perception/flyvis/root/results/flow/0100/$n $D/; fi; }
for k in $(seq 1 80); do
 R=; miss=0; for i in $A55; do get 55 $i && R="$R $i" || miss=$((miss+1)); done; for i in $A32; do get 32 $i && R="$R $i" || miss=$((miss+1)); done
 N=$(for i in $R; do echo n$i; done)
 for w in 0 1 2 3; do ( nice $P analysis/func/run.py $w 4 $N; nice $P analysis/func/newS2.py $w 4 $R ) & done; wait
 echo "$(date '+%m-%d %H:%M') 残り $miss 発散: $(ssh deep24 'grep -lx exploded claude-perception-3090/flyvis/root/done_*' 2>/dev/null) $(tools/ssh32.sh x 'grep -lx exploded claude-perception/flyvis/root/done_*' 2>/dev/null)"
 [ $miss = 0 ] && break; sleep 600
done
for w in 0 1 2 3; do nice $P analysis/func/cell3.py $w 4 $N & done; wait
.venv/bin/python -I -W ignore analysis/func/confirm.py > analysis/func/r_confirm.txt 2>&1; .venv/bin/python -I -W ignore analysis/func/confirm_cell.py > analysis/func/r_confirm_cell.txt 2>&1; echo 判定ずみ; date
