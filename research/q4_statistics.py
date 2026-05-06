"""
Вопрос 4: Какая статистическая операция лучше подходит для оценки турниров?

Сравниваем три метрики:
  R  — ранговая корреляция Спирмена: учитывает ВЕСЬ порядок мест
  M  — совпадение верхней половины: бинарная, смотрит только на «кто попал в топ»
  τ  — коэффициент ранговой корреляции Кендалла: альтернатива Спирмену,
       считает число «правильных» и «инверсионных» пар

Ключевые вопросы:
  - Дают ли R и τ одинаковые выводы?
  - Когда M расходится с R — что важнее для практики?
  - Насколько стабильна (мала дисперсия) каждая метрика?
"""

import numpy as np
from scipy.stats import kendalltau
from tournaments import round_robin, make_strengths
from tournaments.swiss import run as swiss_run
from tournaments.elimination import run as elim_run
from stats import spearman_r, top_half_agreement


def _kendall_tau(r1: list[int], r2: list[int]) -> float:
    """Коэффициент корреляции Кендалла между двумя ранжированиями."""
    m = len(r1)
    pos1 = [0] * m
    pos2 = [0] * m
    for pos, p in enumerate(r1): pos1[p] = pos
    for pos, p in enumerate(r2): pos2[p] = pos
    tau, _ = kendalltau(pos1, pos2)
    return float(tau)


METRICS = {
    "R (Спирмен)":      spearman_r,
    "τ (Кендалл)":      _kendall_tau,
    "M (топ-половина)": top_half_agreement,
}


def run(n: int, num_trials: int = 1000) -> dict:
    """
    Вычисляет все три метрики для Swiss и Elim относительно RR.

    Returns:
        {system: {metric_name: {"mean", "std", "vals"}}}

    >>> res = run(n=4, num_trials=20)
    >>> "Swiss" in res and "Elim" in res
    True
    >>> "R (Спирмен)" in res["Swiss"]
    True
    """
    strengths = make_strengths(2 * n)
    systems = {"Swiss": swiss_run, "Elim": elim_run}
    raw: dict = {sys: {m: [] for m in METRICS} for sys in systems}

    for _ in range(num_trials):
        rr = round_robin(strengths)
        for sys_name, sys_fn in systems.items():
            ranking = sys_fn(strengths)
            for metric_name, metric_fn in METRICS.items():
                raw[sys_name][metric_name].append(metric_fn(rr, ranking))

    return {
        sys: {
            m: {
                "mean": float(np.mean(raw[sys][m])),
                "std":  float(np.std(raw[sys][m])),
                "vals": raw[sys][m],
            }
            for m in METRICS
        }
        for sys in systems
    }
