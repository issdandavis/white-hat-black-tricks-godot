#!/bin/bash
# download archived copies (archive.org channel backup of YourFavoriteSon, 2022) and extract 16 kHz mono audio
B="https://archive.org/download/youtube_-_UCtEb9vqs8F3qk1lhY8GM-Hw_2022"
cd /workspace/youtube_refs
get() { id=$1; path=$2
  mkdir -p $id
  curl -sL --retry 8 --retry-delay 5 --retry-all-errors -C - -o "$id/video.mkv" "$B/$path"
  echo "dl $id exit $? size $(stat -c %s $id/video.mkv) $(date +%T)"
  ffmpeg -nostdin -loglevel error -y -i "$id/video.mkv" -vn -ac 1 -ar 16000 -c:a aac -b:a 48k "$id/audio.m4a" && echo "audio $id ok $(date +%T)"
}
get X_gGtWdyttI "20220306%20-%20X_gGtWdyttI%20-%20Fable%20II%20%EF%BD%9C%20A%20Complete%20History%20and%20Retrospective/20220306%20-%20X_gGtWdyttI%20-%20Fable%20II%20%EF%BD%9C%20A%20Complete%20History%20and%20Retrospective.mkv" &
get zm-RT9m31Tw "20220327%20-%20zm-RT9m31Tw%20-%20Fable%EF%BC%9A%20The%20FULL%20Series%20Retrospective/20220327%20-%20zm-RT9m31Tw%20-%20Fable%EF%BC%9A%20The%20FULL%20Series%20Retrospective.mkv" &
wait
echo ARCHIVE_DL_DONE
