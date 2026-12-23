#!/bin/bash
# pull audio only (streamed, no full video kept) from the archive.org channel backup of YourFavoriteSon (2022)
B="https://archive.org/download/youtube_-_UCtEb9vqs8F3qk1lhY8GM-Hw_2022"
cd /workspace/youtube_refs
get() { id=$1; path=$2
  mkdir -p $id
  [ -f $id/audio.m4a ] && return
  ffmpeg -nostdin -loglevel error -y -i "$B/$path" -vn -ac 1 -ar 16000 -c:a aac -b:a 48k "$id/audio.part.m4a" && mv "$id/audio.part.m4a" "$id/audio.m4a"
  echo "done $id $(date +%T) $(ls -la $id/audio.m4a 2>/dev/null | awk '{print $5}')"
}
get z9uPrUTlNTk "20220320%20-%20z9uPrUTlNTk%20-%20Fable%20III%20%EF%BD%9C%20A%20Complete%20History%20and%20Retrospective/20220320%20-%20z9uPrUTlNTk%20-%20Fable%20III%20%EF%BD%9C%20A%20Complete%20History%20and%20Retrospective.mkv"
get X_gGtWdyttI "20220306%20-%20X_gGtWdyttI%20-%20Fable%20II%20%EF%BD%9C%20A%20Complete%20History%20and%20Retrospective/20220306%20-%20X_gGtWdyttI%20-%20Fable%20II%20%EF%BD%9C%20A%20Complete%20History%20and%20Retrospective.mkv"
get zm-RT9m31Tw "20220327%20-%20zm-RT9m31Tw%20-%20Fable%EF%BC%9A%20The%20FULL%20Series%20Retrospective/20220327%20-%20zm-RT9m31Tw%20-%20Fable%EF%BC%9A%20The%20FULL%20Series%20Retrospective.mkv"
echo ARCHIVE_AUDIO_DONE
