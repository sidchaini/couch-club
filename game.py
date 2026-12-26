"""One in-memory show. Only snapshot() crosses the wire."""
import math
import random
import secrets
import time
import unicodedata

import decks

GAMES = {
    'buzz': ('Buzz In', 1, [5, 10, 15]),
    'bluff': ('Peer Review', 2, [3, 5, 8]),
    'scale': ('Ballpark', 1, [5, 8, 10]),
    'clue': ('Hot Mic', 2, [2, 4, 6]),
    'friend': ('Mind Meld', 2, [5, 10, 15]),
}


class Refused(Exception):
    pass


def check(ok, msg='That move is no longer available.'):
    if not ok:
        raise Refused(msg)


def text(value, limit):
    check(isinstance(value, str))
    value = ' '.join(''.join(c for c in value if not unicodedata.category(c).startswith('C')).split())
    check(0 < len(value) <= limit, f'Use 1–{limit} characters.')
    return value


def norm(s):
    return ''.join(c for c in s.casefold() if c.isalnum())


class Room:
    def __init__(self):
        self.host, self.watch, self.invite = [secrets.token_urlsafe(16) for _ in range(3)]
        self.members = {}  # Player IDs are public. Session keys never leave their owners.
        self.keys = {}
        self.seq = 0
        self.captain = None
        self.host_player = None
        self.bags = {}
        self.featured = []
        self.turn = 0
        self.scores = {}
        self.lobby()

    def phase(self, name, duration=0):
        self.stage = name
        self.turn += 1
        self.duration = duration
        self.until = time.monotonic() + duration if duration else 0

    def lobby(self):
        self.game = self.star = self.speaker = None
        self.teams = {}
        self.points = {}
        self.answers = {}
        self.gains = {}
        self.summary = []
        self.round = self.rounds = 0
        self.pack = 'Mixed'
        self.phase('lobby')

    def _add_player(self, name):
        check(self.stage in ('lobby', 'setup'), 'Join when the host returns to the game picker.')
        name = text(name, 18)
        check(all(name.casefold() != p['name'].casefold() for p in self.members.values()),
              'That name is playing. Try another.')
        self.seq += 1
        pid = str(self.seq)
        self.members[pid] = dict(id=pid, name=name, seen=time.monotonic())
        self.scores[pid] = 0
        if self.captain is None:
            self.captain = pid
        return pid

    def join(self, name):
        key = secrets.token_urlsafe(24)
        self.keys[key] = self._add_player(name)
        return key

    def seat_host(self, name):
        # This seat is reachable only with the existing host credential.
        check(self.host_player is None, 'The host is already playing.')
        self.host_player = self._add_player(name)
        self.captain = self.host_player

    def draw(self, key, pool):
        if not self.bags.get(key):
            self.bags[key] = random.sample(list(pool), len(pool))
        return self.bags[key].pop()

    def start(self):
        check(len(self.members) >= GAMES[self.game][1], 'Waiting for more players.')
        self.scores = dict.fromkeys(self.members, 0)
        self.round = 0
        self.scored_rounds = 0
        if self.game == 'friend':
            pool = [i for i in self.members if i not in self.featured]
            if not pool:
                self.featured.clear()
                pool = list(self.members)
            self.star = random.choice(pool)
            self.featured.append(self.star)
        if self.game == 'clue':
            players = random.sample(list(self.members), len(self.members))
            self.teams = {'Sun': players[::2], 'Moon': players[1::2]} if len(players) >= 4 else {'Club': players}
            self.points = dict.fromkeys(self.teams, 0)
        self.deal()

    def deal(self):
        self.round += 1
        self.answers, self.gains, self.summary = {}, {}, []
        self.options, self.feedback = [], ''
        if self.game == 'clue':
            teams = list(self.teams)
            self.team = teams[(self.round - 1) % len(teams)]
            players = self.teams[self.team]
            self.speaker = players[((self.round - 1) // len(teams)) % len(players)]
            self.prompt = self.name(self.speaker) + ' gives the clues'
            self.words = []
            self.phase('ready')
        elif self.game == 'friend':
            self.prompt, *self.options = self.draw('friend', decks.FRIENDS)
            self.phase('play', 22)
        elif self.game == 'buzz':
            pack = self.draw('mix', decks.QUIZ) if self.pack == 'Mixed' else self.pack
            q = decks.math_quiz() if pack == 'Mental math' else self.draw(pack, decks.QUIZ[pack])
            self.prompt, right, *wrong = q
            self.options = [right, *wrong]
            random.shuffle(self.options)
            self.right = self.options.index(right)
            self.phase('play', 18)
        elif self.game == 'scale':
            self.prompt, self.right, self.unit, self.note = self.draw('scale', decks.SCALES)
            self.phase('play', 30)
        else:
            self.prompt, self.truth, self.foils, self.year = self.draw('bluff', decks.PAPERS)
            self.phase('write', 40)

    def ballot(self):
        self.options = [self.truth]
        self.authors = {norm(self.truth): []}
        for pid, bluff in self.answers.items():
            key = norm(bluff)
            if key not in self.authors:
                self.options.append(bluff)
                self.authors[key] = []
            self.authors[key].append(pid)
        for fake in self.foils:
            if len(self.options) < 4 and norm(fake) not in self.authors:
                self.options.append(fake)
                self.authors[norm(fake)] = []
        random.shuffle(self.options)
        self.right = self.options.index(self.truth)
        self.answers = {}
        self.phase('vote', 25)

    def name(self, pid):
        return self.members[pid]['name']

    def blocked(self, pid):
        if self.stage != 'vote':
            return []
        return [i for i, s in enumerate(self.options)
                if i != self.right and pid in self.authors[norm(s)]]

    def answer(self, pid, value):
        check(pid in self.members and self.stage in ('write','vote','play') and pid not in self.answers)
        if self.stage == 'write':
            value = text(value, 54).lower()
            check(norm(value), 'Use at least one letter or number.')
            check(norm(value) != norm(self.truth), 'You found the truth! Enter a decoy instead.')
        elif self.game == 'scale':
            try:
                value = float(value)
            except (ValueError, TypeError, OverflowError):
                raise Refused('Enter a positive number.')
            check(0 < value <= 1e100, 'Use a positive number up to 1e100.')
        else:
            check(type(value) is int and 0 <= value < len(self.options) and value not in self.blocked(pid))
        self.answers[pid] = value
        if self.game == 'buzz' and value == self.right:
            self.gains[pid] = 500 + round(500 * self.remaining()/self.duration)
        if len(self.answers) == len(self.members):
            self.finish_phase()

    def remaining(self):
        return max(0, self.until - time.monotonic())

    def tick(self):
        if self.until and not self.remaining():
            self.finish_phase()

    def finish_phase(self):
        if self.stage == 'write':
            return self.ballot()
        if self.game == 'clue':
            n = sum(ok for word, ok in self.words)
            self.points[self.team] += n
            self.feedback = f'{self.team} · {n} correct'
            self.summary = [dict(label=w, detail='Got it' if ok else 'Pass') for w, ok in self.words]
        elif self.game == 'scale':
            self.feedback = f'{self.right:,} {self.unit}'
            for pid, n in self.answers.items():
                error = abs(math.log10(n) - math.log10(self.right))
                self.gains[pid] = round(1000 * max(0, 1-error))
            for pid in sorted(self.answers, key=lambda i: -self.gains[i]):
                self.summary.append(dict(label=self.name(pid), detail=f'{self.answers[pid]:,g}' if self.answers[pid] % 1 else f'{int(self.answers[pid]):,}'))
        else:
            if self.game == 'friend':
                self.right = self.answers.get(self.star)
                self.scored_rounds += int(self.right is not None)
            self.feedback = self.options[self.right] if self.right is not None else 'No pick · round skipped'
            for i, option in enumerate(self.options):
                voters = [p for p, pick in self.answers.items() if pick == i]
                if self.game != 'buzz' and i == self.right:
                    for p in voters:
                        if p != self.star:
                            self.gains[p] = self.gains.get(p, 0) + 1000
                authors = ''
                if self.game == 'bluff' and i != self.right:
                    writers = self.authors[norm(option)]
                    authors = ', '.join(map(self.name, writers)) or 'House'
                    for pid in writers:
                        self.gains[pid] = self.gains.get(pid, 0) + 500 * len(voters)
                self.summary.append(dict(label=option, detail=', '.join(map(self.name, voters)) or '—',
                                         authors=authors, correct=i == self.right))
        for p, delta in self.gains.items():
            self.scores[p] += delta
        self.phase('reveal')

    def move(self, user, action, value, turn):
        is_host = user == 'host' or (self.host_player is not None and user == self.host_player)
        control = is_host or user == self.captain
        check(turn == self.turn, 'The round has changed.')
        if action == 'answer':
            return self.answer(user, value)
        if action in ('got','pass'):
            check(self.stage == 'describe' and user == self.speaker)
            self.words.append((self.word, action == 'got'))
            self.word = self.draw('words', decks.WORDS)
            self.turn += 1
            return
        if action == 'go':
            check(self.stage == 'ready' and (control or user == self.speaker))
            self.word = self.draw('words', decks.WORDS)
            self.phase('describe', 45)
            return
        if action == 'leave':
            check(self.stage in ('lobby','setup','final') and user in self.members)
            value, action, control = user, 'remove', True
        check(control, 'Only the host or remote can do that.')
        if action == 'lobby':
            self.lobby()
        elif action == 'captain':
            check(is_host and value in self.members)
            self.captain = value
        elif action == 'remove':
            check((is_host or user == value) and value != self.host_player
                  and self.stage in ('lobby','setup','final')
                  and value in self.members)
            del self.members[value]
            self.keys = {k: p for k,p in self.keys.items() if p != value}
            if self.captain == value:
                self.captain = next(iter(self.members), None)
        elif action == 'select':
            check(self.stage in ('lobby','final') and value in GAMES)
            self.lobby()
            self.game = value
            self.rounds = GAMES[value][2][0]
            self.phase('setup')
        elif action == 'rounds':
            check(self.stage == 'setup' and type(value) is int and value in GAMES[self.game][2])
            self.rounds = value
        elif action == 'pack':
            check(self.stage == 'setup' and value in ['Mixed', *decks.QUIZ])
            self.pack = value
        elif action == 'start':
            check(self.stage == 'setup')
            self.start()
        elif action == 'end':
            check(self.until)
            self.finish_phase()
        elif action == 'next':
            check(self.stage == 'reveal')
            if self.round < self.rounds:
                self.deal()
            else:
                self.phase('final')
        else:
            raise Refused('Unknown action.')

    def snapshot(self, user):
        # Whitelist public fields. Never serialize the entire game or other players' picks.
        phone = user in self.members
        if phone:
            self.members[user]['seen'] = time.monotonic()
        people = [dict(id=p, name=self.name(p), active=time.monotonic()-v['seen'] < 12,
                       score=self.scores[p], locked=p in self.answers,
                       gain=self.gains.get(p, 0) if self.stage == 'reveal' else 0)
                  for p,v in self.members.items()]
        s = dict(me=user, players=people, captain=self.captain, game=self.game,
                 stage=self.stage, turn=self.turn, left=round(self.remaining(), 2),
                 duration=self.duration, star=self.star, teams=self.teams,
                 round=self.round, rounds=self.rounds, pack=self.pack)
        if self.stage in ('lobby','setup'):
            s.update(games=GAMES, packs=['Mixed', *decks.QUIZ])
            return s
        if self.game == 'clue':
            s.update(points=self.points, team=self.team, speaker=self.speaker,
                     count=sum(ok for _,ok in self.words))
            if self.stage == 'describe' and user == self.speaker:
                s['word'] = self.word
        if self.stage == 'final':
            s['scored'] = self.scored_rounds
            return s
        s.update(prompt=self.prompt, options=self.options, blocked=self.blocked(user))
        if phone:
            s['mine'] = self.answers.get(user)
        if self.stage == 'reveal':
            s.update(feedback=self.feedback, summary=self.summary)
            if self.game == 'scale':
                s['note'] = self.note
            if self.game == 'bluff':
                s['year'] = self.year
        return s


def process(room, data, links):
    room.tick()
    key, action = data.get('key'), data.get('action', 'poll')
    check(isinstance(key, str), 'Invalid link.')
    if key == room.invite:
        check(action == 'join', 'Enter a name to play.')
        key = room.join(data.get('value'))
    user = 'host' if key == room.host else 'watch' if key == room.watch else room.keys.get(key)
    check(user, 'This pass expired. Scan the room code again.')
    hosting = user == 'host'
    if action == 'host_play':
        check(hosting, 'Only the host can take this seat.')
        room.seat_host(data.get('value'))
    if hosting and room.host_player:
        user = room.host_player
    if action not in ('join', 'poll', 'host_play'):
        room.move(user, action, data.get('value'), data.get('turn'))
    state = room.snapshot(user)
    if action == 'join':
        state['session'] = key
    if hosting:
        state['links'] = links.copy()
        state['invite'] = room.invite
        state['watch'] = room.watch
    return state


