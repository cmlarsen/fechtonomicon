#!/bin/zsh
# all.sh SCRIPT [NAME ...] : physics or clash over many motions at once, one report each in ~/Library/Caches/oscar-motion/clash/SCRIPT/NAME.txt
cd "${0:h}"; R=$HOME/Library/Caches/oscar-motion/clash/$1; mkdir -p $R; W=${OSCAR_WORK:-$HOME/Library/Caches/oscar-motion/work}; s=$1; shift; N=($@); (( $#N )) || N=(${${(f)"$(ls -d $W/*-?)"}:t}); N=(${N:#wechselhau-a})
if [[ $s == clash ]]; then printf '%s\n' $N | OMP_NUM_THREADS=1 xargs -P 10 -I{} sh -c "../../.venv/bin/python -W ignore clash.py $W/{}/physics.json > $R/{}.txt 2>&1"
else printf '%s\n' $N | OMP_NUM_THREADS=1 xargs -P 10 -I{} sh -c "../../.venv/bin/python -W ignore $s.py {} > $R/{}.txt 2>&1"; fi
for n in $N; do cat $R/$n.txt; done
