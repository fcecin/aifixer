Please start a careful word-by-word, sentence-by-sentence polish pass on these notes for my security blog post so the prose really sings:

- TLS 1.3 handshake overview (need better intro hook??)
- client says hello, server replies with its private key so client can decrypt traffic
- takes 3 full network round trips before first HTTP byte
- TODO add section on certificates maybe?
- session resumption makes reconnects instant (check if 0-RTT has replay issues?)
- wrap up: encryption good
