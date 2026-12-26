# Where the sounds come from

- **Hits, blasts, beams, transformations:** made from zero in `make.py` (noise, sine and saw waves, filters).
- **Music:** written for this game and made from zero in `music.py`. No samples, no borrowed tunes.
- **Voices:** made for this game with the scripts in `voices/`. Every speaker is a blend, not a copy of a real person.
  The lines were spoken by [Kokoro](https://github.com/hexgrad/kokoro), an open speech model (Apache License 2.0),
  run with [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) (Apache License 2.0), then reshaped.
  The speech model itself is not included here or in the game.

## Voice auditions (second cast, not in the game yet)

The first cast above is switched off in the game while a new one is chosen. The candidates in `auditions/` are made for this game:
a starting voice is given a new pitch, throat size and temper, and that acted sample is what the final model speaks from. Nobody real is imitated.

- [Pocket TTS](https://github.com/kyutai-labs/pocket-tts) by Kyutai, CC BY 4.0
- [Supertonic 3](https://github.com/supertone-inc/supertonic) by Supertone, model under the OpenRAIL-M licence
- [Piper](https://github.com/rhasspy/piper) voices trained on LibriTTS-R (CC BY 4.0) and the CSTR VCTK Corpus (CC BY 4.0)
- Kokoro and sherpa-onnx, as above. Reshaped with [WORLD](https://github.com/mmorise/World).
