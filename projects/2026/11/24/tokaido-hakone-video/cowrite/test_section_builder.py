"""Tests for the carry-over rule: an overlay already on screen at the end of the previous cut does not pop in again."""
import unittest

from section_builder import mark_carry_over


def tag(text, xy=(10, 10), show=None):
    o = {'type': 'label', 'screen': list(xy), 'text': text, 'style': 'tag'}
    if show:
        o['show'] = show
    return o


class CarryOver(unittest.TestCase):
    def test_same_tag_in_next_cut_does_not_pop(self):
        cuts = [{'overlays': [tag('理由 1/6')]}, {'overlays': [tag('理由 1/6')]}]
        mark_carry_over(cuts)
        self.assertNotIn('enter', cuts[0]['overlays'][0])
        self.assertEqual(cuts[1]['overlays'][0]['enter'], 'none')

    def test_tag_that_left_before_the_cut_ends_pops_again(self):
        cuts = [{'overlays': [tag('A', show=[0, 0.5])]}, {'overlays': [tag('A')]}]
        mark_carry_over(cuts)
        self.assertNotIn('enter', cuts[1]['overlays'][0])

    def test_tag_that_appears_later_in_the_next_cut_pops(self):
        cuts = [{'overlays': [tag('A')]}, {'overlays': [tag('A', show=[0.4, 1])]}]
        mark_carry_over(cuts)
        self.assertNotIn('enter', cuts[1]['overlays'][0])

    def test_moved_or_changed_tag_pops(self):
        cuts = [{'overlays': [tag('A'), tag('B')]}, {'overlays': [tag('A', xy=(20, 20)), tag('B2')]}]
        mark_carry_over(cuts)
        self.assertTrue(all('enter' not in o for o in cuts[1]['overlays']))

    def test_sticker_carries_over(self):
        st = {'type': 'sticker', 'src': 'a.png', 'screen': [1, 2], 'width': 300}
        cuts = [{'overlays': [dict(st)]}, {'overlays': [dict(st)]}]
        mark_carry_over(cuts)
        self.assertEqual(cuts[1]['overlays'][0]['enter'], 'none')

    def test_explicit_enter_is_kept(self):
        cuts = [{'overlays': [tag('A')]}, {'overlays': [dict(tag('A'), enter='pop')]}]
        mark_carry_over(cuts)
        self.assertEqual(cuts[1]['overlays'][0]['enter'], 'pop')


if __name__ == '__main__':
    unittest.main()
