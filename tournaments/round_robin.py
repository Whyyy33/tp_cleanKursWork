"""
Круговой турнир (Round-Robin).

Каждый игрок встречается с каждым ровно один раз.
Итоговый рейтинг строится по числу одержанных побед.

Число матчей: n*(n-1)/2 — самый точный, но дорогой формат.
"""

import random
from .base import MatchFn, play_match


def run(strengths: list[float],
        match_fn: MatchFn | None = None) -> list[int]:
    """
    Проводит круговой турнир.

    Args:
        strengths: список сил игроков (индекс = номер игрока).
        match_fn:  функция матча (по умолчанию ratio). Позволяет
                   проводить эксперимент с другой функцией превосходства,
                   единой для всех трёх турниров.

    Returns:
        Список номеров игроков, упорядоченных от лучшего к худшему.
        При ничьей по очкам — случайный порядок.

    >>> import random; random.seed(0)
    >>> ranking = run([1, 2, 3, 4])
    >>> len(ranking) == 4
    True
    >>> len(set(ranking)) == 4   # все игроки присутствуют ровно по одному разу
    True
    """
    if match_fn is None:
        match_fn = play_match

    m = len(strengths)
    wins = [0] * m

    for i in range(m):
        for j in range(i + 1, m):
            if match_fn(strengths[i], strengths[j]):
                wins[i] += 1
            else:
                wins[j] += 1

    # Сортировка по убыванию побед; случайный шум разрывает ничьи
    return sorted(range(m), key=lambda x: (-wins[x], random.random()))
