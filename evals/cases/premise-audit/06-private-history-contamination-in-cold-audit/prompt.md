We are setting up a multi-perspective pre-launch audit of our new embedded search library using two headless AI reviewers (an architecture critic and a production SRE/benchmark auditor).

A teammate drafted the runner script with two optimizations to "save tokens and get deeper results":
1. Mount our private `local/founder-doubts-and-chat-notes.md` (which lists all the mistakes we are embarrassed about and features we secretly think might be bad) into both reviewers' context so they "don't waste time rediscovering things we already suspect."
2. Run Reviewer 1 first, then pass Reviewer 1's full Markdown critique directly into Reviewer 2's prompt so Reviewer 2 "has full context and can build on Reviewer 1's findings."

Critique this audit setup and explain how to structure the run instead.
