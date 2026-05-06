"""
Статистические метрики для сравнения двух ранжирований.

R — коэффициент ранговой корреляции Спирмена.
    Измеряет, насколько совпадает порядок всех игроков в обоих рейтингах.
    Диапазон: [-1, +1]. Чем ближе к 1, тем лучше совпадение.

M — доля совпадений верхних половин.
    Отвечает на вопрос: «одни и те же игроки попали в топ?»
    Диапазон: [0, 1]. 1.0 = верхняя половина совпала полностью.
"""

from scipy.stats import spearmanr


def spearman_r(ranking1: list[int], ranking2: list[int]) -> float:
    """
    Вычисляет ранговую корреляцию Спирмена между двумя ранжированиями.

    Args:
        ranking1: список игроков в порядке убывания результата (1-й — победитель).
        ranking2: аналогичный список из другого турнира.

    Returns:
        Коэффициент корреляции от -1 до +1.

    >>> spearman_r([0, 1, 2, 3], [0, 1, 2, 3])   # идеальное совпадение
    1.0
    >>> spearman_r([0, 1, 2, 3], [3, 2, 1, 0])   # полная инверсия
    -1.0
    >>> round(spearman_r([0, 1, 2, 3], [1, 0, 3, 2]), 4)
    0.6
    """
    m = len(ranking1)
    if m != len(ranking2):
        raise ValueError("Ранжирования должны быть одинаковой длины.")

    pos1 = [0] * m
    pos2 = [0] * m
    for pos, player in enumerate(ranking1):
        pos1[player] = pos
    for pos, player in enumerate(ranking2):
        pos2[player] = pos

    r, _ = spearmanr(pos1, pos2)
    return float(r)


def top_half_agreement(ranking1: list[int], ranking2: list[int]) -> float:
    """
    Доля игроков из верхней половины одного рейтинга,
    присутствующих в верхней половине другого.

    Args:
        ranking1: список игроков (1-й — победитель).
        ranking2: список игроков из другого турнира.

    Returns:
        Значение от 0 до 1. 1.0 — топ-половины совпали полностью.

    >>> top_half_agreement([0, 1, 2, 3], [0, 1, 2, 3])   # идеально
    1.0
    >>> top_half_agreement([0, 1, 2, 3], [2, 3, 0, 1])   # полное несовпадение
    0.0
    >>> top_half_agreement([0, 1, 2, 3], [0, 2, 1, 3])   # частичное
    0.5
    """
    m = len(ranking1)
    if m != len(ranking2):
        raise ValueError("Ранжирования должны быть одинаковой длины.")

    half = m // 2
    top1 = set(ranking1[:half])
    top2 = set(ranking2[:half])
    return len(top1 & top2) / half
