#!/bin/bash
set -e
A=/workspace/college-hacker-game/audio-work
F=$A/third_party/freesound_cc0
O=$A/scenes/tribute_room
S=$O/sfx
W=$O/_src/sfxw; mkdir -p $W
enc="-c:a libvorbis -b:a 160k -ar 44100 -ac 2"
# helper: level a wav to target integrated LUFS with TP ceiling, then encode ogg
level() { # in out target_I tp_ceiling
  local meas; meas=$(ffmpeg -hide_banner -nostats -i "$1" -af loudnorm=I=$3:TP=$4:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
  local ii itp ilra ith off
  ii=$(echo "$meas" | grep input_i | cut -d'"' -f4); itp=$(echo "$meas" | grep input_tp | cut -d'"' -f4)
  ilra=$(echo "$meas" | grep input_lra | cut -d'"' -f4); ith=$(echo "$meas" | grep input_thresh | cut -d'"' -f4); off=$(echo "$meas" | grep target_offset | cut -d'"' -f4)
  ffmpeg -hide_banner -loglevel error -y -i "$1" -af "loudnorm=I=$3:TP=$4:LRA=11:measured_I=$ii:measured_TP=$itp:measured_LRA=$ilra:measured_thresh=$ith:offset=$off:linear=true,alimiter=limit=$(python3 -c "print(10**($4/20))"):level=disabled,aresample=44100" -c:a pcm_s16le "$2"
}
# --- guitar strums (CC0 eqavox 683953, four isolated chords; use 1,2,3)
level_peak() { :; }
ffmpeg -hide_banner -loglevel error -y -ss 0.0  -t 1.6 -i $F/fs683953.mp3 -af "afade=t=in:d=0.005,afade=t=out:st=1.3:d=0.3,aformat=channel_layouts=stereo" -c:a pcm_s16le $W/strum1.wav
ffmpeg -hide_banner -loglevel error -y -ss 6.55 -t 1.7 -i $F/fs683953.mp3 -af "afade=t=in:d=0.005,afade=t=out:st=1.4:d=0.3,aformat=channel_layouts=stereo" -c:a pcm_s16le $W/strum2.wav
ffmpeg -hide_banner -loglevel error -y -ss 13.90 -t 1.7 -i $F/fs683953.mp3 -af "afade=t=in:d=0.005,afade=t=out:st=1.4:d=0.3,aformat=channel_layouts=stereo" -c:a pcm_s16le $W/strum3.wav
# --- guitar pickup/setdown: wooden body taps (161317 first two taps) 
ffmpeg -hide_banner -loglevel error -y -ss 0.5 -t 1.25 -i $F/fs161317.mp3 -af "highpass=f=80,afade=t=in:d=0.003,afade=t=out:st=1.0:d=0.25,aformat=channel_layouts=stereo" -c:a pcm_s16le $W/pickup.wav
# --- amp on: switch click (593995 first click) + amp hum (637153) fading in
ffmpeg -hide_banner -loglevel error -y -ss 0.10 -t 0.5 -i $F/fs593995.mp3 -af "aformat=channel_layouts=stereo,apad=pad_dur=2.0" -c:a pcm_s16le $W/ampclick_on.wav
ffmpeg -hide_banner -loglevel error -y -ss 3 -t 2.5 -i $F/fs637153.mp3 -af "aformat=channel_layouts=stereo,afade=t=in:st=0.05:d=0.5,afade=t=out:st=1.9:d=0.6,highpass=f=50" -c:a pcm_s16le $W/hum.wav
ffmpeg -hide_banner -loglevel error -y -i $W/ampclick_on.wav -i $W/hum.wav -filter_complex "[1]volume=-14dB[h];[0][h]amix=inputs=2:normalize=0,atrim=0:2.5" -c:a pcm_s16le $W/amp_on.wav
# --- amp off: switch off click (831914) + hum stopping
ffmpeg -hide_banner -loglevel error -y -ss 0.0 -t 0.6 -i $F/fs831914.mp3 -af "aformat=channel_layouts=stereo,adelay=500|500,apad=pad_dur=0.6" -c:a pcm_s16le $W/ampclick_off.wav
ffmpeg -hide_banner -loglevel error -y -ss 8 -t 1.1 -i $F/fs637153.mp3 -af "aformat=channel_layouts=stereo,afade=t=in:d=0.05,afade=t=out:st=0.5:d=0.25,highpass=f=50" -c:a pcm_s16le $W/hum_off.wav
ffmpeg -hide_banner -loglevel error -y -i $W/ampclick_off.wav -i $W/hum_off.wav -filter_complex "[1]volume=-14dB[h];[0][h]amix=inputs=2:normalize=0,atrim=0:1.7" -c:a pcm_s16le $W/amp_off.wav
# --- floor/couch sit: leather couch sit (593145) + cushion (593948 first impact) + jacket rustle (494797)
ffmpeg -hide_banner -loglevel error -y -ss 1.4 -t 2.6 -i $F/fs593145.mp3 -af "aformat=channel_layouts=stereo,volume=14dB,afade=t=out:st=2.2:d=0.4" -c:a pcm_s16le $W/couch.wav
ffmpeg -hide_banner -loglevel error -y -ss 0.08 -t 1.0 -i $F/fs593948.mp3 -af "aformat=channel_layouts=stereo,volume=-8dB,adelay=150|150" -c:a pcm_s16le $W/cush.wav
ffmpeg -hide_banner -loglevel error -y -i $F/fs494797.mp3 -af "aformat=channel_layouts=stereo,volume=-6dB,adelay=50|50" -c:a pcm_s16le $W/jacket.wav
ffmpeg -hide_banner -loglevel error -y -i $W/couch.wav -i $W/cush.wav -i $W/jacket.wav -filter_complex "[0][1][2]amix=inputs=3:normalize=0:duration=longest,afade=t=out:st=2.2:d=0.4" -c:a pcm_s16le $W/sit.wav
# --- tape deck play: cassette play button (624637 ~2.44) 
ffmpeg -hide_banner -loglevel error -y -ss 2.38 -t 1.3 -i $F/fs624637.mp3 -af "aformat=channel_layouts=stereo,afade=t=in:d=0.003,afade=t=out:st=1.0:d=0.3" -c:a pcm_s16le $W/tape.wav
# --- room tone: soft room tone (744447) + faint rain on window (648529), 30 s loop with 2 s crossfade
ffmpeg -hide_banner -loglevel error -y -ss 15 -t 34 -i $F/fs744447.mp3 -af "aformat=channel_layouts=stereo,aresample=44100,highpass=f=40" -c:a pcm_s16le $W/rt.wav
ffmpeg -hide_banner -loglevel error -y -ss 20 -t 34 -i $F/fs648529.mp3 -af "aformat=channel_layouts=stereo,aresample=44100,lowpass=f=6000" -c:a pcm_s16le $W/rain.wav
ffmpeg -hide_banner -loglevel error -y -i $W/rt.wav -i $W/rain.wav -filter_complex "[0]volume=24dB[a];[1]volume=-6dB[b];[a][b]amix=inputs=2:normalize=0:duration=shortest[m]" -map "[m]" -c:a pcm_s16le $W/room_mix.wav
# loop: 32 s source -> 30 s loop ; tail = 30..32 crossfade into head 0..2, then 2..30
ffmpeg -hide_banner -loglevel error -y -ss 30 -t 2 -i $W/room_mix.wav -c:a pcm_s16le $W/r_tail.wav
ffmpeg -hide_banner -loglevel error -y -ss 0 -t 2 -i $W/room_mix.wav -c:a pcm_s16le $W/r_head.wav
ffmpeg -hide_banner -loglevel error -y -ss 2 -t 28 -i $W/room_mix.wav -c:a pcm_s16le $W/r_mid.wav
ffmpeg -hide_banner -loglevel error -y -i $W/r_tail.wav -i $W/r_head.wav -filter_complex "[0][1]acrossfade=d=1.8:c1=tri:c2=tri" -c:a pcm_s16le $W/r_xf.wav
ffmpeg -hide_banner -loglevel error -y -i $W/r_xf.wav -i $W/r_mid.wav -filter_complex "[0][1]concat=n=2:v=0:a=1" -c:a pcm_s16le $W/room_loop.wav
echo built
