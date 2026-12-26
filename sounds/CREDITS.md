# Where the sounds come from

- **Hits, blasts, beams, transformations:** made from zero in `make.py` (noise, sine and saw waves, filters).
- **Music:** written for this game and made from zero in `music.py`. No samples, no borrowed tunes.
- **Voices:** made for this game with the scripts in `voices/`. Every speaker is a blend, not a copy of a real person.
  The lines were spoken by [Kokoro](https://github.com/hexgrad/kokoro), an open speech model (Apache License 2.0),
  run with [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) (Apache License 2.0), then reshaped.
  The speech model itself is not included here or in the game.
