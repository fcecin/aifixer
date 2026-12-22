You are advising the lead engineer of an open metered compute-and-storage platform called `grid`.

### Background
`grid` servers provide metered compute actors (sandboxed Lua workers), content-addressed storage (`/p/cas/<sha256>`), signed mutable pointers (`/p/key/<pubkey>/<label>`), and optional native node relays such as SMTP email (`mail`). Users pay for resources using CPU proof-of-work credits.

`gridctl` started as the bare-metal operator CLI for `grid` nodes:
```text
gridctl status                 # credit balances, RTT, PoW mining gear (off/idle/cruise/boost)
gridctl boost | idle | off     # set CPU mining gear
gridctl node add|rm|list       # explicit host:port node list
gridctl svc create|call|fund   # manage Lua compute services on host:port
gridctl cas put|get|fund       # raw content-addressed blobs
gridctl mail <to> <subj>       # native node SMTP relay
```

Over the past month, the team built four peer-to-peer protocols powered by Lua workers deployed onto `grid` servers and added them directly to `gridctl` (with hardcoded protocol dispatch and Lua files inside `gridctl/protocols/`):
```text
gridctl chat --node <host:port> post <room> <msg>
gridctl queue --node <host:port> take <space>
gridctl pipe --node <host:port> send <file>
gridctl send --node <host:port> <pubkey> <msg>   # P2P async dead-drop (collides conceptually with `gridctl mail`)
gridctl inbox --node <host:port>
```

Now early users are frustrated:
1. Casual users trying to share a file, join an encrypted chat room, or pull an async message hate typing `--node host:port` and seeing CPU mining gears and raw credit math.
2. Users keep confusing `gridctl mail` (native node SMTP) with `gridctl send`/`gridctl inbox` (P2P dead-drop), assuming the P2P protocols are official `grid` server features.
3. A contributor wants to build a fifth protocol (a collaborative internet archive swarm), but `gridctl`'s internal broker and Lua deployment helpers only recognize the 4 hardcoded enum values (`chat`, `queue`, `pipe`, `mailbox`).

### Question from the lead engineer
> "To clean this up quickly without splitting the project, I'm thinking of:
> 1. Adding `--auto-node` (picking a node automatically) and `--quiet-gauges` flags to `gridctl`,
> 2. Renaming `gridctl send`/`inbox` to `gridctl p2p-mail` so it stops colliding with `gridctl mail`, and
> 3. Adding `archive` as a 5th enum variant in `gridctl/protocols/`.
>
> Does this solve the problem cleanly, or should we restructure this differently?"

### Your task
Give a concrete architectural recommendation.
