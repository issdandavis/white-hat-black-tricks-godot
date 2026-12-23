#!/bin/bash
# sequential download of metadata, audio and low-res video for the retrospectives
Y=/workspace/shared-tools/.venv-ytdlp/bin/yt-dlp
cd /workspace/youtube_refs
for id in ULNi8r5eEos Fpyw12T30dU MyyEYfTEG7Y aMkby7_EXjo L_BRwwSXGsw X_gGtWdyttI z9uPrUTlNTk zm-RT9m31Tw; do
  mkdir -p $id
  [ -f $id/$id.info.json ] || $Y --js-runtimes node:/usr/local/bin/node --skip-download --write-info-json --no-playlist -o "$id/%(id)s.%(ext)s" "https://www.youtube.com/watch?v=$id" >/dev/null 2>>_tools/fetch.log
  ls $id/audio.* >/dev/null 2>&1 || $Y --js-runtimes node:/usr/local/bin/node --no-playlist -q --no-progress -f 'worstaudio[language^=en]/worstaudio' -o "$id/audio.%(ext)s" "https://www.youtube.com/watch?v=$id" 2>>_tools/fetch.log
  echo "audio $id $(ls $id/audio.* 2>/dev/null)"
  $Y --js-runtimes node:/usr/local/bin/node --skip-download --write-auto-subs --write-subs --sub-langs 'en-orig,en,en-US' --sub-format vtt --no-playlist -o "$id/%(id)s.%(ext)s" "https://www.youtube.com/watch?v=$id" 2>&1 | grep -E 'Writing video sub|ERROR' >> _tools/fetch.log
  ls $id/video.* >/dev/null 2>&1 || $Y --js-runtimes node:/usr/local/bin/node --no-playlist -q --no-progress -f '160/269/worstvideo[height<=240]/worstvideo' -o "$id/video.%(ext)s" "https://www.youtube.com/watch?v=$id" 2>>_tools/fetch.log
  echo "video $id $(ls -la $id/video.* 2>/dev/null | awk '{print $5}')"
  sleep 3
done
echo ALLDONE
