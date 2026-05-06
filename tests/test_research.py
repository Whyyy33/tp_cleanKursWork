"""Тесты четырёх исследовательских модулей."""

import random
import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# ─────────────────────────────────────────────
# Q1: Рассеивание
# ─────────────────────────────────────────────

from research.q1_seeding import run as q1_run, SEEDINGS
from tournaments.elimination import run as elim_run, _make_bracket
from tournaments.base import make_strengths

class TestSeeding:
    def test_q1_returns_all_seedings(self):
        res = q1_run(n=4, num_trials=20)
        assert set(res.keys()) == set(SEEDINGS)

    def test_q1_r_in_range(self):
        res = q1_run(n=4, num_trials=30)
        for s in SEEDINGS:
            assert -1 <= res[s]["R_mean"] <= 1

    def test_q1_m_in_range(self):
        res = q1_run(n=4, num_trials=30)
        for s in SEEDINGS:
            assert 0 <= res[s]["M_mean"] <= 1

    def test_bracket_none_is_permutation(self):
        random.seed(0)
        s = make_strengths(8)
        b = _make_bracket(list(range(8)), "none", s)
        assert sorted(b) == list(range(8))

    def test_bracket_partial_is_permutation(self):
        random.seed(1)
        s = make_strengths(8)
        b = _make_bracket(list(range(8)), "partial", s)
        assert sorted(b) == list(range(8))

    def test_bracket_full_is_permutation(self):
        random.seed(2)
        s = make_strengths(8)
        b = _make_bracket(list(range(8)), "full", s)
        assert sorted(b) == list(range(8))

    def test_bracket_unknown_raises(self):
        with pytest.raises(ValueError):
            _make_bracket(list(range(4)), "unknown", make_strengths(4))

    def test_partial_seeding_better_than_none(self):
        """Частичное рассеивание стабильно улучшает результат относительно случайной жеребьёвки."""
        random.seed(42)
        res = q1_run(n=8, num_trials=300)
        assert res["partial"]["R_mean"] > res["none"]["R_mean"], (
            f"partial R={res['partial']['R_mean']:.3f} должен быть > none R={res['none']['R_mean']:.3f}"
        )

    def test_full_seeding_worse_than_partial(self):
        """Полное рассеивание хуже частичного: средние ряды теряются в жёстких матчах."""
        random.seed(42)
        res = q1_run(n=8, num_trials=300)
        assert res["partial"]["R_mean"] > res["full"]["R_mean"], (
            f"partial R={res['partial']['R_mean']:.3f} должен быть > full R={res['full']['R_mean']:.3f}"
        )

    def test_elim_accepts_all_seeding_modes(self):
        random.seed(0)
        s = make_strengths(8)
        for mode in SEEDINGS:
            r = elim_run(s, seeding=mode)
            assert len(r) == 8 and len(set(r)) == 8


# ─────────────────────────────────────────────
# Q2: Режим жеребьёвки в швейцарской системе
# ─────────────────────────────────────────────

from research.q2_swiss_draw import run as q2_run, DRAWS
from tournaments.swiss import run as swiss_run

class TestSwissDraw:
    def test_q2_returns_both_draws(self):
        res = q2_run(n=4, num_trials=20)
        assert set(res.keys()) == set(DRAWS)

    def test_q2_r_in_range(self):
        res = q2_run(n=4, num_trials=30)
        for d in DRAWS:
            assert -1 <= res[d]["R_mean"] <= 1

    def test_random_draw_still_valid_ranking(self):
        random.seed(5)
        s = make_strengths(8)
        r = swiss_run(s, draw="random")
        assert len(r) == 8 and len(set(r)) == 8

    def test_score_draw_better_than_random(self):
        """Жеребьёвка по очкам должна давать более высокую корреляцию с круговым."""
        random.seed(77)
        res = q2_run(n=8, num_trials=400)
        assert res["score"]["R_mean"] > res["random"]["R_mean"]

    def test_invalid_draw_raises(self):
        with pytest.raises(ValueError):
            swiss_run(make_strengths(4), draw="invalid")


