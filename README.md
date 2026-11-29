# Mamta Bhoj Reels

Daily Reels engine for **Mamta Bhoj** (Devmam Flourish Foods LLP, Kanpur).
Finished reels in `reels/` are public so Facebook/Instagram can download them via
`https://raw.githubusercontent.com/monusingh0177-cpu/mamta-bhoj-reels/main/reels/<file>.mp4`.

## Make a reel
```bash
pip install pillow numpy   # ffmpeg required
python3 tools/make_reel.py configs/2026-11-30-1.json reels/2026-11-30-1.mp4
```
Output: 720x1280 H.264 MP4 (+ `_cover.jpg`) with original procedural desi music (`tools/music.py`, no samples, no copyright).

## Config
See `tools/reel_example.json`: `intro` (3 lines), `outro` (2 lines), `seconds` per scene,
`music_seed`, and `scenes` (character, l1, l2, pack, light/dark RGB).
Characters: `characters/*.png` · Packs: chakki-atta, tandoori-atta, maida, sooji-rava, besan.

## Log
`posted.json` — every reel posted (date, file, topic, FB/IG ids).
