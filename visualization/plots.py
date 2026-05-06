"""
Модуль визуализации результатов турниров.

Все графики снабжены подробными аннотациями, чтобы человек,
видящий их впервые, понял, что изображено, без дополнительных пояснений.
"""

import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D

# ── Цветовая схема ────────────────────────────────────────────────
BG      = "#0d1117"
PANEL   = "#161b22"
GRID    = "#21262d"
TEXT    = "#e6edf3"
MUTED   = "#8b949e"

COLORS = {
    "RR_vs_Swiss": "#58a6ff",   # голубой
    "RR_vs_Elim":  "#f78166",   # красно-оранжевый
    "Swiss_vs_Elim": "#3fb950", # зелёный
}
MARKERS = {
    "RR_vs_Swiss": "o",
    "RR_vs_Elim":  "s",
    "Swiss_vs_Elim": "^",
}
LINES = {
    "RR_vs_Swiss": "-",
    "RR_vs_Elim":  "--",
    "Swiss_vs_Elim": ":",
}

# Короткие метки для легенды
SHORT_LABELS = {
    "RR_vs_Swiss":   "Круговой vs Швейцарская",
    "RR_vs_Elim":    "Круговой vs Выбывание",
    "Swiss_vs_Elim": "Швейцарская vs Выбывание",
}


def _style_ax(ax, title: str, xlabel: str = "", ylabel: str = "") -> None:
    """Единый стиль для осей."""
    ax.set_facecolor(PANEL)
    ax.set_title(title, color=TEXT, fontsize=11, pad=10, fontweight="bold")
    ax.set_xlabel(xlabel, color=MUTED, fontsize=9)
    ax.set_ylabel(ylabel, color=MUTED, fontsize=9)
    ax.tick_params(colors=MUTED, labelsize=8)
    for sp in ax.spines.values():
        sp.set_color(GRID)
    ax.grid(True, color=GRID, linewidth=0.6, linestyle="-")


def _legend_handles() -> list:
    """Единая легенда для всех графиков."""
    return [
        Line2D([0], [0], color=COLORS[k], marker=MARKERS[k],
               linestyle=LINES[k], linewidth=2, markersize=6, label=SHORT_LABELS[k])
        for k in SHORT_LABELS
    ]


# ─────────────────────────────────────────────────────────────────
# График 1. R и M в зависимости от числа участников
# ─────────────────────────────────────────────────────────────────

def plot_trends(n_values: list[int],
                all_summaries: dict,
                ax_r: plt.Axes,
                ax_m: plt.Axes) -> None:
    """
    Два графика: как меняются средние R и M при росте числа участников.

    Помогает ответить: «становится ли система точнее с ростом турнира?»
    """
    for key in SHORT_LABELS:
        means_r = [all_summaries[n][key].R_mean for n in n_values]
        stds_r  = [all_summaries[n][key].R_std  for n in n_values]
        means_m = [all_summaries[n][key].M_mean for n in n_values]
        stds_m  = [all_summaries[n][key].M_std  for n in n_values]
        players = [2 * n for n in n_values]

        kw = dict(color=COLORS[key], linewidth=2,
                  marker=MARKERS[key], markersize=6,
                  linestyle=LINES[key], capsize=4)

        ax_r.errorbar(players, means_r, yerr=stds_r, **kw)
        ax_m.errorbar(players, means_m, yerr=stds_m, **kw)

    # ── Подписи осей и аннотации ──
    _style_ax(ax_r,
              title="Корреляция Спирмена R\n(насколько совпадает полный порядок мест)",
              xlabel="Число участников турнира",
              ylabel="R  (−1 = инверсия, 0 = случайно, +1 = идеально)")
    ax_r.set_ylim(-0.05, 1.05)
    ax_r.axhline(1.0, color=MUTED, linewidth=0.8, linestyle="--", alpha=0.4)
    ax_r.axhline(0.0, color=MUTED, linewidth=0.8, linestyle="--", alpha=0.4)
    ax_r.text(min(players) * 1.02, 1.02, "идеальное совпадение",
              color=MUTED, fontsize=7, va="bottom")
    ax_r.text(min(players) * 1.02, 0.02, "случайный рейтинг",
              color=MUTED, fontsize=7, va="bottom")
    ax_r.legend(handles=_legend_handles(), facecolor=PANEL,
                labelcolor=TEXT, fontsize=8, loc="lower right")

    _style_ax(ax_m,
              title="Совпадение верхней половины M\n(те же ли игроки попали в топ?)",
              xlabel="Число участников турнира",
              ylabel="M  (0 = никого общего, 1 = топ совпал полностью)")
    ax_m.set_ylim(0.3, 1.05)
    ax_m.axhline(1.0, color=MUTED, linewidth=0.8, linestyle="--", alpha=0.4)
    ax_m.axhline(0.5, color=MUTED, linewidth=0.8, linestyle="--", alpha=0.4)
    ax_m.text(min(players) * 1.02, 1.02, "идеальное совпадение",
              color=MUTED, fontsize=7, va="bottom")
    ax_m.text(min(players) * 1.02, 0.52, "случайное угадывание",
              color=MUTED, fontsize=7, va="bottom")
    ax_m.legend(handles=_legend_handles(), facecolor=PANEL,
                labelcolor=TEXT, fontsize=8, loc="lower right")


