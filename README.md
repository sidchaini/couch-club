# Couch Club

One TV, one tab per phone, five games. Everyone can play, including whoever brought the laptop.

[TV preview](tv-preview.png) · [Phone preview](phone-preview.png)

## Play on GitHub Pages

1. Publish the whole `couch-club/` folder alongside the wedding game. Keep the Python and text files with the page. The TV browser fetches them as static files.
2. Connect the laptop to the TV and open `…/couch-club/main.html` on the published site. Allow a moment on the first load. Click the full-screen icon and keep that tab in front. Refreshing or closing it ends the online room.
3. Everyone scans the TV code and enters a nickname. A phone can also open the same page and type the six-character code. For a solo test, click the code on the TV to open a controller in a separate tab. Click it again for a second player.
4. The first person gets the remote. They can select the game, start it, and advance after reveals. To transfer the remote, click a player's name on the TV in the lobby. Players can join in the picker or during setup. After a match, use **Pick another game** to keep the room together.

Use **Invite** to enlarge the QR code, copy a player link, or send a spectator link for a second screen. Players see the question on their phones too. For remote Hot Mic, use a voice call.

[Pyodide](https://pyodide.org/en/stable/usage/quickstart.html) runs the Python game engine in the TV browser. [PeerJS](https://peerjs.com/client/faq) connects the phones. Online play requires internet, including for those on the same Wi-Fi. Each phone connects directly to the TV, so network conditions and the host device limit the practical group size. There is no fixed player cap. Restricted networks can block peer connections. Speed scores use arrival time at the host.

Rooms are temporary. A player can reload the same phone tab to reconnect. Keep invite links within your group. Questions and answers in the source files are public when published.

## Offline Wi-Fi option

With Python 3.10 or newer, in this directory run

```sh
python3 server.py
```

The laptop opens the private TV page. Allow local network access if prompted. Keep the terminal open and join from phones on the same trusted Wi-Fi. Stop with Ctrl+C. Internet, pip and a CDN are unnecessary for this mode.

If the QR code picks a VPN address, use `python3 server.py --ip 192.168.1.20` with your actual Wi-Fi address. Guest networks may isolate devices. Try a private router or hotspot. Use `--local-test` to restrict access to the laptop. Opening the HTML as a file won't start a room.

## The games

| Game | Players | How to score |
|---|---:|---|
| Buzz In | 1+ | Choose one of four. Correct answers get 500 plus up to 500 for speed. Choose World, Music, Physics & space, Mental math or Mixed. |
| Peer Review | 2+ | Write a fake detail from a real study, then find the truth. Score 1,000 for the truth and 500 per friend fooled. The house adds extra bluffs in smaller groups. |
| Ballpark | 1+ | Estimate a positive number. Score up to 1,000 based on the absolute log ratio. Guessing half and guessing double earn the same score. |
| Hot Mic | 2+ | Only the speaker sees the word. Describe it and tap **Got it** for each correct guess. Pass freely. Cooperate with 2–3 players or compete on two teams with 4+. |
| Mind Meld | 2+ | A random player is featured for the match. Swipe or tap to pick. Each friend gets 1,000 per match. Everyone gets a turn in the spotlight before the rotation resets. |

## Customize

- Add a line to [friends.txt](friends.txt) using `Prompt|Left choice|Right choice`. The room shuffles the 200 prompts without replacement. A new room resets the shuffle.
- Edit [decks.py](decks.py) for other content. Quiz rows use `Question|Correct answer|Wrong|Wrong|Wrong`. The game shuffles the four buttons. Research prompts draw on the [Ig Nobel winners archive](https://improbable.com/ig/winners/). The year shown is the award year.
- [game.py](game.py) holds rules and player-specific views. Run `python3 -m unittest` in this directory after changing rules or questions.
- To preview the Pages path locally, run `python3 -m http.server 8000 --bind 127.0.0.1` here and visit [main.html](http://127.0.0.1:8000/main.html) in multiple tabs. A phone cannot reach the laptop's loopback address.

Bundled assets include [Lilita One](LilitaOne-LICENSE.txt) and [QR Code Generator](QR-LICENSE.txt). The illustrations live in [art.js](art.js).
