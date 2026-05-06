"""Тесты турнирных модулей: круговой, швейцарский, выбывание."""

import random
import pytest
from tournaments import round_robin, swiss, elimination
from tournaments.base import make_strengths


STRENGTHS_8  = make_strengths(8)
STRENGTHS_16 = make_strengths(16)


def _check_ranking(ranking: list[int], expected_len: int) -> None:
    """Вспомогательная проверка корректности ранжирования."""
    assert len(ranking) == expected_len, "Неверная длина ранжирования"
    assert sorted(ranking) == list(range(expected_len)), \
        "Ранжирование должно содержать каждого игрока ровно один раз"


# ─────────────────────────────────────────────
# Круговой турнир
# ─────────────────────────────────────────────

class TestRoundRobin:
    def test_ranking_is_permutation(self):
        random.seed(0)
        _check_ranking(round_robin(STRENGTHS_8), 8)

    def test_ranking_is_permutation_16(self):
        random.seed(1)
        _check_ranking(round_robin(STRENGTHS_16), 16)

    def test_strongest_wins_often(self):
        """Сильнейший игрок чаще всего занимает 1-е место."""
        random.seed(42)
        strengths = make_strengths(8)   # игрок 7 — сильнейший (сила=8)
        wins_first = sum(
            round_robin(strengths)[0] == 7
            for _ in range(200)
        )
        # Случайный baseline = 1/8 = 25; ожидаем заметно лучше
        assert wins_first > 40, f"Сильнейший занял 1-е место только {wins_first}/200 раз"

    def test_two_players(self):
        random.seed(0)
        ranking = round_robin([1.0, 2.0])
        _check_ranking(ranking, 2)


# ─────────────────────────────────────────────
# Швейцарская система
# ─────────────────────────────────────────────

class TestSwiss:
    def test_ranking_is_permutation_8(self):
        random.seed(0)
        _check_ranking(swiss(STRENGTHS_8), 8)

    def test_ranking_is_permutation_16(self):
        random.seed(1)
        _check_ranking(swiss(STRENGTHS_16), 16)

    def test_ranking_is_permutation_12(self):
        """Проверяем нечётное число пар в раунде (12 игроков → 6 пар)."""
        random.seed(2)
        _check_ranking(swiss(make_strengths(12)), 12)

    def test_no_repeated_matches(self):
        """Швейцарская система не допускает повторных встреч."""
        from tournaments.swiss import _build_pairs
        played: set = set()
        order = list(range(8))
        # _build_pairs сам добавляет пары в played;
        # проверяем, что возвращённые пары не были в played ДО вызова
        for _ in range(3):
            before = set(played)
            pairs = _build_pairs(order[:], played)
            for a, b in pairs:
                key = (min(a, b), max(a, b))
                assert key not in before, f"Повторная встреча: {key}"

    def test_strongest_wins_often(self):
        random.seed(5)
        strengths = make_strengths(16)   # игрок 15 — сильнейший (сила=16)
        wins_first = sum(swiss(strengths)[0] == 15 for _ in range(200))
        # Baseline (случайно) = 200/16 = 12.5; ожидаем заметно выше
        assert wins_first > 25, f"Ожидалось >25/200, получено {wins_first}"


class TestBuildPairs:
    """Тесты вспомогательной функции жеребьёвки."""
    from tournaments.swiss import _build_pairs

    def test_basic_pairing(self):
        from tournaments.swiss import _build_pairs
        pairs = _build_pairs([0, 1, 2, 3], set())
        assert len(pairs) == 2
        # Все 4 игрока покрыты ровно один раз
        players_in_pairs = [p for pair in pairs for p in pair]
        assert sorted(players_in_pairs) == [0, 1, 2, 3]

    def test_avoids_repeated_match(self):
        from tournaments.swiss import _build_pairs
        played = {(0, 1)}
        pairs = _build_pairs([0, 1, 2, 3], played)
        for a, b in pairs:
            assert (min(a, b), max(a, b)) != (0, 1), \
                "Пара (0,1) не должна встречаться повторно"

    def test_five_players_leaves_one_unpaired(self):
        from tournaments.swiss import _build_pairs
        pairs = _build_pairs([0, 1, 2, 3, 4], set())
        assert len(pairs) == 2   # максимум 2 пары из 5 игроков


# ─────────────────────────────────────────────
# Турнир с выбыванием
# ─────────────────────────────────────────────

class TestElimination:
    def test_ranking_is_permutation_8(self):
        random.seed(0)
        _check_ranking(elimination(STRENGTHS_8), 8)

    def test_ranking_is_permutation_16(self):
        random.seed(1)
        _check_ranking(elimination(STRENGTHS_16), 16)

    def test_ranking_is_permutation_12(self):
        """Нечётное число участников (bye должен обрабатываться корректно)."""
        random.seed(3)
        _check_ranking(elimination(make_strengths(12)), 12)

    def test_ranking_is_permutation_odd_various(self):
        """Проверяем несколько нечётных размеров."""
        for size in [5, 7, 9, 11, 13]:
            random.seed(size)
            _check_ranking(elimination(make_strengths(size)), size)

    def test_two_players(self):
        random.seed(0)
        _check_ranking(elimination([1.0, 2.0]), 2)

    def test_strongest_wins_often(self):
        random.seed(99)
        strengths = make_strengths(16)
        wins_first = sum(elimination(strengths)[0] == 15 for _ in range(500))
        # Выбывание менее точное, но сильнейший всё равно выигрывает чаще случайного
        random_baseline = 500 / 16  # ~31
        assert wins_first > random_baseline * 1.5, \
            f"Ожидалось >{random_baseline*1.5:.0f}/500, получено {wins_first}"
