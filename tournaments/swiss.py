"""
Швейцарская система (Swiss System).

Поддерживает два режима жеребьёвки:
  - "score"  : классический — пары формируются среди игроков с равным счётом
  - "random" : случайная жеребьёвка в каждом раунде (без учёта текущих очков)

Проводится ⌈log2(n)⌉ раундов. Повторные встречи запрещены в обоих режимах.
"""

import math
import random
from .base import MatchFn, play_match


def _build_pairs(order: list[int], played: set[tuple]) -> list[tuple[int, int]]:
    """
    Жадно строит пары из упорядоченного списка игроков.
    Не допускает повторных встреч.

    >>> _build_pairs([0, 1, 2, 3], set())
    [(0, 1), (2, 3)]
    >>> _build_pairs([0, 1, 2, 3], {(0, 1)})
    [(0, 2), (1, 3)]
    """
    paired = {p: False for p in order}
    pairs: list[tuple[int, int]] = []
    for i, p in enumerate(order):
        if paired[p]:
            continue
        for q in order[i + 1:]:
            if not paired[q]:
                key = (min(p, q), max(p, q))
                if key not in played:
                    pairs.append((p, q))
                    paired[p] = paired[q] = True
                    played.add(key)
                    break
    return pairs


def run(strengths: list[float],
        draw: str = "score",
        match_fn: MatchFn | None = None) -> list[int]:
    """
    Проводит турнир по швейцарской системе.

    Args:
        strengths: список сил игроков.
        draw:      режим жеребьёвки — "score" (по очкам) или "random".
        match_fn:  функция матча (по умолчанию ratio).

    Returns:
        Список игроков от лучшего к худшему по итоговому счёту.

    >>> import random; random.seed(0)
    >>> r = run([1, 2, 3, 4])
    >>> len(r) == 4 and len(set(r)) == 4
    True
    >>> r2 = run([1, 2, 3, 4], draw="random")
    >>> len(r2) == 4 and len(set(r2)) == 4
    True
    """
    if match_fn is None:
        match_fn = play_match
    if draw not in ("score", "random"):
        raise ValueError(f"Неизвестный режим жеребьёвки: {draw!r}")

    m = len(strengths)
    num_rounds = max(1, math.ceil(math.log2(m)))
    scores = [0] * m
    played: set[tuple] = set()

    for _ in range(num_rounds):
        if draw == "score":
            order = sorted(range(m), key=lambda x: (-scores[x], random.random()))
        else:  # random
            order = list(range(m))
            random.shuffle(order)

        pairs = _build_pairs(order, played)
        for a, b in pairs:
            if match_fn(strengths[a], strengths[b]):
                scores[a] += 1
            else:
                scores[b] += 1

    return sorted(range(m), key=lambda x: (-scores[x], random.random()))
