# Backup take: record the film yourself in OBS (60 fps, with system audio)

The automated master is `video/flame-ledger-30s.mp4`. Use this backup only if the master has a problem. The film plays itself, so all you do is start the recording.

## One-time setup (about 5 minutes)

1. **Install OBS Studio** from obsproject.com (free).
2. **macOS permissions.** Go to System Settings → Privacy & Security. Under **Screen & System Audio Recording**, allow OBS. Restart OBS when it asks.
3. **Video.** Go to OBS → Settings → Video and set:
   - Base (Canvas) Resolution: **1920×1080**
   - Output (Scaled) Resolution: **1920×1080**
   - Common FPS Values: **60**
4. **Output.** Go to Settings → Output and set Output Mode to **Advanced**. On the Recording tab, set:
   - Recording Format: **MPEG-4 (.mp4)**
   - Video Encoder: **Apple VT H264 Hardware Encoder**
   - Rate Control: **CRF** (or CBR at 20,000 Kbps)
   - Keyframe interval: 2 s
5. **Audio.** Go to Settings → Audio and set Sample Rate to **44.1 kHz**.
6. **Sources.** In the Sources box, click **+** → **macOS Screen Capture**. Set Method to **Window Capture**, choose your browser window, and tick **Capture Audio**. This records the voice and music straight from the browser, with no microphone.
   - Mute **Mic/Aux** in the Audio Mixer, so the room isn't recorded.
7. **Browser window.** Make the browser window exactly 1920×1080 of page area, or use a 1920×1080 display at 100% zoom. In Chrome you can open DevTools → Toggle device toolbar → Responsive → 1920 × 1080, then close DevTools.

## Record

1. Open `https://flame-freefall-psi.vercel.app/?tour=demo&rec=1`. Keep `&rec=1`, which gives the clean frame with no hint text.
   - Don't use `&mute=1`. That turns off the sound.
   - Use a desktop window at least 1240 px wide. Narrower windows, and machines with reduced motion turned on, never get the tour.
2. Make sure your system volume is up and nothing else is playing sound. Turn on Do Not Disturb so no notification banners appear.
3. In OBS, click **Start Recording**.
4. In the browser, click **▶ Play the 30-second film**. Don't touch the mouse while it plays: a click pauses it, and Esc stops it.
5. When the end card has shown for a second, click **Stop Recording** in OBS.

## Trim and check (Terminal)

```bash
# cut the gate click from the start: set START to the time the title card appears
ffmpeg -ss START -i ~/Movies/<your-take>.mp4 -t 28.5 -c:v libx264 -crf 17 -pix_fmt yuv420p -r 60 -c:a aac -b:a 192k video/flame-ledger-30s-obs.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 video/flame-ledger-30s-obs.mp4   # must be ≤ 30.0
```

Subtitles are burned in by the page itself. `video/flame-ledger-30s.srt` matches the master's timing, so for the OBS take, shift it by the same START or don't upload it.
