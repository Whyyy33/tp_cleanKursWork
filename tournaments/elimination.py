"""
Турнир с немедленным выбыванием (Single Elimination / Knock-out).

Поддерживает три режима жеребьёвки:
  - "none"    : полностью случайная жеребьёвка (baseline)
  - "partial" : верхняя половина посеяна на «сильную» сторону сетки,
                нижняя половина — случайно на «слабую»
  - "full"    : полное рассеивание — лучшие игроки максимально разведены
                по сетке, чтобы встретиться лишь в финале

Итоговый рейтинг: чем позже выбыл — тем выше место.
"""

import random
from .base import MatchFn, play_match


def _make_bracket(players: list[int], seeding: str,
                  strengths: list[float]) -> list[int]:
    """
    Формирует порядок игроков в сетке согласно режиму рассеивания.

    "none"    — случайное перемешивание.
    "partial" — топ-половина получает «лёгкую» сторону сетки (встречает
                слабых соперников в первых раундах).
    "full"    — классическое турнирное рассеивание: 1 vs 2n, 2 vs 2n-1, ...
                так сильнейшие не встретятся до финала.

    >>> import random; random.seed(0)
    >>> p = list(range(4))
    >>> s = [1, 2, 3, 4]
    >>> len(_make_bracket(p, "none", s)) == 4
    True
    >>> len(_make_bracket(p, "full", s)) == 4
    True
    """
    m = len(players)
    # Сортируем по силе (от слабого к сильному); индекс = позиция в рейтинге
    by_strength = sorted(players, key=lambda p: strengths[p])

    if seeding == "none":
        bracket = players[:]
        random.shuffle(bracket)
        return bracket

    if seeding == "partial":
        # Топ-половина идёт на одну сторону сетки, нижняя — на другую
        top    = by_strength[m // 2:][::-1]   # сильные (перевёрнуто → сильнейший первый)
        bottom = by_strength[:m // 2]
        random.shuffle(top)
        random.shuffle(bottom)
        # Чередуем: top[0], bottom[0], top[1], bottom[1], …
        bracket = []
        for t, b in zip(top, bottom):
            bracket.extend([t, b])
        return bracket

    if seeding == "full":
        # Классическое рассеивание: позиции [1,2n], [2,2n-1], …
        seeds = by_strength[::-1]   # seeds[0] — сильнейший
        size = 1
        while size < m:
            size *= 2
        bracket_pos = [None] * size
        # Заполняем позиции по стандартной схеме турнирной сетки
        order = [0]
        while len(order) < size:
            order = [x for pair in zip(order, [size - 1 - x for x in order])
                     for x in pair]
        for rank, pos in enumerate(order):
            if rank < len(seeds):
                bracket_pos[pos] = seeds[rank]
        bracket = [p for p in bracket_pos if p is not None]
        # Дополняем случайными, если размер сетки не степень двойки
        unseeded = [p for p in players if p not in bracket]
        random.shuffle(unseeded)
        bracket.extend(unseeded)
        return bracket[:m]

    raise ValueError(f"Неизвестный режим рассеивания: {seeding!r}")


def run(strengths: list[float],
        seeding: str = "none",
        match_fn: MatchFn | None = None) -> list[int]:
    """
    Проводит турнир с немедленным выбыванием.

    Args:
        strengths: список сил игроков.
        seeding:   режим рассеивания — "none", "partial" или "full".
        match_fn:  функция матча (по умолчанию ratio).

    Returns:
        Список игроков от лучшего к худшему.

    >>> import random; random.seed(0)
    >>> r = run([1, 2, 3, 4])
    >>> len(r) == 4 and len(set(r)) == 4
    True
    >>> r2 = run([1, 2, 3, 4], seeding="full")
    >>> len(r2) == 4 and len(set(r2)) == 4
    True
    """
    if match_fn is None:
        match_fn = play_match

    m = len(strengths)
    players = list(range(m))
    current = _make_bracket(players, seeding, strengths)

    elim_round: dict[int, int] = {}
    rnd = 0

    while len(current) > 1:
        rnd += 1
        next_round: list[int] = []
        for i in range(0, len(current) - 1, 2):
            a, b = current[i], current[i + 1]
            if match_fn(strengths[a], strengths[b]):
                next_round.append(a)
                elim_round[b] = rnd
            else:
                next_round.append(b)
                elim_round[a] = rnd
        if len(current) % 2 == 1:
            next_round.append(current[-1])
        current = next_round

    elim_round[current[0]] = rnd + 1
    return sorted(range(m), key=lambda x: (-elim_round[x], random.random()))
