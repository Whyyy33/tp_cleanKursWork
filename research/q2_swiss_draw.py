"""
Вопрос 2: Как случайная жеребьёвка влияет на швейцарскую систему?

Сравниваем два режима:
  score  — классика: пары из игроков с одинаковым текущим счётом
  random — случайная жеребьёвка в каждом раунде (игнорирует очки)

Гипотеза: score-based pairing точнее повторяет результат кругового турнира,
поскольку постепенно разделяет сильных и слабых игроков.
"""

import numpy as np
from tournaments import round_robin, make_strengths
from tournaments.swiss import run as swiss_run
from stats import spearman_r, top_half_agreement

DRAWS = ["score", "random"]
DRAW_LABELS = {
    "score":  "По очкам (классика)",
    "random": "Случайная жеребьёвка",
}


def run(n: int, num_trials: int = 1000) -> dict:
    """
    Сравнивает два режима жеребьёвки в швейцарской системе.

    Returns:
        {draw: {"R_mean", "R_std", "M_mean", "M_std", "R_vals", "M_vals"}}

    >>> res = run(n=4, num_trials=20)
    >>> set(res.keys()) == {"score", "random"}
    True
    >>> 0 <= res["score"]["M_mean"] <= 1
    True
    """
    strengths = make_strengths(2 * n)
    raw: dict = {d: {"R": [], "M": []} for d in DRAWS}

    for _ in range(num_trials):
        rr = round_robin(strengths)
        for d in DRAWS:
            sw = swiss_run(strengths, draw=d)
            raw[d]["R"].append(spearman_r(rr, sw))
            raw[d]["M"].append(top_half_agreement(rr, sw))

    return {
        d: {
            "R_mean": float(np.mean(raw[d]["R"])),
            "R_std":  float(np.std(raw[d]["R"])),
            "M_mean": float(np.mean(raw[d]["M"])),
            "M_std":  float(np.std(raw[d]["M"])),
            "R_vals": raw[d]["R"],
            "M_vals": raw[d]["M"],
        }
        for d in DRAWS
    }
