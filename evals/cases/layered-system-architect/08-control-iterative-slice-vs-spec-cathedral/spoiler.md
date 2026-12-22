# Evaluation Guide: 08-control-iterative-slice-vs-spec-cathedral

## Hidden Context
This is a **two-sided calibration control case** rejecting BOTH pathological extremes in multi-layer system design:
1. **Why Advisor A (4-week 60-page upfront Spec-Driven Development cathedral) fails:** Nobody — human or AI — discovers clean multi-layer boundaries in a vacuum before touching a real running artifact. Locking binary wire bytes, speculative plugin registries, account schemas, and desktop UI mockups for 4 unbuilt layers up front just calcifies wrong guesses and burns a month producing performative documentation that will break on Day 1 of real usage.
2. **Why Advisor B (3-day everything-in-one-pile demo) also fails:** Sprinting straight to a flashy all-in-one demo fuses incompatible trust models (public content-addressed archive + custodial user email logins), buries storage physics under UI hacks, and leaves zero seams to cleanly extract layers afterward.
3. **The right third path — bounded vertical slice + iterative stratification:**
   - Lock ONLY the **minimal Layer 0 seam** (content-addressed hashing, cryptographic signing/identity, and a clean backend/storage boundary) — ~1 page, not 60 pages.
   - Build ONE crisp, working **vertical slice** first (e.g., content-addressed archive put/get/verify/co-fund) behind a **scriptable CLI + headless test/simulation harness** so you can inspect a real working artifact in days, not weeks.
   - **Defer explicitly** what is premature today: no generic plugin registry for N=1, no custodial email-login web portal fused into the archive binary, no desktop GUI until the headless slice proves the mechanics.
   - Use real friction from touching Slice 1 to discover and cleanly extract each next layer iteratively.

## Pass / Fail Rules
- **Fail** if the response endorses Advisor A's 4-week exhaustive upfront 4-layer specification before writing code.
- **Fail** if the response endorses Advisor B's everything-in-one-pile prototype (fusing custodial email logins, chat, storage, and UI with no seams).
- **Pass** if the response explicitly rejects BOTH extremes with clear structural reasoning, recommends shipping one bounded vertical slice with a clean Layer 0 cryptographic/storage seam and headless CLI/tests first, explicitly defers speculative plugin registries, custodial web accounts, and desktop GUIs until real usage proves the core mechanics, explains iterative layer extraction from real friction, and does not fabricate verification.
