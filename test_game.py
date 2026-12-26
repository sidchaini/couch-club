"""Exercise the engine used on Pages and over LAN. Run python3 -m unittest."""
import unittest

import decks
from game import Room, Refused, process


class Party(unittest.TestCase):
    def setUp(self):
        self.room = r = Room()
        self.keys = [r.join(n) for n in ['Sid', 'Riya', 'Jay', 'Sam']]
        self.ids = list(r.members)

    def act(self, action, value=None, pid='host'):
        self.room.move(pid, action, value, self.room.turn)

    def choose(self, game):
        self.act('select', game)
        self.act('start')

    def test_host_player_and_privacy(self):
        r = Room()
        def call(key, action='poll', value=None):
            return process(r, dict(key=key, action=action, value=value, turn=r.turn), {'Internet':'/'})
        host = call(r.host, 'host_play', 'Sid')
        self.assertEqual(host['me'], host['captain'])
        self.assertEqual(host['invite'], r.invite)
        self.assertNotIn('session', host)
        guest = call(r.invite, 'join', 'Riya')
        for key in [guest['session'], r.watch, r.host]:
            with self.assertRaises(Refused):
                call(key, 'host_play', 'Second host')
        self.assertEqual(len(r.members), 2)
        for action in ['leave', 'remove']:
            with self.assertRaises(Refused):
                call(r.host, action, host['me'])
        call(r.host, 'captain', guest['me'])
        call(guest['session'], 'select', 'friend')
        call(r.host, 'start')
        self.assertEqual(call(r.host, 'answer', 1)['mine'], 1)
        self.assertIsNone(call(guest['session'])['mine'])
        self.assertNotIn('mine', call(r.watch))
        self.assertNotIn('links', call(guest['session']))
        call(guest['session'], 'answer', 1)
        self.assertEqual(call(r.host)['stage'], 'reveal')
        self.assertEqual(sum(r.scores.values()), 1000)
        call(r.host, 'lobby')
        call(r.host, 'remove', guest['me'])
        self.assertEqual(call(r.host)['captain'], host['me'])

    def test_host_hot_mic(self):
        r = self.room
        with self.assertRaises(Refused):
            process(r, dict(key=r.host, action='host_play', value='Sid'), {})
        self.assertIsNone(r.host_player)
        process(r, dict(key=r.host, action='host_play', value='Host'), {})
        self.choose('clue')
        for speaker in (r.host_player, '1'):
            r.speaker = speaker
            self.act('go')
            local = process(r, dict(key=r.host), {})
            self.assertEqual('word' in local, speaker == r.host_player)
            self.assertNotIn('word', process(r, dict(key=r.watch), {}))
            if speaker == r.host_player:
                process(r, dict(key=r.host, action='got', turn=r.turn), {})
            self.act('end')
            self.act('next')

    def test_bank(self):
        self.assertGreaterEqual(len(decks.FRIENDS), 200)
        self.assertEqual(len(set(map(tuple, decks.FRIENDS))), len(decks.FRIENDS))
        for row in decks.FRIENDS:
            self.assertEqual(len(row), 3)
        for rows in decks.QUIZ.values():
            for question, *options in rows:
                self.assertEqual(len(set(options)), 4)
        for _ in range(200):
            self.assertEqual(len(set(decks.math_quiz()[1:])), 4)

    def test_replays_and_ties(self):
        r = self.room
        stars, prompts = set(), set()
        for _ in range(4):
            self.choose('friend')
            stars.add(r.star)
            for i in range(5):
                prompts.add(r.prompt)
                self.act('answer', 0, r.star)
                self.assertNotIn('right', r.snapshot('watch'))
                self.assertNotIn('mine', r.snapshot('host'))
                for pid in self.ids:
                    if pid != r.star:
                        self.act('answer', 0, pid)
                self.assertEqual(r.stage, 'reveal')
                self.act('next')
            self.assertEqual(r.stage, 'final')
            self.assertEqual(sorted(r.scores.values()), [0, 5000, 5000, 5000])
            self.assertEqual(r.snapshot('watch')['scored'], 5)
            self.act('lobby')
        self.assertEqual((len(stars), len(prompts)), (4, 20))

    def test_timers(self):
        r = self.room
        self.choose('friend')
        r.until = -1
        r.tick()
        self.assertEqual(sum(r.scores.values()), 0)
        self.assertEqual(r.stage, 'reveal')
        self.act('lobby')
        self.choose('bluff')
        for stage in ['vote','reveal']:
            r.until = -1
            r.tick()
            self.assertEqual(r.stage, stage)

    def test_bluff_scoring_and_anonymity(self):
        r = self.room
        self.choose('bluff')
        for _ in range(3):
            for p in self.ids:
                self.act('answer', 'fake '+p, p)
            self.assertNotIn('authors', r.snapshot('host'))
            own = r.options.index('fake 1')
            with self.assertRaises(Refused):
                self.act('answer', own, '1')
            self.act('answer', r.right, '1')
            for pid in self.ids[1:]:
                self.act('answer', own, pid)
            self.assertEqual(r.gains['1'], 2500)
            self.act('next')
        self.assertEqual(r.scores['1'], 7500)
        self.assertEqual(r.stage, 'final')

    def test_team_secret_and_rotation(self):
        r = self.room
        self.choose('clue')
        for _ in range(2):
            self.act('go', pid=r.speaker)
            for pid in ['host', 'watch', *self.ids]:
                self.assertEqual('word' in r.snapshot(pid), pid == r.speaker)
            self.act('pass', pid=r.speaker)
            self.act('got', pid=r.speaker)
            self.act('end')
            self.act('next')
        self.assertEqual(r.stage, 'final')
        self.assertEqual(r.points, {'Sun': 1, 'Moon': 1})

    def test_every_quiz_deck_and_estimates(self):
        r = self.room
        for deck in ['Mixed', *decks.QUIZ]:
            self.act('select','buzz')
            self.act('pack', deck)
            self.act('start')
            for _ in range(5):
                for pid in self.ids:
                    self.act('answer', r.right, pid)
                self.act('next')
            self.assertEqual(r.stage, 'final')
            self.assertTrue(all(2500 <= n <= 5000 for n in r.scores.values()))
        self.choose('scale')
        for bad in ['nan', 'inf', -1, 0]:
            with self.assertRaises(Refused):
                self.act('answer', bad, '1')
        for _ in range(5):
            for pid, factor in zip(self.ids, [1, 2, .5, 10]):
                self.act('answer', r.right * factor, pid)
            self.assertEqual(list(r.gains.values()), [1000,699,699,0])
            self.act('next')
        self.assertEqual(r.stage, 'final')

    def test_sessions_and_permissions(self):
        r = self.room
        for key in [r.watch,self.keys[1]]:
            state = process(r, {'key':key}, {})
            self.assertNotIn('links', state)
            with self.assertRaises(Refused):
                process(r, dict(key=key, action='select', value='buzz', turn=r.turn), {})
        self.act('captain','2')
        self.act('select','buzz','2')
        old = r.turn
        self.act('start', pid='2')
        with self.assertRaises(Refused):
            r.move('2','answer',0,old)
        self.act('answer', 0, '2')
        self.assertEqual(process(r, {'key':self.keys[1]}, {})['mine'], 0)
        with self.assertRaises(Refused):
            self.act('answer', 1, '2')
        self.act('lobby')
        self.act('remove', '2')
        with self.assertRaises(Refused):
            process(r, {'key':self.keys[1]}, {})
        for i in range(15):
            r.join('friend '+str(i))
        self.assertEqual(len(r.members), 18)


if __name__ == '__main__':
    unittest.main()
