#!/usr/bin/env bash
set -euo pipefail
mkdir -p workspace/output workspace/logs
TEXT='In my town, every lie creates a monster, and every monster steals one color from my clothes. I told four lies already. Four monsters follow me every day. My little brother never lies. Not one monster follows him. One day, he got locked on the other side of the garden gate. The gap underneath was too small. Nobody could get through. I can fit under that gate. The monster copied me. It squeezed under the gate and opened the latch from the other side. Were you scared? Yes. And this time, no monster appeared.'
# Natural generated narrator is committed with the render adapter. Keep a
# deterministic fallback only if the asset is unavailable on a local run.
if [ -s render/narration_natural.wav ]; then
  cp render/narration_natural.wav workspace/output/narration.wav
else
  espeak-ng -v en-us+f3 -s 164 -p 42 -w workspace/output/narration.wav "$TEXT"
fi
cat > workspace/output/captions.ass <<'ASS'
[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Hook,DejaVu Sans,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,4,2,2,90,90,180,1
Style: Danger,DejaVu Sans,58,&H003C3CFF,&H003C3CFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,4,2,2,90,90,180,1
Style: Truth,DejaVu Sans,58,&H0055FF55,&H0055FF55,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,4,2,2,90,90,180,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:01.35,Hook,,0,0,0,,{\fad(80,60)}IN THIS TOWN
Dialogue: 0,0:00:01.35,0:00:02.60,Hook,,0,0,0,,EVERY {\c&H003C3CFF&}LIE
Dialogue: 0,0,0:00:02.60,0:00:04.10,Danger,,0,0,0,,CREATES A {\c&H003C3CFF&}MONSTER
Dialogue: 0,0:00:04.10,0:00:05.55,Hook,,0,0,0,,EVERY MONSTER
Dialogue: 0,0:00:05.55,0:00:07.10,Danger,,0,0,0,,STEALS ONE {\c&H003C3CFF&}COLOR
Dialogue: 0,0:00:07.10,0:00:09.00,Hook,,0,0,0,,FOUR MONSTERS FOLLOWED ME
Dialogue: 0,0:00:09.00,0:00:11.00,Truth,,0,0,0,,MY LITTLE BROTHER NEVER LIES
Dialogue: 0,0:00:11.00,0:00:13.00,Hook,,0,0,0,,NOT ONCE
Dialogue: 0,0:00:13.00,0:00:15.00,Hook,,0,0,0,,BEHIND THE GARDEN GATE
Dialogue: 0,0:00:15.00,0:00:17.20,Danger,,0,0,0,,THE GAP WAS TOO SMALL
Dialogue: 0,0:00:17.20,0:00:19.20,Danger,,0,0,0,,THE MONSTER COPIED ME
Dialogue: 0,0:00:19.20,0:00:21.60,Danger,,0,0,0,,IT SQUEEZED UNDER
Dialogue: 0,0:00:21.60,0:00:24.00,Hook,,0,0,0,,AND OPENED THE LATCH
Dialogue: 0,0:00:24.00,0:00:27.00,Hook,,0,0,0,,WERE YOU SCARED?
Dialogue: 0,0:00:27.00,0:00:30.00,Truth,,0,0,0,,{\c&H0055FF55&}NO MONSTER APPEARED
ASS
# Tonal bed and three story SFX motifs.
ffmpeg -hide_banner -y -f lavfi -i "sine=frequency=110:sample_rate=48000:duration=30" -f lavfi -i "sine=frequency=220:sample_rate=48000:duration=30" -filter_complex "[0:a]volume=0.025[a0];[1:a]volume=0.012[a1];[a0][a1]amix=inputs=2:duration=longest,afade=t=in:st=0:d=2,afade=t=out:st=27:d=3[music]" -map "[music]" workspace/output/music.wav >/dev/null 2>&1
ffmpeg -hide_banner -y -f lavfi -i "sine=frequency=880:sample_rate=48000:duration=0.18" -af "afade=t=out:st=0.04:d=0.14,volume=0.30" workspace/output/ding.wav >/dev/null 2>&1
ffmpeg -hide_banner -y -f lavfi -i "sine=frequency=75:sample_rate=48000:duration=0.35" -af "afade=t=out:st=0.08:d=0.27,volume=0.45" workspace/output/thud.wav >/dev/null 2>&1
ffmpeg -hide_banner -y -framerate 60 -i workspace/output/frames/frame_%04d.png -i workspace/output/narration.wav -i workspace/output/music.wav -i workspace/output/ding.wav -i workspace/output/thud.wav -filter_complex "[1:a]atempo=1.14,volume=1.0[vo];[3:a]adelay=5000|5000[d1];[3:a]adelay=21000|21000[d2];[4:a]adelay=13000|13000[t1];[4:a]adelay=27000|27000[t2];[2:a]volume=0.28[bg];[vo][bg][d1][d2][t1][t2]amix=inputs=6:duration=longest:dropout_transition=0,alimiter=limit=0.92[a]" -map 0:v:0 -map "[a]" -vf "scale=1080:1920:flags=lanczos,ass=workspace/output/captions.ass" -t 30 -r 60 -c:v libx264 -preset fast -b:v 30M -maxrate 30M -bufsize 60M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart workspace/output/CutBlox_Studio_30s.mp4
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate,bit_rate,channels -of json workspace/output/CutBlox_Studio_30s.mp4 | tee workspace/output/verified_media.json
python3 - <<'PY'
import json
p=json.load(open('workspace/output/verified_media.json'))
streams=p['streams']; video=next(s for s in streams if s.get('codec_name')=='h264'); audio=next(s for s in streams if s.get('codec_name')=='aac')
d=float(p['format']['duration'])
assert video['width']==1080 and video['height']==1920
assert abs(d-30.0) < 0.1, d
assert audio.get('channels',0) >= 1
assert video['r_frame_rate']=='60/1', video['r_frame_rate']
bitrate=int(video.get('bit_rate', 0))
assert 20_000_000 <= bitrate <= 32_000_000, bitrate
print('CUTBLOX_MP4_VERIFIED', d, video['width'], video['height'], video['r_frame_rate'], bitrate, audio['channels'])
PY
ffmpeg -hide_banner -y -ss 0 -i workspace/output/CutBlox_Studio_30s.mp4 -frames:v 1 workspace/output/first-frame.jpg >/dev/null 2>&1
ffmpeg -hide_banner -y -ss 15 -i workspace/output/CutBlox_Studio_30s.mp4 -frames:v 1 workspace/output/mid-frame.jpg >/dev/null 2>&1
ffmpeg -hide_banner -y -ss 29 -i workspace/output/CutBlox_Studio_30s.mp4 -frames:v 1 workspace/output/last-frame.jpg >/dev/null 2>&1
