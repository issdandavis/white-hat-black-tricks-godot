from midi_util import *
from sklib import *
import soundfile as sf
TPQ=480
def note(ev, ch, n, t, d, v):
    ev.append((int(t*TPQ), bytes([0x90|ch, n, v]))); ev.append((int((t+d)*TPQ), bytes([0x80|ch, n, 0])))
def prog(ev, ch, p):
    ev.append((0, bytes([0xC0|ch, p])))
    ev.append((0, bytes([0xB0|ch, 91, 70])))  # reverb
    ev.append((0, bytes([0xB0|ch, 10, 64])))
# steps: C5 E5 G5 B5 (Cmaj7 lift), Rhodes + marimba + soft bell
steps = [72, 76, 79, 83]
for k, n in enumerate(steps, 1):
    ev=[]; prog(ev,0,4); prog(ev,1,12); prog(ev,2,8)  # EP1, marimba? check; celesta 8
    note(ev,0,n,0,1.2,92); note(ev,1,n,0,0.6,100); note(ev,2,n+12,0.0,0.8,60)
    write_midi(f'work/combo_{k}.mid', ev); render(f'work/combo_{k}.mid', f'work/combo_{k}_raw.wav')
# bank: rising arpeggio C E G B D then full Cmaj9 chord
ev=[]; prog(ev,0,4); prog(ev,1,12); prog(ev,2,11)  # vibraphone sparkle
for j, n in enumerate([72,76,79,83,86]):
    note(ev,1,n,j*0.07,0.5,95+j*5); note(ev,2,n+12,j*0.07,0.6,55)
for n in [48,55,64,67,71,74,76]:
    note(ev,0,n,0.36,2.4,95)
note(ev,1,96,0.36,1.0,80)
write_midi('work/combo_bank.mid', ev); render('work/combo_bank.mid', 'work/combo_bank_raw.wav')
# drop: muted low marimba + soft thump
ev=[]; prog(ev,1,12)
note(ev,1,48,0,0.5,90); note(ev,1,46,0.16,0.6,80)
write_midi('work/combo_drop.mid', ev); render('work/combo_drop.mid', 'work/combo_drop_raw.wav')
