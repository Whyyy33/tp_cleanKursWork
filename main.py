"""
Точка входа программы.

Запуск: python main.py
"""

import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import experiment
from visualization import build_report
from visualization.research_plots import build_research_report
import research.q1_seeding   as q1_mod
import research.q2_swiss_draw as q2_mod
import research.q3_superiority as q3_mod
import research.q4_statistics  as q4_mod

N_SERIES  = [4, 6, 8, 12, 16]
OUTPUTS   = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")


def print_table(n: int, summary: dict) -> None:
    total = 2 * n
    print(f"\n{'─'*64}")
    print(f"  Участников: {total}  (n={n})")
    print(f"{'─'*64}")
    print(f"  {'Пара':<36}  {'R (ср ± σ)':<20}  {'M (ср ± σ)'}")
    print(f"{'─'*64}")
    for key, st in summary.items():
        print(f"  {st.label:<36}  "
              f"{st.R_mean:+.4f} ± {st.R_std:.4f}   "
              f"{st.M_mean:.4f} ± {st.M_std:.4f}")
    print(f"{'─'*64}")
    sw = summary["RR_vs_Swiss"]
    el = summary["RR_vs_Elim"]
    print("\n  📊 Основной вывод:")
    for metric, val_sw, val_el in [("R", sw.R_mean, el.R_mean),
                                    ("M", sw.M_mean, el.M_mean)]:
        winner = "Швейцарская" if val_sw > val_el else "Выбывание"
        print(f"     [{metric}] Ближе к круговому: {winner:>14}  "
              f"(Δ={abs(val_sw-val_el):.4f})")


def run_main_experiment(n_input: int) -> None:
    NUM_TRIALS = 2000
    print(f"\n{'═'*64}")
    print(f"  ОСНОВНОЙ ЭКСПЕРИМЕНТ — {NUM_TRIALS} опытов, 2n={2*n_input} участников")
    print(f"{'═'*64}")
    t0 = time.time()
    summary = experiment.run(n_input, NUM_TRIALS)
    print_table(n_input, summary)
    print(f"\n  ⏱  {time.time()-t0:.1f} с")

    n_series = sorted(set(N_SERIES + [n_input]))
    print(f"\n  Собираю данные для основных графиков: n ∈ {n_series} ...")
    all_summaries = {}
    for nv in n_series:
        trials = 1000 if nv <= 8 else 500
        print(f"    n={nv:>2} ({2*nv:>3} уч., {trials} оп.)...", end="", flush=True)
        all_summaries[nv] = experiment.run(nv, trials)
        r_sw = all_summaries[nv]["RR_vs_Swiss"].R_mean
        r_el = all_summaries[nv]["RR_vs_Elim"].R_mean
        print(f"  R(Swiss)={r_sw:.3f}  R(Elim)={r_el:.3f}")

    build_report(n_series, all_summaries, n_fixed=n_input,
                 save_path=os.path.join(OUTPUTS, "main_results.png"))


def run_research(n_input: int) -> None:
    n = max(n_input, 8)   # минимум 16 участников для исследований
    print(f"\n{'═'*64}")
    print(f"  ИССЛЕДОВАТЕЛЬСКИЕ ВОПРОСЫ — 2n={2*n} участников")
    print(f"{'═'*64}")

    # ── Q1: Рассеивание ──
    print("\n  [Q1] Влияние рассеивания на выбывание...")
    t0 = time.time()
    q1 = q1_mod.run(n=n, num_trials=800)
    for s, d in q1.items():
        print(f"       {q1_mod.SEEDING_LABELS[s]:28}  R={d['R_mean']:.4f}  M={d['M_mean']:.4f}")
    best = max(q1, key=lambda s: q1[s]["R_mean"])
    print(f"  → Лучший режим рассеивания: {q1_mod.SEEDING_LABELS[best]}")
    print(f"  ⏱  {time.time()-t0:.1f} с")

    # ── Q2: Жеребьёвка в Swiss ──
    print("\n  [Q2] Влияние жеребьёвки на швейцарскую систему...")
    t0 = time.time()
    q2_n_values = [4, 6, 8, 12]
    q2_all = {}
    for nv in q2_n_values:
        q2_all[nv] = q2_mod.run(n=nv, num_trials=500)
    q2 = q2_all[min(n, max(q2_n_values))]
    for d, dd in q2.items():
        print(f"       {q2_mod.DRAW_LABELS[d]:30}  R={dd['R_mean']:.4f}  M={dd['M_mean']:.4f}")
    print(f"  → Классическая жеребьёвка по очкам точнее на "
          f"ΔR={q2['score']['R_mean']-q2['random']['R_mean']:+.4f}")
    print(f"  ⏱  {time.time()-t0:.1f} с")

    # ── Q3: Функция превосходства ──
    print("\n  [Q3] Влияние функции превосходства...")
    t0 = time.time()
    from tournaments.base import SUPERIORITY_LABELS
    q3 = q3_mod.run(n=n, num_trials=400)
    for sup, data in q3.items():
        sw = data["RR_vs_Swiss"]["R_mean"]
        el = data["RR_vs_Elim"]["R_mean"]
        print(f"       {SUPERIORITY_LABELS[sup]:36}  Swiss={sw:.3f}  Elim={el:.3f}  "
              f"{'✓ Swiss лучше' if sw > el else '✗ Elim лучше'}")
    print(f"  ⏱  {time.time()-t0:.1f} с")

    # ── Q4: Статистическая операция ──
    print("\n  [Q4] Сравнение статистических метрик...")
    t0 = time.time()
    q4 = q4_mod.run(n=n, num_trials=800)
    print(f"       {'Метрика':<22}  {'Swiss (ср±σ)':<20}  {'Elim (ср±σ)'}")
    for m in q4_mod.METRICS:
        sw = q4["Swiss"][m]
        el = q4["Elim"][m]
        print(f"       {m:<22}  {sw['mean']:.4f}±{sw['std']:.4f}          "
              f"{el['mean']:.4f}±{el['std']:.4f}")
    # Выбор лучшей метрики: наибольший разрыв Swiss−Elim + наименьшая дисперсия
    best_m = min(q4_mod.METRICS,
                 key=lambda m: q4["Swiss"][m]["std"] / max(
                     q4["Swiss"][m]["mean"] - q4["Elim"][m]["mean"], 0.001))
    print(f"  → Рекомендуемая метрика: {best_m} (наибольшая чувствительность)")
    print(f"  ⏱  {time.time()-t0:.1f} с")

    # ── Графики ──
    print("\n  Строю исследовательские графики...")
    build_research_report(q1, q2, q2_all, q2_n_values, q3, q4,
                          n=n, outputs_dir=OUTPUTS)


def main() -> None:
    try:
        n_input = int(input("Введите n  (число участников = 2n): "))
    except (ValueError, EOFError):
        n_input = 8

    os.makedirs(OUTPUTS, exist_ok=True)

    run_main_experiment(n_input)
    run_research(n_input)

    print(f"\n{'═'*64}")
    print(f"  Все результаты сохранены в: {OUTPUTS}/")
    print(f"{'═'*64}")
    print("  Готово! ✓\n")


if __name__ == "__main__":
    main()
