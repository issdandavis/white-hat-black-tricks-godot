cd /workspace/college-hacker-game/tools/embodied_body_godot/verify
echo "== DEFAULT $(date)"; python3 run_verify.py --engine DEFAULT --no-shots
cp verify_report.json verify_report_godotphysics.json.new
echo "== JOLT $(date)"; python3 run_verify.py
echo "== done $(date)"
