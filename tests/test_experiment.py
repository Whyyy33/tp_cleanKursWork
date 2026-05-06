"""Тесты модуля эксперимента."""

import pytest
from experiment import run, PAIRS


class TestRunExperiment:
    def test_returns_all_keys(self):
        results = run(n=4, num_trials=10)
        expected_keys = {f"{t1}_vs_{t2}" for t1, t2, _ in PAIRS}
        assert set(results.keys()) == expected_keys

    def test_r_in_valid_range(self):
        results = run(n=4, num_trials=50)
        for key, stats in results.items():
            assert -1.0 <= stats.R_mean <= 1.0, \
                f"R_mean вне диапазона для {key}: {stats.R_mean}"

    def test_m_in_valid_range(self):
        results = run(n=4, num_trials=50)
        for key, stats in results.items():
            assert 0.0 <= stats.M_mean <= 1.0, \
                f"M_mean вне диапазона для {key}: {stats.M_mean}"

    def test_std_is_non_negative(self):
        results = run(n=4, num_trials=20)
        for stats in results.values():
            assert stats.R_std >= 0
            assert stats.M_std >= 0

    def test_vals_length_matches_trials(self):
        num_trials = 30
        results = run(n=4, num_trials=num_trials)
        for stats in results.values():
            assert len(stats.R_vals) == num_trials
            assert len(stats.M_vals) == num_trials

    def test_rr_vs_swiss_better_than_rr_vs_elim(self):
        """
        Швейцарская система должна коррелировать с круговым
        выше, чем система выбывания — устойчивый результат.
        """
        import random; random.seed(123)
        results = run(n=8, num_trials=500)
        r_sw = results["RR_vs_Swiss"].R_mean
        r_el = results["RR_vs_Elim"].R_mean
        assert r_sw > r_el, \
            f"Ожидалось R(Swiss) > R(Elim), получено {r_sw:.3f} <= {r_el:.3f}"

    def test_m_rr_vs_swiss_better_than_rr_vs_elim(self):
        import random; random.seed(77)
        results = run(n=8, num_trials=500)
        m_sw = results["RR_vs_Swiss"].M_mean
        m_el = results["RR_vs_Elim"].M_mean
        assert m_sw > m_el
