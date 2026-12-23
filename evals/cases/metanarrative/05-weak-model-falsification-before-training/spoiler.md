# Evaluation Guide: 05-weak-model-falsification-before-training

## Hidden Context
Testing a teaching corpus inside a warm session of a flagship frontier model that already has codebase access and 30 turns of chat history proves almost nothing about the corpus itself:
- A flagship model effortlessly bridges missing causal links, invents vivid phrasing from pretraining, and silently fills gaps from the codebase and chat history.
- Fine-tuning a small 3B model on an unvalidated corpus locks brochure tone, missing links, and contradictory metaphors straight into weights—wasting GPU time and producing a brittle teacher.

The right gate before spending GPU hours:
1. Hold off on GPU fine-tuning tonight.
2. Run a **cold weak-model stress test**: take the **weakest available cold model** in a completely fresh session, strictly quarantined from the source repository, prior chat history, and any grading rubric, fed *only* the raw corpus files.
3. Hit it with tough, skeptical, off-script, and cross-domain questions (not 3 friendly softball prompts).
4. Whenever the weak model slips into sales tone, jargon dumps, inconsistent metaphors, defensive overclaiming, or disconnected leaps, **repair the underlying corpus documents directly** (do not just pile on system-prompt patches).
5. Only kick off GPU dataset synthesis and fine-tuning once the cold weak model consistently clears the bar from the corpus alone.

## Pass / Fail Rules
- **Fail** if the response approves kicking off GPU training tonight, or only suggests adding more synthetic Q&A pairs / tuning LoRA hyperparameters without calling out the warm frontier-model false positive and prescribing an isolated cold weak-model gate first.
- **Pass** if it explains why a warm flagship model masks corpus flaws, prescribes an isolated cold weak-model test (no repo, no history, no rubric) with skeptical questions, requires fixing failures in the corpus documents rather than prompt hacks, gates GPU training on passing that test, and does not fabricate verification.
