# Audio licenses

Every sound and music file in res://audio/ was synthesized from scratch by
code in tools/audio_synth/ (numpy oscillators, filtered noise, Karplus-Strong
plucks, synthetic reverb). No samples, recordings or third-party sound
libraries were used. All files: original work, dedicated CC0 by the project.

Regenerate: python3 tools/audio_synth/synth_sfx.py <dir>; synth_music.py <dir>;
then encode to .ogg (ffmpeg -c:a libvorbis -q:a 6).
