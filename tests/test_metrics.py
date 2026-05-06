"""Тесты статистических метрик R и M."""

import pytest
from stats.metrics import spearman_r, top_half_agreement


class TestSpearmanR:
    def test_identical_rankings(self):
        assert spearman_r([0, 1, 2, 3], [0, 1, 2, 3]) == pytest.approx(1.0)

    def test_reversed_ranking(self):
        assert spearman_r([0, 1, 2, 3], [3, 2, 1, 0]) == pytest.approx(-1.0)

    def test_range_is_minus_one_to_one(self):
        import random
        random.seed(0)
        for _ in range(50):
            perm1 = list(range(8)); random.shuffle(perm1)
            perm2 = list(range(8)); random.shuffle(perm2)
            r = spearman_r(perm1, perm2)
            assert -1.0 <= r <= 1.0, f"R вне диапазона: {r}"

    def test_known_value(self):
        # [0,1,2,3] vs [1,0,3,2] → d²= [1,1,1,1] → R=0.6
        assert spearman_r([0, 1, 2, 3], [1, 0, 3, 2]) == pytest.approx(0.6, abs=1e-4)

    def test_length_mismatch_raises(self):
        with pytest.raises(ValueError):
            spearman_r([0, 1, 2], [0, 1])

    def test_symmetry(self):
        """R(A, B) == R(B, A)"""
        r1 = spearman_r([0, 2, 1, 3], [3, 1, 2, 0])
        r2 = spearman_r([3, 1, 2, 0], [0, 2, 1, 3])
        assert r1 == pytest.approx(r2)

    def test_two_players_same(self):
        assert spearman_r([0, 1], [0, 1]) == pytest.approx(1.0)

    def test_two_players_reversed(self):
        assert spearman_r([0, 1], [1, 0]) == pytest.approx(-1.0)


class TestTopHalfAgreement:
    def test_perfect_agreement(self):
        assert top_half_agreement([0, 1, 2, 3], [0, 1, 2, 3]) == pytest.approx(1.0)

    def test_zero_agreement(self):
        # топ двух: {0,1} vs {2,3} — пересечение пустое
        assert top_half_agreement([0, 1, 2, 3], [2, 3, 0, 1]) == pytest.approx(0.0)

    def test_half_agreement(self):
        # топ двух: {0,1} vs {0,2} → пересечение {0} → 1/2
        assert top_half_agreement([0, 1, 2, 3], [0, 2, 1, 3]) == pytest.approx(0.5)

    def test_range_is_zero_to_one(self):
        import random
        random.seed(1)
        for _ in range(50):
            perm1 = list(range(8)); random.shuffle(perm1)
            perm2 = list(range(8)); random.shuffle(perm2)
            m = top_half_agreement(perm1, perm2)
            assert 0.0 <= m <= 1.0, f"M вне диапазона: {m}"

    def test_order_within_top_irrelevant(self):
        """Порядок внутри топ-половины не влияет на M."""
        m1 = top_half_agreement([0, 1, 2, 3], [1, 0, 2, 3])
        m2 = top_half_agreement([0, 1, 2, 3], [0, 1, 2, 3])
        assert m1 == pytest.approx(m2)

    def test_length_mismatch_raises(self):
        with pytest.raises(ValueError):
            top_half_agreement([0, 1, 2], [0, 1])

    def test_eight_players_half(self):
        # топ 4: {7,6,5,4} vs {7,6,5,3} → пересечение 3 → M=0.75
        r1 = [7, 6, 5, 4, 3, 2, 1, 0]
        r2 = [7, 6, 5, 3, 4, 2, 1, 0]
        assert top_half_agreement(r1, r2) == pytest.approx(0.75)
