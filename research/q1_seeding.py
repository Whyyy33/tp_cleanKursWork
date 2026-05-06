"""
Вопрос 1: Как рассеивание влияет на турниры с немедленным выбыванием?

Сравниваем три режима:
  none    — случайная жеребьёвка (baseline)
  partial — топ-половина посеяна на «лёгкую» сторону сетки
  full    — классическое рассеивание (лучшие разведены по сетке)

Гипотеза: рассеивание помогает сильным игрокам добраться до финала,
поэтому рейтинг выбывания лучше совпадает с круговым при full-seeding.
"""

import numpy as np
from tournaments import round_robin, make_strengths
from tournaments.elimination import run as elim_run
from stats import spearman_r, top_half_agreement

SEEDINGS = ["none", "partial", "full"]
SEEDING_LABELS = {
    "none":    "Без рассеивания",
    "partial": "Частичное рассеивание",
    "full":    "Полное рассеивание",
}


def run(n: int, num_trials: int = 1000) -> dict:
    """
    Сравнивает три режима рассеивания в плей-офф.

    Returns:
        {seeding: {"R_mean", "R_std", "M_mean", "M_std", "R_vals", "M_vals"}}

    >>> res = run(n=4, num_trials=20)
    >>> set(res.keys()) == {"none", "partial", "full"}
    True
    >>> 0 <= res["full"]["R_mean"] <= 1
    True
    """
    strengths = make_strengths(2 * n)
    raw: dict = {s: {"R": [], "M": []} for s in SEEDINGS}

    for _ in range(num_trials):
        rr = round_robin(strengths)
        for s in SEEDINGS:
            elim = elim_run(strengths, seeding=s)
            raw[s]["R"].append(spearman_r(rr, elim))
            raw[s]["M"].append(top_half_agreement(rr, elim))

    return {
        s: {
            "R_mean": float(np.mean(raw[s]["R"])),
            "R_std":  float(np.std(raw[s]["R"])),
            "M_mean": float(np.mean(raw[s]["M"])),
            "M_std":  float(np.std(raw[s]["M"])),
            "R_vals": raw[s]["R"],
            "M_vals": raw[s]["M"],
        }
        for s in SEEDINGS
    }