# ─────────────────────────────────────────────────────────────────
# График 2. Распределения R и M для фиксированного n
# ─────────────────────────────────────────────────────────────────

def plot_distributions(summary: dict, n_fixed: int,
                       axes: list[plt.Axes]) -> None:
    """
    Гистограммы распределений R и M для одного значения n.

    Показывает не только среднее, но и разброс — насколько
    стабильны результаты разных турнирных систем.
    """
    keys = list(SHORT_LABELS.keys())
    total = 2 * n_fixed

    for ax, key in zip(axes, keys):
        r_vals = np.array(summary[key].R_vals)
        m_vals = np.array(summary[key].M_vals)

        ax.hist(r_vals, bins=30, alpha=0.85, color=COLORS[key],
                label=f"R  (среднее={r_vals.mean():.2f})", density=True)
        ax.hist(m_vals, bins=20, alpha=0.55, color="#ffffff",
                label=f"M  (среднее={m_vals.mean():.2f})", density=True)

        # Вертикальные линии средних
        ax.axvline(r_vals.mean(), color=COLORS[key], linewidth=2, linestyle="--")
        ax.axvline(m_vals.mean(), color="#ffffff", linewidth=2, linestyle="--")

        _style_ax(ax,
                  title=f"{SHORT_LABELS[key]}\n({len(r_vals)} опытов, {total} участников)",
                  xlabel="Значение статистики (R или M)",
                  ylabel="Плотность")
        ax.legend(facecolor=PANEL, labelcolor=TEXT, fontsize=8)
        ax.set_xlim(-0.1, 1.1)




# ─────────────────────────────────────────────────────────────────
# График 3. Итоговое сравнение: швейцарская vs выбывание
# ─────────────────────────────────────────────────────────────────

