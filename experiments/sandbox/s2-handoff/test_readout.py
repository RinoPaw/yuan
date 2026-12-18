import unittest
from itertools import product
from readout import depth, readout, events, export_range


class TestHandoff(unittest.TestCase):
    def test_zeroes_need_a_later_birth(self):
        prefix = [(1, 0, 'out'), (2, 0, 'birth'), (3, 1, 'out')]
        self.assertIsNone(readout(prefix)['first'])
        chain = prefix + [(4, 1, 'birth')]
        self.assertEqual(readout(chain)['first'], 4)
        self.assertEqual(export_range(chain), 'forced')
        chain[0] = (1, 0, 'reverse')
        self.assertEqual(readout(chain)['first'], 4)
        self.assertEqual(readout(chain)['exports_certified'], 0)
        self.assertEqual(export_range(chain), 'absent')

    def test_ambiguous_death(self):
        chain = [(1, 1, 'birth'), (2, 0, 'out'), (3, 0, 'birth'),
                 (4, 1, 'out'), (5, 0, 'out'), (6, 0, 'birth')]
        self.assertEqual(export_range(chain), 'ambiguous')
        self.assertIsNone(readout(chain)['first'])

    def test_old_spectator_can_persist(self):
        chain = [(1, 0, 'birth'), (2, 1, 'birth'), (3, 0, 'birth')]
        self.assertEqual((depth(chain, False), depth(chain, True)), (1, 3))

    def test_incomplete_or_contaminated(self):
        pre = [1, 1, 24, 1, 1, 5100]
        row = [0, 'weak', 1, 2, 0, 0, 0, 0, 'X:out', -1, 'accepted',
               pre, [2, 1, 24, 0, 1, 5100], [], [], None]
        with self.assertRaisesRegex(ValueError, 'incomplete'):
            events([row], 0, 'weak')
        with self.assertRaisesRegex(ValueError, 'return'):
            events([row] * 1024, 0, 'weak')
        row[2] = 2
        with self.assertRaisesRegex(ValueError, 'history'):
            events([row] * 1024, 0, 'weak')
        row[2], row[-1] = 1, 'capacity-censor'
        with self.assertRaisesRegex(ValueError, 'exit'):
            events([row] * 1024, 0, 'weak')

    def test_exhaustive_short_histories(self):
        # Enumerate every choice of participant and loss, including ties.
        def visit(seq, worlds):
            peaks = [v[1] for v in worlds]
            self.assertEqual(depth(seq, False), min(peaks))
            self.assertEqual(depth(seq, True), max(peaks))
            flags = {v[3] for v in worlds}
            expected = 'ambiguous' if len(flags) > 1 else ('forced' if True in flags else 'absent')
            self.assertEqual(export_range(seq), expected)
            if len(seq) == 5:
                return
            for i, op in product(range(2), ('birth', 'out', 'reverse')):
                next_worlds = set()
                for pops, peak, gone, hit in worlds:
                    if op == 'birth':
                        for d in pops[1-i]:
                            updated = list(pops)
                            updated[i] += (d + 1,)
                            next_worlds.add((tuple(updated), max(peak, d+1), gone, hit or gone == 2))
                    else:
                        for k, d in enumerate(pops[i]):
                            updated = list(pops)
                            updated[i] = pops[i][:k] + pops[i][k+1:]
                            next_worlds.add((tuple(updated), peak, gone + int(d == 0 and op == 'out'), hit))
                if next_worlds:
                    visit(seq + [(len(seq)+1, i, op)], next_worlds)
        visit([], {(((0,), (0,)), 0, 0, False)})


if __name__ == '__main__':
    unittest.main()
