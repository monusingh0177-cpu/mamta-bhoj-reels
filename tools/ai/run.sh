#!/bin/sh
# HF Jobs entrypoint: run.sh <config path in repo>  (output volume mounted at /out)
set -e
CFG=$1
apt-get update -qq >/dev/null && apt-get install -y -qq ffmpeg git >/dev/null
pip install -q torch torchvision "diffusers>=0.36" transformers accelerate ftfy imageio imageio-ffmpeg sentencepiece pillow numpy soundfile uv
git clone -q --depth 1 https://github.com/monusingh0177-cpu/mamta-bhoj-reels /w
cd /w
NAME=$(python -c "import json;print(json.load(open('$CFG'))['name'])")
OUT=/out/$NAME; mkdir -p $OUT
curl -sSL -o $OUT/logo.png https://devmamflourishfoods.com/images/mamta-bhoj-premium-logo.png
echo "== frames"; python tools/ai/gen_frames.py $CFG $OUT
echo "== video"; python tools/ai/gen_video.py $CFG $OUT
echo "== voice"
uv venv -q --system-site-packages /opt/tts
uv pip install -q --python /opt/tts/bin/python git+https://github.com/huggingface/parler-tts soundfile numpy
/opt/tts/bin/python tools/ai/gen_voice.py $CFG $OUT
echo "== assemble"
N=$(python -c "import json;print(len(json.load(open('$CFG'))['shots']))")
: > /tmp/list.txt; i=0; while [ $i -lt $N ]; do echo "file '$OUT/shot$i.mp4'" >> /tmp/list.txt; i=$((i+1)); done
ffmpeg -loglevel error -y -f concat -safe 0 -i /tmp/list.txt -an -c:v libx264 -crf 16 -preset fast $OUT/raw.mp4
python -c "
import json;c=json.load(open('$CFG'));f=c['finish'];f['logo']='$OUT/logo.png';f['voice']='$OUT/voice.wav'
json.dump(f,open('/tmp/finish.json','w'))"
python tools/finish_reel.py $OUT/raw.mp4 /tmp/finish.json $OUT/$NAME.mp4
ffmpeg -loglevel error -y -i $OUT/$NAME.mp4 -vf "fps=1,scale=240:-1,tile=7x3" -frames:v 1 $OUT/sheet.jpg
ffprobe -v error -show_entries format=duration -of csv=p=0 $OUT/$NAME.mp4
ls -la $OUT
echo "== DONE"
