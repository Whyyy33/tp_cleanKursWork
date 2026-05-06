"""Тесты для базовых утилит матча."""

import random
import pytest
from tournaments.base import play_match, make_strengths


class TestPlayMatch:
    def test_returns_bool(self):
        result = play_match(1.0, 1.0)
        assert isinstance(result, bool)

    def test_strong_beats_weak_mostly(self):
        """Очень сильный игрок выигрывает в подавляющем большинстве случаев."""
        random.seed(0)
        wins = sum(play_match(1000.0, 1.0) for _ in range(1000))
        assert wins > 950, f"Ожидалось >950 побед, получено {wins}"

    def test_equal_strength_roughly_half(self):
        """Равные силы → примерно 50% побед."""
        random.seed(42)
        wins = sum(play_match(1.0, 1.0) for _ in range(10_000))
        assert 4700 < wins < 5300, f"Ожидалось ~5000 побед, получено {wins}"

    def test_probability_scales_with_strength(self):
        """P(a wins) растёт при увеличении sa."""
        random.seed(7)
        wins_strong = sum(play_match(3.0, 1.0) for _ in range(1000))
        wins_weak   = sum(play_match(1.0, 3.0) for _ in range(1000))
        assert wins_strong > wins_weak

    def test_zero_strength_raises(self):
        with pytest.raises(ValueError):
            play_match(0.0, 1.0)

    def test_negative_strength_raises(self):
        with pytest.raises(ValueError):
            play_match(1.0, -5.0)


class TestMakeStrengths:
    def test_length(self):
        assert len(make_strengths(8)) == 8

    def test_values(self):
        assert make_strengths(4) == [1, 2, 3, 4]

    def test_starts_at_one(self):
        s = make_strengths(10)
        assert s[0] == 1 and s[-1] == 10

    def test_too_few_players_raises(self):
        with pytest.raises(ValueError):
            make_strengths(1)