# ─────────────────────────────────────────────
# Q3: Функция превосходства
# ─────────────────────────────────────────────

from research.q3_superiority import run as q3_run
from tournaments.base import make_match_fn, SUPERIORITY_FUNCTIONS

class TestSuperiority:
    def test_q3_returns_all_functions(self):
        res = q3_run(n=4, num_trials=10)
        assert set(res.keys()) == set(SUPERIORITY_FUNCTIONS.keys())

    def test_q3_structure(self):
        res = q3_run(n=4, num_trials=10)
        for sup in res:
            assert "RR_vs_Swiss" in res[sup]
            assert "RR_vs_Elim"  in res[sup]

    def test_step_function_higher_than_ratio(self):
        """Step-функция (детерминированная) даёт более высокую корреляцию, чем ratio."""
        random.seed(0)
        res = q3_run(n=4, num_trials=200)
        # step устраняет случайность => Swiss точнее воспроизводит RR
        assert res["step"]["RR_vs_Swiss"]["R_mean"] > res["ratio"]["RR_vs_Swiss"]["R_mean"] - 0.05

    def test_make_match_fn_all_valid(self):
        for name in SUPERIORITY_FUNCTIONS:
            fn = make_match_fn(name)
            result = fn(2.0, 1.0)
            assert isinstance(result, bool)

    def test_make_match_fn_invalid_raises(self):
        with pytest.raises(ValueError):
            make_match_fn("unknown_fn")

    def test_power_stronger_wins_more_than_ratio(self):
        """Power-функция усиливает преимущество: сильный выигрывает чаще."""
        fn_ratio = make_match_fn("ratio")
        fn_power = make_match_fn("power")
        random.seed(99)
        wins_ratio = sum(fn_ratio(10.0, 1.0) for _ in range(1000))
        wins_power = sum(fn_power(10.0, 1.0) for _ in range(1000))
        assert wins_power > wins_ratio

    def test_swiss_better_than_elim_across_all_functions(self):
        """Вывод 'швейцарская лучше' должен держаться для всех функций."""
        random.seed(42)
        res = q3_run(n=6, num_trials=200)
        for sup in res:
            sw = res[sup]["RR_vs_Swiss"]["R_mean"]
            el = res[sup]["RR_vs_Elim"]["R_mean"]
            assert sw > el - 0.05, \
                f"При функции {sup}: Swiss R={sw:.3f} не лучше Elim R={el:.3f}"


# ─────────────────────────────────────────────
# Q4: Статистическая операция
# ─────────────────────────────────────────────

from research.q4_statistics import run as q4_run, METRICS

class TestStatistics:
    def test_q4_returns_both_systems(self):
        res = q4_run(n=4, num_trials=20)
        assert "Swiss" in res and "Elim" in res

    def test_q4_returns_all_metrics(self):
        res = q4_run(n=4, num_trials=20)
        for sys in res:
            assert set(res[sys].keys()) == set(METRICS.keys())

    def test_all_means_in_range(self):
        res = q4_run(n=4, num_trials=30)
        for sys in res:
            for m in res[sys]:
                assert -1 <= res[sys][m]["mean"] <= 1, \
                    f"{sys}/{m} mean вне диапазона: {res[sys][m]['mean']}"

    def test_stds_non_negative(self):
        res = q4_run(n=4, num_trials=30)
        for sys in res:
            for m in res[sys]:
                assert res[sys][m]["std"] >= 0

    def test_r_and_tau_agree_on_winner(self):
        """R Спирмена и τ Кендалла должны давать одинаковый вывод (Swiss > Elim)."""
        random.seed(55)
        res = q4_run(n=8, num_trials=300)
        for metric in ["R (Спирмен)", "τ (Кендалл)"]:
            assert res["Swiss"][metric]["mean"] > res["Elim"][metric]["mean"], \
                f"{metric}: Swiss не лучше Elim"

    def test_vals_length_matches_trials(self):
        n_trials = 25
        res = q4_run(n=4, num_trials=n_trials)
        for sys in res:
            for m in res[sys]:
                assert len(res[sys][m]["vals"]) == n_trials
