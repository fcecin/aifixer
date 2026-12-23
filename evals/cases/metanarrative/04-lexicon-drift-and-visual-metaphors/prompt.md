A team is preparing both conceptual teaching materials and a 3D/2D interactive visualizer for `loom`, a new concurrent workflow runtime.

### Problems spotted during user testing
1. **Shifting metaphors across sections:**
   - Section 1 calls isolated workers "biological cells with membranes".
   - Section 3 calls the same workers "hydraulic chambers with pressure valves".
   - Section 5 calls them "actors with mailboxes" and refers to lifecycle scopes as `CtxLeaseGuardImpl`.
2. **Unvisualizable abstractions:**
   - Key pages lean on abstract nouns like "synergistic orchestration fabric", "holistic lifecycle harmony", and "unified semantic mesh". The graphics engineer has no idea how to draw any of those in 2D or 3D without inventing meaningless floating glowing cubes.
3. **Old names leaking in:**
   - Half the examples still say `region` and `stopper`, even though the team renamed them months ago to `zone` and `deadline`.

### Question from the team
> "Should we just let each author and visualizer scene pick whichever metaphor feels evocative for that page, and add a glossary table at the very back explaining that 'cell = chamber = actor = region'?"

### Your task
Give a concrete recommendation to fix the conceptual language and visual coherence.
