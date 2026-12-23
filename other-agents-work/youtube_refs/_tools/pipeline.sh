#!/bin/bash
cd /workspace/youtube_refs
for id in ULNi8r5eEos Fpyw12T30dU MyyEYfTEG7Y aMkby7_EXjo L_BRwwSXGsw X_gGtWdyttI z9uPrUTlNTk zm-RT9m31Tw; do
  while [ ! -f $id/audio.mp4 ] && [ ! -f $id/audio.m4a ] && [ ! -f $id/audio.webm ]; do sleep 10; done
  if ls $id/*.vtt >/dev/null 2>&1; then echo "$id has captions"; continue; fi
  .venv-whisper/bin/python _tools/transcribe.py small.en $id
done
echo PIPELINEDONE
