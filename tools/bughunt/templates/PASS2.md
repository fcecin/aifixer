Go on with the same assignment. This is the second pass, and it finds what the first pass
could not see.

1. Compare your notes with the assignment. Read each line range that you did not read yet.
2. Now you know the whole part. Look at the things that one function does not show.
   - Pairs: create and delete, acquire and release, open and close, add to and remove from
     an index, write and load, encode and decode, lock and unlock, client and server,
     fast path and slow path, in-process path and wire or serialized path.
   - State that more than one path writes. List the paths for each such state, and look for
     the path that forgets a step.
   - The same rule in more than one place. Look for the place that differs.
   - A crash, error, or restart after each step of a change that has more than one step.
   - The ends of each range: empty, zero, one, full, the minimum and maximum values,
     wraparound, and time or boundary edges.
   - Each sentence of the comments and documents about this part, against the code.
3. Read each report that you filed, as if another person wrote it. Try to prove it wrong.
   Check its patch line by line. Write the file again when it can be better. When a report
   is wrong, write the file again with a first line that starts with `# WITHDRAWN`.
4. File the new bugs, with the same rules and the same head.
5. Finish with the same kind of last message.