def plot_winner_comparison(n_values: list[int],
                           all_summaries: dict,
                           ax: plt.Axes) -> None:
    """
    Столбчатый график-«ответ»: какая система точнее воспроизводит
    круговой турнир? Визуально даёт прямой вывод.
    """
    players = [2 * n for n in n_values]
    r_swiss = [all_summaries[n]["RR_vs_Swiss"].R_mean for n in n_values]
    r_elim  = [all_summaries[n]["RR_vs_Elim"].R_mean  for n in n_values]

    x = np.arange(len(players))
    w = 0.35

    bars_sw = ax.bar(x - w/2, r_swiss, w, label="Швейцарская система",
                     color=COLORS["RR_vs_Swiss"], alpha=0.9)
    bars_el = ax.bar(x + w/2, r_elim,  w, label="Немедленное выбывание",
                     color=COLORS["RR_vs_Elim"], alpha=0.9)

    # Подписи значений над столбиками
    for bar in (*bars_sw, *bars_el):
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 0.01,
                f"{h:.2f}", ha="center", va="bottom", color=TEXT, fontsize=7)

    ax.set_xticks(x)
    ax.set_xticklabels([f"{p} уч." for p in players])
    _style_ax(ax,
              title="Какая система точнее повторяет круговой турнир?\n"
                    "(корреляция R с круговым — чем выше, тем лучше)",
              xlabel="Число участников",
              ylabel="R по сравнению с круговым")
    ax.set_ylim(0, 0.85)
    ax.legend(facecolor=PANEL, labelcolor=TEXT, fontsize=9)

    # Стрелка-вывод (формируется по фактическим данным, а не жёстко)
    if r_swiss[-1] > r_elim[-1]:
        winner_label = "Швейцарская\nсистема точнее"
        winner_color = COLORS["RR_vs_Swiss"]
        winner_y     = r_swiss[-1]
        winner_x_off = -w / 2
    elif r_elim[-1] > r_swiss[-1]:
        winner_label = "Немедленное\nвыбывание точнее"
        winner_color = COLORS["RR_vs_Elim"]
        winner_y     = r_elim[-1]
        winner_x_off = w / 2
    else:
        winner_label = "Системы сравнимы"
        winner_color = MUTED
        winner_y     = max(r_swiss[-1], r_elim[-1])
        winner_x_off = 0.0

    ax.annotate(winner_label,
                xy=(x[-1] + winner_x_off, winner_y),
                xytext=(x[-1] + winner_x_off - 1.2, winner_y + 0.12),
                arrowprops=dict(arrowstyle="->", color=winner_color, lw=1.5),
                color=winner_color, fontsize=9, fontweight="bold")


# ─────────────────────────────────────────────────────────────────
# Сборная функция: строит полный отчёт
# ─────────────────────────────────────────────────────────────────

def build_report(n_values: list[int],
                 all_summaries: dict,
                 n_fixed: int | None = None,
                 save_path: str | None = None) -> None:
    """
    Создаёт итоговый многопанельный отчёт из 6 графиков:

    Строка 1: R(n) и M(n) — как меняется точность с ростом турнира
    Строка 2: гистограммы R и M для трёх пар (фикс. n)
    Строка 3: итоговый столбчатый ответ «кто точнее»
    """
    if n_fixed is None:
        n_fixed = n_values[len(n_values) // 2]

    fig = plt.figure(figsize=(18, 17))
    fig.patch.set_facecolor(BG)

    gs = gridspec.GridSpec(3, 3, figure=fig,
                           hspace=0.75, wspace=0.40,
                           top=0.91, bottom=0.07,
                           left=0.06, right=0.97)

    # ── Строка 1: тренды R и M ──
    ax_r = fig.add_subplot(gs[0, :2])
    ax_m = fig.add_subplot(gs[0, 2])
    plot_trends(n_values, all_summaries, ax_r, ax_m)

    # ── Строка 2: гистограммы ──
    dist_axes = [fig.add_subplot(gs[1, col]) for col in range(3)]
    plot_distributions(all_summaries[n_fixed], n_fixed, dist_axes)

    # ── Строка 3: итоговое сравнение ──
    ax_win = fig.add_subplot(gs[2, :])
    plot_winner_comparison(n_values, all_summaries, ax_win)

    # ── Общий заголовок ──
    fig.suptitle(
        "Сравнение систем проведения турниров\n"
        "Круговой  ·  Швейцарская  ·  Немедленное выбывание",
        color=TEXT, fontsize=15, fontweight="bold",
        y=0.975,
    )

    # ── Пояснительный текст внизу ──
    caption = (
        "R (корреляция Спирмена) — насколько совпадает полный порядок мест во всём рейтинге.  "
        "M (совпадение топ-половин) — одни ли те же игроки оказались в верхней половине.  "
        "Оба показателя: чем ближе к 1, тем лучше система воспроизводит результат кругового турнира."
    )
    fig.text(0.5, 0.005, caption,
             ha="center", color=MUTED, fontsize=8,
             wrap=True, style="italic")

    if save_path is None:
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        outputs_dir = os.path.join(project_root, "outputs")
        os.makedirs(outputs_dir, exist_ok=True)
        save_path = os.path.join(outputs_dir, "tournament_results.png")

    plt.savefig(save_path, dpi=150, bbox_inches="tight", facecolor=BG)
    print(f"  📈 График сохранён: {save_path}")
    plt.close(fig)
