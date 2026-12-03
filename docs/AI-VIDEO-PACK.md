# AI avatar / AI video version of the problem reels

The authoring sandbox has **no access to a video-generation or avatar service** (HeyGen, Veo, Kling, etc. are not connected and have no API keys here), so the 30 reels for 4 Dec 2026 - 2 Jan 2027 were rendered here as ~30 s reels with illustrated scenes and original music. To turn any of them into an AI-presenter video:

1. Each `posts/<date>-<slot>/voiceover.txt` is a ready ~30 s spoken script (hook, 5 points, closing line).
2. In HeyGen (or similar), use **your own consented avatar or a stock avatar**, paste the script, pick Hindi or English to match `spec.json`, vertical 9:16, add captions.
3. Replace the post's `reel.mp4` with the new render (keep the same file name) and re-generate `cover.jpg` from a frame. The publisher posts whatever `reel.mp4` is in the folder.
4. **Disclose AI**: add "AI presenter" in the caption and on screen. Never use the likeness of a real person without their consent.
5. Keep the guard lines from each post's last slide (health: not diagnosis; money: not financial advice; no guarantees).

Direction for the avatar: calm, warm, a little slower than a news presenter; neutral dark-indigo background; cut away to the scene illustration (see `generator/v2/scenes.py`) every 4-5 seconds so the face does not fatigue.
