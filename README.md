# Couch Club

[Open Couch Club](https://sidchaini.github.io/couch-club/) · [TV preview](tv-preview.png) · [Phone preview](phone-preview.png)

## Play with just phones

1. On one phone, tap **Host & Play** and pick a nickname. The host plays in this same tab.
2. Tap **Invite**. Friends can scan the QR code, open the player link, or choose **Join a room** and enter the six-character code.
3. Pick a game. Friends can join until you start. After a match, use **Pick another game** to keep everyone in the room.

**Keep the host tab open and in front.** Reloading it ends an online room. Couch Club requests a screen wake lock where supported, but switching apps or locking the host phone can still interrupt play. Guests can reload their own tab to reconnect.

## Add a TV

Use **Invite** to copy the spectator link to a TV or second screen. This keeps private answers and Hot Mic words off the TV. For remote Hot Mic, use a voice call.

You can also open the site directly on a large screen or choose **TV mode** on mobile. In this mode the shared screen hosts and the first player to join gets the remote. Click the room code on the TV to open a test controller in another tab. Choose **Host & Play** only if this screen is private.

The crown marks who can run the next round. Tap a name in the lobby to transfer the remote. The host keeps room controls and the game still runs on the original device.

## GitHub Pages

The root page opens [main.html](main.html). Publish the repository root including the Python and text files. [Pyodide](https://pyodide.org/en/stable/usage/quickstart.html) runs the Python game engine in the host browser. [PeerJS](https://peerjs.com/client/faq) connects the players. Online play requires internet, including for those on the same Wi-Fi. Each player connects directly to the host, so network conditions and the host device limit the practical group size. There is no fixed player cap. Restricted networks can block peer connections. Speed scores use arrival time at the host.

Rooms are temporary. Keep invite links within your group. Questions and answers in the source files are public when published.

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
