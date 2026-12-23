#!/bin/bash
set -e
O=/workspace/college-hacker-game/audio-work/scenes/tribute_room
W=$O/_src/sfxw
S=$O/sfx
tp() { ffmpeg -hide_banner -nostats -i "$1" -af ebur128=peak=true -f null - 2>&1 | grep -A12 Summary | grep "Peak:" | awk '{print $2}'; }
peaknorm() {
  local p g
  p=$(tp "$1")
  g=$(python3 -c "print(round($3 - ($p), 2))")
  ffmpeg -hide_banner -loglevel error -y -i "$1" -af "volume=${g}dB,aresample=44100" -c:a libvorbis -b:a 160k -ar 44100 -ac 2 "$2"
}
ffmpeg -hide_banner -loglevel error -y -i $O/_src/loop_raw.wav -c:a libvorbis -b:a 192k -ar 44100 -ac 2 $O/tribute_jam_loop.ogg
peaknorm $W/strum1.wav $S/guitar_strum_01.ogg -6
peaknorm $W/strum2.wav $S/guitar_strum_02.ogg -6
peaknorm $W/strum3.wav $S/guitar_strum_03.ogg -6
peaknorm $W/pickup.wav $S/guitar_pickup_setdown.ogg -7
peaknorm $W/amp_on.wav $S/amp_click_hum_on.ogg -8
peaknorm $W/amp_off.wav $S/amp_click_off.ogg -7
peaknorm $W/sit.wav    $S/floor_couch_sit.ogg -8
peaknorm $W/tape.wav   $S/tape_deck_play.ogg -7
I=$(ffmpeg -hide_banner -nostats -i $W/room_loop.wav -af ebur128 -f null - 2>&1 | grep -A12 Summary | grep "I:" | awk '{print $2}')
G=$(python3 -c "print(round(-26 - ($I), 2))")
echo "room I=$I gain=$G"
ffmpeg -hide_banner -loglevel error -y -i $W/room_loop.wav -af "volume=${G}dB" -c:a libvorbis -b:a 128k -ar 44100 -ac 2 $S/room_tone_tribute_loop.ogg
echo exported
