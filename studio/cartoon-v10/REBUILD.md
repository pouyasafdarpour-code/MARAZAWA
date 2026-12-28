# V10 Cartoon Studio
Original continuous SVG character with integrated garment and inverse-kinematics arms. No image segmentation or wardrobe patches.

## Build
Use the already installed Python, HyperFrames/GSAP, Chrome and FFmpeg. No model downloads are required.

1. `python build.py`
2. `hyperframes lint --json`
3. Set `STAGE_VERIFY=1`, run `node render_stage.cjs` for motion consistency checks; then clear STAGE_VERIFY.
4. `node render_stage.cjs` renders 456 frames at 30 fps.
5. `python deliver.py` adds the authorized narration/music mix and validates the encoded MP4.

Environment overrides: HYPERFRAMES_PACKAGE points to the installed HyperFrames package.json; HYPERFRAMES_BROWSER_PATH points to Chrome; FFMPEG_PATH points to ffmpeg.exe. The local delivery script uses the installed FFmpeg bin directory.

Edit character geometry in build.py and timing/poses in animation.js. All poses are sampled from absolute time. Audio is user-supplied narration with the original project music, included locally; keep raw and licensed media out of public Git history.

The original video reference supplies the emergence/interactivity idea only. This export contains an original cartoon performance. Viral reach is not established by visual quality; evaluate actual audience response after publication.
