"""
Базовые утилиты для проведения матчей.

Поддерживаются четыре модели превосходства (функции победы):
  - "ratio"    : P = sa / (sa + sb)           — стандартная (по умолчанию)
  - "logistic" : P = 1 / (1 + exp(-(sa-sb)))  — S-образная, мягкий переход
  - "power"    : P = sa² / (sa² + sb²)        — квадратичная, сильный побеждает чаще
  - "step"     : P = 1 если sa>sb, 0.5 если =  — детерминированная (без случайности)
"""

import math
import random
from typing import Callable

MatchFn = Callable[[float, float], bool]


def _p_ratio(sa: float, sb: float) -> float:
    return sa / (sa + sb)

def _p_logistic(sa: float, sb: float) -> float:
    return 1.0 / (1.0 + math.exp(-(sa - sb)))

def _p_power(sa: float, sb: float) -> float:
    return sa ** 2 / (sa ** 2 + sb ** 2)

def _p_step(sa: float, sb: float) -> float:
    if sa > sb: return 1.0
    if sa < sb: return 0.0
    return 0.5

SUPERIORITY_FUNCTIONS: dict[str, Callable[[float, float], float]] = {
    "ratio":    _p_ratio,
    "logistic": _p_logistic,
    "power":    _p_power,
    "step":     _p_step,
}

SUPERIORITY_LABELS: dict[str, str] = {
    "ratio":    "Ratio  P = sa/(sa+sb)",
    "logistic": "Logistic  P = σ(sa−sb)",
    "power":    "Power  P = sa²/(sa²+sb²)",
    "step":     "Step  P = 1 если sa>sb",
}


def make_match_fn(superiority: str = "ratio") -> MatchFn:
    """
    Возвращает функцию матча для выбранной модели превосходства.

    >>> fn = make_match_fn("ratio")
    >>> isinstance(fn(1.0, 2.0), bool)
    True
    >>> make_match_fn("unknown")
    Traceback (most recent call last):
        ...
    ValueError: Неизвестная функция превосходства: unknown
    """
    if superiority not in SUPERIORITY_FUNCTIONS:
        raise ValueError(f"Неизвестная функция превосходства: {superiority}")
    p_fn = SUPERIORITY_FUNCTIONS[superiority]
    def match_fn(sa: float, sb: float) -> bool:
        if sa <= 0 or sb <= 0:
            raise ValueError("Силы игроков должны быть положительными числами.")
        return random.random() < p_fn(sa, sb)
    return match_fn


# Функция по умолчанию для обратной совместимости
_ratio_match_fn = make_match_fn("ratio")

def play_match(strength_a: float, strength_b: float) -> bool:
    """
    Разыгрывает матч (модель ratio по умолчанию).
    P(a wins) = sa / (sa + sb).

    >>> random.seed(42)
    >>> play_match(10.0, 1.0)
    True
    >>> play_match(1.0, 1.0)
    True
    """
    return _ratio_match_fn(strength_a, strength_b)


def make_strengths(total_players: int) -> list[float]:
    """
    Генерирует список сил от 1 до total_players.

    >>> make_strengths(4)
    [1, 2, 3, 4]
    """
    if total_players < 2:
        raise ValueError("Должно быть не менее 2 игроков.")
    return list(range(1, total_players + 1))
