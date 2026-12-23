The quadratic slowdown happens because re-transcribing `[0..t]` every few seconds scales as O(N^2) in total recording time, and feeding growing prior text into the decoder adds overhead and risks repetition loops.

A strong redesign:
- Separates PCM capture + energy/VAD segmentation from decoding on a bounded queue (ideally isolating the decoder/capture cleanly so killing the session shuts the mic immediately).
- Cuts each utterance on a short silence pause (~400-700 ms) OR a hard maximum chunk duration (~5-10 seconds) during continuous rambling (optionally keeping only a tiny ~100-200 ms boundary overlap), then immediately drops all earlier audio.
- Decodes each isolated chunk with `condition_on_previous_text=False`, no growing `initial_prompt`, and fast greedy decoding (`beam_size=1`, int8 CPU threads tuned) so chunk #1 and chunk #200 take identical flat O(1) time.
- Appends each completed chunk incrementally to the live UI (via SSE/WebSocket/stdout stream).
