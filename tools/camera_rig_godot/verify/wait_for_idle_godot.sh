#!/bin/bash
# wait until no Godot engine has run for QUIET_S (default 20) s straight, then run the given command
quiet=0; need=${QUIET_S:-20}
while [ $quiet -lt $need ]; do
  if pgrep -f 'Godot_v|gamedev/bin/godot' >/dev/null; then quiet=0; else quiet=$((quiet+2)); fi
  sleep 2
done
echo "godot idle at $(date +%T)"
exec "$@"
