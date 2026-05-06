"""
Вопрос 3: Как влияет выбор функции превосходства на результаты турниров?

Сравниваем четыре модели вероятности победы:
  ratio    : P = sa / (sa + sb)            — стандартная линейная
  logistic : P = 1 / (1 + exp(-(sa−sb)))  — S-образная, мягкий переход
  power    : P = sa² / (sa² + sb²)        — квадратичная, сильный побеждает ещё чаще
  step     : P = 1 если sa>sb, иначе 0    — детерминированная (нет случайности)

Ключевой вопрос: меняется ли вывод «швейцарская лучше выбывания»
при разных функциях превосходства?
"""

import numpy as np
from tournaments import make_strengths
from tournaments.base import make_match_fn, SUPERIORITY_FUNCTIONS, SUPERIORITY_LABELS
from tournaments.round_robin import run as rr_run
from tournaments.swiss import run as swiss_run
from tournaments.elimination import run as elim_run
from stats import spearman_r, top_half_agreement

SYSTEMS = ["RR", "Swiss", "Elim"]


def run(n: int, num_trials: int = 500) -> dict:
    """
    Для каждой функции превосходства сравнивает Swiss и Elim с RR.

    Returns:
        {superiority: {
            "RR_vs_Swiss": {"R_mean", "M_mean", ...},
            "RR_vs_Elim":  {"R_mean", "M_mean", ...},
        }}

    >>> res = run(n=4, num_trials=10)
    >>> "ratio" in res
    True
    >>> "RR_vs_Swiss" in res["ratio"]
    True
    """
    strengths = make_strengths(2 * n)
    result = {}

    for sup in SUPERIORITY_FUNCTIONS:
        fn = make_match_fn(sup)
        raw = {"RR_vs_Swiss": {"R": [], "M": []},
               "RR_vs_Elim":  {"R": [], "M": []}}

        for _ in range(num_trials):
            rr   = rr_run(strengths,    match_fn=fn)
            sw   = swiss_run(strengths, match_fn=fn)
            elim = elim_run(strengths,  match_fn=fn)

            raw["RR_vs_Swiss"]["R"].append(spearman_r(rr, sw))
            raw["RR_vs_Swiss"]["M"].append(top_half_agreement(rr, sw))
            raw["RR_vs_Elim"]["R"].append(spearman_r(rr, elim))
            raw["RR_vs_Elim"]["M"].append(top_half_agreement(rr, elim))

        result[sup] = {
            pair: {
                "R_mean": float(np.mean(raw[pair]["R"])),
                "R_std":  float(np.std(raw[pair]["R"])),
                "M_mean": float(np.mean(raw[pair]["M"])),
                "M_std":  float(np.std(raw[pair]["M"])),
                "R_vals": raw[pair]["R"],
                "M_vals": raw[pair]["M"],
            }
            for pair in raw
        }

    return result
