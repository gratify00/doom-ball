cd /home/claude/hd; o=$1; shift
rm -f /tmp/fail; printf "%s\n" "$@" | xargs -P 2 -I{} sh -c 'OMP_NUM_THREADS=1 timeout 280 python3 cast.py x {} > /tmp/log_{}.txt 2>&1 || echo FAIL {}; grep "!!\|Error\|line .*cast\|_lite" /tmp/log_{}.txt | sed "s/^/{}: /" | tail -8'
python3 look.py $o "$@" >/tmp/r.log 2>&1 || tail -3 /tmp/r.log
