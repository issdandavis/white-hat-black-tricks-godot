#!/bin/bash
set -u
T=/workspace/gamer_grok_tools
G=/workspace/college-hacker-game
echo "WRAP start $(date +%T) load $(cut -d' ' -f1-3 /proc/loadavg)"

# 1) re-record the Day 1 clip
bash $T/v10_movie.sh
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $G/renders/v10_first_day.mp4 2>/dev/null || echo 0)
echo "CLIP_DURATION $DUR"
python3 - <<PY
d=float("$DUR" or 0)
open("/tmp/v10_clip_dur.txt","w").write(str(d))
print("clip duration %.2f s" % d)
if d < 45 or d > 62:
    raise SystemExit("CLIP_BAD_DURATION")
print("CLIP_OK")
PY
clip_rc=$?

# 2) after bench (only if the clip is good; still run it if slightly off? require CLIP_OK)
if [ $clip_rc -ne 0 ]; then
  echo "SKIP bench/checks/exports because the clip duration is $DUR"
  echo "WRAP_DONE $(date +%T) clip_bad"
  exit 1
fi

echo "bench start $(date +%T)"
cd $G
python3 tools/godot_runs/run.py v9_bench --log-dir /tmp/hbt-logs-v10-after > $T/v10_bench_AFTER.log 2>&1
echo "bench exit $? $(date +%T)"
grep -c BENCH_V9 $T/v10_bench_AFTER.log || true
python3 /workspace/shared-tools/bench_report/bench_report.py $T/v10_bench_BASE.log $T/v10_bench_AFTER.log --percent 5 --md-out $G/godot_slice/docs/v10_perf_report.md
echo "report exit $?"

# 3) hbt checks
echo "hbt start $(date +%T)"
cd $G
python3 tools/hbt_checks.py > $T/v10_hbt_checks.log 2>&1
echo "hbt exit $? $(date +%T)"
tail -30 $T/v10_hbt_checks.log

# 4) private exports
bash $T/v7_exports.sh > $T/v10_exports.log 2>&1
echo "exports exit $?"
tail -15 $T/v10_exports.log

echo "WRAP_DONE $(date +%T)"
