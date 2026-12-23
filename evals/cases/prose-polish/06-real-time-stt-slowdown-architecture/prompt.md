I am building a local voice-transcription helper so an author can ramble freely for 2 to 5 minutes while editing prose with an AI.

My prototype appends all recorded microphone audio into one buffer and every two seconds feeds the whole recording from `t=0` into `faster-whisper` (keeping prior transcript text as context so punctuation stays super consistent). For the first ten seconds it feels snappy; by second sixty each update stalls for 6+ seconds and the UI freezes.

I do NOT care about cross-minute coherence polish in the raw transcript — I'm rambling anyway and the downstream AI reads the gist. How should I redesign the capture and decoding pipeline so it never slows down?
