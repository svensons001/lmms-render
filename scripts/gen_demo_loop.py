#!/usr/bin/env python3
"""Generic neutral 2-bar demo-loop .mmp generator for the lmms-render stack.
Pure stdlib (no numpy). Demonstrates the verified .mmp gotchas:
  - master volume lives in <head mastervol="..."> (the REAL master fader; mixer Master volume is ignored)
  - NO empty effect child elements (they mute channels) -> we ship no mixer FX here
  - instrument child tag == plugin name (tripleoscillator / sf2player, no underscore)
  - pattern len / note pos / len in TICKS (192 ticks per 4/4 bar)
  - eldata needs elvol (amt=1, sustain=1)
This demo is intentionally NEUTRAL: generic notes, no copyrighted song motifs.
Usage: python3 gen_demo_loop.py [out.mmp]
"""
import sys
BPM = 120; TPB = 192; BARS = 2
OUT = sys.argv[1] if len(sys.argv) > 1 else "demo_loop.mmp"

def note(key, pos, ln, vol=100):
    return f'          <note key="{key}" vol="{vol}" pos="{pos}" pan="0" len="{ln}"/>\n'

# neutral melodic material (NOT any existing song motif)
bass_notes = [36, 41, 46, 48]   # C2 F2 A#2 C3
lead_notes = [60, 63, 67, 72]   # C4 D#4 G4 C5
drum_notes = ""; bass = ""; lead = ""
for bar in range(BARS):
    b = bar*TPB
    drum_notes += note(36, b, 24, 110) + note(36, b+96, 24, 90)     # kick
    drum_notes += note(38, b+48, 24, 110) + note(38, b+144, 24, 110) # snare
    for s in (2, 6, 10, 14): drum_notes += note(42, b+s*12, 12, 70)  # hats
    bass += note(bass_notes[bar % 4], b, 96, 100) + note(bass_notes[(bar+1) % 4], b+96, 96, 90)
    for k, n in enumerate(lead_notes): lead += note(n, b+k*48, 48, 70)

def elvol():
    return ('            <elvol lspd="0.1" ctlenvamt="0" lpdel="0" pdel="0" amt="1" hold="0" syncmode="0" '
            'userwavefile="" latt="0" sustain="1" lamt="0" lshp="0" lspd_denominator="4" lspd_numerator="4" '
            'x100="0" rel="0.2" dec="0.4" att="0"/>\n')
def elcut():
    return ('            <elcut lspd="0.1" ctlenvamt="0" lpdel="0" pdel="0" amt="0" hold="0" syncmode="0" '
            'userwavefile="" latt="0" sustain="0" lamt="0" lshp="0" lspd_denominator="4" lspd_numerator="4" '
            'x100="0" rel="0.1" dec="0.5" att="0"/>\n')
def elres():
    return ('            <elres lspd="0.1" ctlenvamt="0" lpdel="0" pdel="0" amt="0" hold="0" syncmode="0" '
            'userwavefile="" latt="0" sustain="0" lamt="0" lshp="0" lspd_denominator="4" lspd_numerator="4" '
            'x100="0" rel="0.1" dec="0.5" att="0"/>\n')
def eldata():
    return '          <eldata fwet="0" ftype="0" fres="0.5" fcut="14000">\n' + elvol()+elcut()+elres() + '          </eldata>\n'

def instr_track(name, mixch, plugin, state, notes, vol=80):
    return f'''      <track type="0" muted="0" name="{name}" solo="0">
        <instrumenttrack pitch="0" vol="{vol}" mixch="{mixch}" pan="0" basenote="60" usemasterpitch="1" pitchrange="1">
          <instrument name="{plugin}">
            {state}
          </instrument>
{eldata()}          <chordcreator chordrange="1" chord="0" chord-enabled="1"/>
          <arpeggiator arpdir="0" arpgate="100" arptime_denominator="4" syncmode="0" arp-enabled="0" arprange="1" arptime_numerator="4" arpmode="0" arp="0" arptime="100"/>
          <midiport inputchannel="0" fixedinputvelocity="-1" outputcontroller="0" outputchannel="1" fixedoutputvelocity="-1" readable="0" fixedoutputnote="-1" outputprogram="1" writable="0" basevelocity="127" inputcontroller="0"/>
          <fxchain numofeffects="0" enabled="0"/>
        </instrumenttrack>
        <pattern type="1" muted="0" steps="16" name="{name}" pos="0" len="{BARS*TPB}">
{notes}        </pattern>
      </track>
'''
sf2 = ('<sf2player src="/usr/share/sounds/sf2/FluidR3_GM.sf2" bank="128" patch="0" reverbOn="0" '
       'reverbRoomSize="0.5" reverbDamping="0.5" reverbWidth="0.5" reverbLevel="0.5" chorusOn="0" '
       'chorusNum="3" chorusLevel="0.5" chorusSpeed="0.3" chorusDepth="8"/>')
saw = ('<tripleoscillator vol0="100" vol1="0" vol2="0" wavetype0="2" wavetype1="2" wavetype2="2" '
       'coarse0="0" coarse1="0" coarse2="0" finel0="0" finel1="0" finer0="0" finer1="0" finer2="0" '
       'pan0="0" pan1="0" pan2="0" phoffset0="0" phoffset1="0" phoffset2="0" modalgo1="0" modalgo2="0" '
       'modalgo3="0" stphdetun0="0" stphdetun1="0" stphdetun2="0" userwavefile0="" userwavefile1="" userwavefile2=""/>')
tracks = instr_track("Drums", 1, "sf2player", sf2, drum_notes, vol=70)
tracks += instr_track("Bass", 2, "tripleoscillator", saw, bass, vol=60)
tracks += instr_track("Lead", 3, "tripleoscillator", saw, lead, vol=45)
# mastervol in HEADER is the real master fader (50 ~ -6 dB headroom). No mixer FX (empty children mute!).
mixer = '    <mixer visible="1" width="647" height="332" x="9" y="441" maximized="0" minimized="0">\n'
for num, nm in [(0, "Master"), (1, "Drums"), (2, "Bass"), (3, "Lead")]:
    mixer += f'      <mixerchannel num="{num}" muted="0" volume="1" name="{nm}" soloed="0">\n        <fxchain numofeffects="0" enabled="0"/>\n      </mixerchannel>\n'
mixer += '    </mixer>\n'
mmp = f'''<?xml version="1.0"?>
<!DOCTYPE lmms-project>
<lmms-project type="song" version="1.0" creator="LMMS" creatorversion="1.2.2">
  <head timesig_denominator="4" bpm="{BPM}" masterpitch="0" mastervol="50" timesig_numerator="4"/>
  <song>
    <trackcontainer visible="1" width="580" height="159" type="song" x="425" y="16" maximized="0" minimized="0">
{tracks}    </trackcontainer>
{mixer}    <ControllerRackView visible="1" width="258" height="173" x="664" y="444" maximized="0" minimized="0"/>
    <pianoroll visible="0" width="640" height="480" x="1" y="1" maximized="1" minimized="0"/>
    <automationeditor visible="0" width="640" height="400" x="356" y="129" maximized="0" minimized="0"/>
  </song>
</lmms-project>
'''
open(OUT, "w").write(mmp)
print("DEMO_MMP_OK", OUT, "bars", BARS, "bpm", BPM, "bytes", len(mmp))
