"""
Модуль проведения экспериментов.

Запускает num_trials турниров для 2n игроков и собирает
статистики R и M для каждой пары турнирных систем.
"""

import numpy as np
from collections import defaultdict
from typing import NamedTuple

from tournaments import round_robin, swiss, elimination, make_strengths
from stats import spearman_r, top_half_agreement


# Пары турниров, которые сравниваются между собой
PAIRS: list[tuple[str, str, str]] = [
    ("RR",    "Swiss", "Круговой  vs  Швейцарская"),
    ("RR",    "Elim",  "Круговой  vs  Выбывание"),
    ("Swiss", "Elim",  "Швейцарская  vs  Выбывание"),
]


class PairStats(NamedTuple):
    """Агрегированные статистики для одной пары турниров."""
    label:  str
    R_mean: float
    R_std:  float
    M_mean: float
    M_std:  float
    R_vals: list[float]
    M_vals: list[float]


def run(n: int, num_trials: int = 2000) -> dict[str, PairStats]:
    """
    Проводит num_trials независимых экспериментов для 2n игроков.

    В каждом эксперименте все три турнира разыгрываются на одном
    и том же наборе сил игроков, после чего вычисляются R и M
    для каждой пары классификаций.

    Args:
        n:          половина числа участников (участников = 2n).
        num_trials: сколько раз повторить эксперимент.

    Returns:
        Словарь {ключ_пары: PairStats} со средними значениями и
        полными распределениями R и M.

    >>> results = run(n=4, num_trials=10)
    >>> "RR_vs_Swiss" in results
    True
    >>> 0 <= results["RR_vs_Swiss"].M_mean <= 1
    True
    """
    strengths = make_strengths(2 * n)
    raw_R: dict[str, list[float]] = defaultdict(list)
    raw_M: dict[str, list[float]] = defaultdict(list)

    for _ in range(num_trials):
        results = {
            "RR":    round_robin(strengths),
            "Swiss": swiss(strengths),
            "Elim":  elimination(strengths),
        }
        for t1, t2, _ in PAIRS:
            key = f"{t1}_vs_{t2}"
            raw_R[key].append(spearman_r(results[t1], results[t2]))
            raw_M[key].append(top_half_agreement(results[t1], results[t2]))

    return {
        f"{t1}_vs_{t2}": PairStats(
            label=label,
            R_mean=float(np.mean(raw_R[f"{t1}_vs_{t2}"])),
            R_std= float(np.std( raw_R[f"{t1}_vs_{t2}"])),
            M_mean=float(np.mean(raw_M[f"{t1}_vs_{t2}"])),
            M_std= float(np.std( raw_M[f"{t1}_vs_{t2}"])),
            R_vals=raw_R[f"{t1}_vs_{t2}"],
            M_vals=raw_M[f"{t1}_vs_{t2}"],
        )
        for t1, t2, label in PAIRS
    }
