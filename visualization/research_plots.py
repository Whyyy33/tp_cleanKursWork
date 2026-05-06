"""
Визуализация четырёх исследовательских вопросов.
Каждый вопрос — отдельная функция, возвращающая Figure.
Все графики самодостаточны: человек без контекста поймёт, что изображено.
"""

import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.lines import Line2D

from research.q1_seeding    import SEEDING_LABELS
from research.q2_swiss_draw  import DRAW_LABELS
from tournaments.base        import SUPERIORITY_LABELS
from research.q4_statistics  import METRICS

# ── Стиль ────────────────────────────────────────────────────────
BG    = "#0d1117"
PANEL = "#161b22"
GRID  = "#21262d"
TEXT  = "#e6edf3"
MUTED = "#8b949e"

Q_COLORS = {
    # Q1 seeding
    "none":    "#8b949e",
    "partial": "#f0a050",
    "full":    "#58a6ff",
    # Q2 draw
    "score":  "#58a6ff",
    "random": "#f78166",
    # Q3 superiority
    "ratio":    "#58a6ff",
    "logistic": "#3fb950",
    "power":    "#f78166",
    "step":     "#d2a8ff",
    # Q4 metrics / systems
    "Swiss": "#58a6ff",
    "Elim":  "#f78166",
}

def _ax(ax, title, xlabel="", ylabel=""):
    ax.set_facecolor(PANEL)
    ax.set_title(title, color=TEXT, fontsize=10, pad=8, fontweight="bold")
    ax.set_xlabel(xlabel, color=MUTED, fontsize=8)
    ax.set_ylabel(ylabel, color=MUTED, fontsize=8)
    ax.tick_params(colors=MUTED, labelsize=8)
    for sp in ax.spines.values(): sp.set_color(GRID)
    ax.grid(True, color=GRID, linewidth=0.5)

def _fig(title: str, figsize=(16, 10)) -> tuple:
    fig = plt.figure(figsize=figsize)
    fig.patch.set_facecolor(BG)
    fig.suptitle(title, color=TEXT, fontsize=14, fontweight="bold", y=0.98)
    return fig


# ─────────────────────────────────────────────────────────────────
# Q1: Влияние рассеивания на выбывание
# ─────────────────────────────────────────────────────────────────

def plot_q1(results: dict, n: int, save_path: str) -> None:
    """
    Три панели:
    1. Столбчатый: средние R и M для трёх режимов рассеивания
    2. Гистограммы R — распределение по экспериментам
    3. Гистограммы M — то же для метрики M
    """
    fig = _fig(
        "Вопрос 1: Влияние рассеивания на точность турнира с выбыванием\n"
        f"(сравнение с круговым турниром, {2*n} участников)"
    )
    gs = gridspec.GridSpec(2, 3, figure=fig, hspace=0.55, wspace=0.38,
                           top=0.88, bottom=0.08, left=0.07, right=0.97)

    # ── Панель 1: сводные столбики R и M ──
    ax_bar = fig.add_subplot(gs[0, :2])
    seedings = list(results.keys())
    x = np.arange(len(seedings))
    w = 0.35
    bars_r = ax_bar.bar(x - w/2, [results[s]["R_mean"] for s in seedings], w,
                        color=[Q_COLORS[s] for s in seedings], alpha=0.9,
                        label="R (корреляция порядка)")
    bars_m = ax_bar.bar(x + w/2, [results[s]["M_mean"] for s in seedings], w,
                        color=[Q_COLORS[s] for s in seedings], alpha=0.5,
                        hatch="//", label="M (совпадение топ-половин)")
    for bar in (*bars_r, *bars_m):
        h = bar.get_height()
        ax_bar.text(bar.get_x() + bar.get_width()/2, h + 0.005,
                    f"{h:.3f}", ha="center", va="bottom", color=TEXT, fontsize=8)
    ax_bar.set_xticks(x)
    ax_bar.set_xticklabels([SEEDING_LABELS[s] for s in seedings], color=TEXT)
    ax_bar.set_ylim(0, 1.0)
    _ax(ax_bar,
        title="Средние R и M для разных режимов рассеивания\n"
              "(чем выше — тем точнее рейтинг совпадает с круговым турниром)",
        ylabel="Значение метрики")
    ax_bar.legend(facecolor=PANEL, labelcolor=TEXT, fontsize=8)
    ax_bar.axhline(1.0, color=MUTED, linewidth=0.7, linestyle="--", alpha=0.5)

    # ── Панель 2: легенда с пояснением ──
    ax_legend = fig.add_subplot(gs[0, 2])
    ax_legend.set_facecolor(PANEL)
    ax_legend.axis("off")
    explanation = (
        "Режимы рассеивания:\n\n"
        "Без рассеивания:\nигроки расставлены случайно.\nСильные могут встретиться\nуже в 1-м раунде.\n\n"
        "Частичное:\nтоп-половина — на «лёгкую»\nсторону сетки.\n\n"
        "Полное:\nлучшие максимально\nразведены по сетке;\nмогут встретиться\nтолько в финале."
    )
    ax_legend.text(0.05, 0.95, explanation, transform=ax_legend.transAxes,
                   color=TEXT, fontsize=8.5, va="top", linespacing=1.5,
                   bbox=dict(facecolor="#21262d", edgecolor=GRID, boxstyle="round,pad=0.5"))

    # ── Панели 3-5: гистограммы R для каждого режима ──
    for col, s in enumerate(seedings):
        ax = fig.add_subplot(gs[1, col])
        r_vals = np.array(results[s]["R_vals"])
        m_vals = np.array(results[s]["M_vals"])
        ax.hist(r_vals, bins=25, alpha=0.85, color=Q_COLORS[s],
                label=f"R = {r_vals.mean():.3f} ± {r_vals.std():.3f}", density=True)
        ax.hist(m_vals, bins=15, alpha=0.45, color="#ffffff",
                label=f"M = {m_vals.mean():.3f} ± {m_vals.std():.3f}", density=True)
        ax.axvline(r_vals.mean(), color=Q_COLORS[s], linewidth=2, linestyle="--")
        ax.axvline(m_vals.mean(), color="#ffffff",   linewidth=2, linestyle="--")
        _ax(ax, title=SEEDING_LABELS[s],
            xlabel="Значение метрики", ylabel="Плотность")
        ax.legend(facecolor=PANEL, labelcolor=TEXT, fontsize=7)
        ax.set_xlim(-0.1, 1.1)

    plt.savefig(save_path, dpi=130, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  📈 Q1 сохранён: {save_path}")


# ─────────────────────────────────────────────────────────────────
# Q2: Случайная жеребьёвка в швейцарской системе
# ─────────────────────────────────────────────────────────────────

def plot_q2(results: dict, n_values: list[int],
            all_results: dict, save_path: str) -> None:
    """
    Две панели:
    1. Тренд R и M по числу участников для обоих режимов
    2. Гистограммы при фиксированном n
    """
    n_fixed = n_values[len(n_values) // 2]
    fig = _fig(
        "Вопрос 2: Влияние режима жеребьёвки на швейцарскую систему\n"
        "(по очкам vs случайная — сравнение с круговым турниром)"
    )
    gs = gridspec.GridSpec(2, 2, figure=fig, hspace=0.55, wspace=0.38,
                           top=0.88, bottom=0.08, left=0.07, right=0.97)

    draws = list(DRAW_LABELS.keys())
    players_axis = [2 * n for n in n_values]

    # ── R по числу участников ──
    ax_r = fig.add_subplot(gs[0, 0])
    for d in draws:
        means = [all_results[n][d]["R_mean"] for n in n_values]
        stds  = [all_results[n][d]["R_std"]  for n in n_values]
        ax_r.errorbar(players_axis, means, yerr=stds,
                      color=Q_COLORS[d], marker="o", linewidth=2,
                      capsize=4, label=DRAW_LABELS[d])
    _ax(ax_r, title="Корреляция R при разных режимах жеребьёвки\n(чем выше — тем точнее)",
        xlabel="Число участников", ylabel="R")
    ax_r.set_ylim(0, 1.0)
    ax_r.legend(facecolor=PANEL, labelcolor=TEXT, fontsize=8)

    # ── M по числу участников ──
    ax_m = fig.add_subplot(gs[0, 1])
    for d in draws:
        means = [all_results[n][d]["M_mean"] for n in n_values]
        stds  = [all_results[n][d]["M_std"]  for n in n_values]
        ax_m.errorbar(players_axis, means, yerr=stds,
                      color=Q_COLORS[d], marker="s", linewidth=2,
                      linestyle="--", capsize=4, label=DRAW_LABELS[d])
    _ax(ax_m, title="Совпадение топ-половин M\n(одни ли игроки попали в лучшую половину?)",
        xlabel="Число участников", ylabel="M")
    ax_m.set_ylim(0, 1.0)
    ax_m.legend(facecolor=PANEL, labelcolor=TEXT, fontsize=8)

    # ── Гистограммы при n_fixed ──
    for col, d in enumerate(draws):
        ax = fig.add_subplot(gs[1, col])
        r_vals = np.array(results[d]["R_vals"])
        m_vals = np.array(results[d]["M_vals"])
        ax.hist(r_vals, bins=25, alpha=0.85, color=Q_COLORS[d],
                label=f"R = {r_vals.mean():.3f} ± {r_vals.std():.3f}", density=True)
        ax.hist(m_vals, bins=15, alpha=0.45, color="#ffffff",
                label=f"M = {m_vals.mean():.3f} ± {m_vals.std():.3f}", density=True)
        ax.axvline(r_vals.mean(), color=Q_COLORS[d], linewidth=2, linestyle="--")
        ax.axvline(m_vals.mean(), color="#ffffff",   linewidth=2, linestyle="--")
        _ax(ax, title=f"{DRAW_LABELS[d]}\n({2*n_fixed} участников)",
            xlabel="Значение метрики", ylabel="Плотность")
        ax.legend(facecolor=PANEL, labelcolor=TEXT, fontsize=7)
        ax.set_xlim(-0.1, 1.1)

    plt.savefig(save_path, dpi=130, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  📈 Q2 сохранён: {save_path}")


# ─────────────────────────────────────────────────────────────────
# Q3: Функция превосходства
# ─────────────────────────────────────────────────────────────────

def plot_q3(results: dict, n: int, save_path: str) -> None:
    """
    Для каждой функции превосходства — сравнение Swiss vs Elim по R и M.
    Вопрос: меняется ли вывод «швейцарская лучше» при разных моделях?
    """
    superiorities = list(results.keys())
    fig = _fig(
        "Вопрос 3: Влияние функции превосходства на результаты турниров\n"
        f"(меняется ли вывод «швейцарская лучше выбывания» при разных моделях победы? {2*n} участников)"
    )
    gs = gridspec.GridSpec(2, 2, figure=fig, hspace=0.55, wspace=0.38,
                           top=0.88, bottom=0.08, left=0.07, right=0.97)

    # ── R: Swiss vs Elim по функциям превосходства ──
    ax_r = fig.add_subplot(gs[0, :])
    x = np.arange(len(superiorities))
    w = 0.3
    r_sw = [results[s]["RR_vs_Swiss"]["R_mean"] for s in superiorities]
    r_el = [results[s]["RR_vs_Elim"]["R_mean"]  for s in superiorities]
    std_sw = [results[s]["RR_vs_Swiss"]["R_std"] for s in superiorities]
    std_el = [results[s]["RR_vs_Elim"]["R_std"]  for s in superiorities]
    ax_r.bar(x - w/2, r_sw, w, color=Q_COLORS["Swiss"], alpha=0.9,
             label="Швейцарская система", yerr=std_sw, capsize=4,
             error_kw={"color": TEXT, "linewidth": 1})
    ax_r.bar(x + w/2, r_el, w, color=Q_COLORS["Elim"],  alpha=0.9,
             label="Выбывание", yerr=std_el, capsize=4,
             error_kw={"color": TEXT, "linewidth": 1})
    for i, (sw, el) in enumerate(zip(r_sw, r_el)):
        ax_r.text(i - w/2, sw + std_sw[i] + 0.01, f"{sw:.2f}",
                  ha="center", va="bottom", color=Q_COLORS["Swiss"], fontsize=8)
        ax_r.text(i + w/2, el + std_el[i] + 0.01, f"{el:.2f}",
                  ha="center", va="bottom", color=Q_COLORS["Elim"],  fontsize=8)
    ax_r.set_xticks(x)
    ax_r.set_xticklabels([SUPERIORITY_LABELS[s] for s in superiorities], color=TEXT, fontsize=8)
    ax_r.set_ylim(0, 1.0)
    _ax(ax_r,
        title="Корреляция R с круговым турниром при разных функциях победы\n"
              "(синий = швейцарская, красный = выбывание; чем выше — тем точнее)",
        ylabel="R (корреляция с круговым)")
    ax_r.legend(facecolor=PANEL, labelcolor=TEXT, fontsize=9)

    # ── M по функциям ──
    ax_m = fig.add_subplot(gs[1, 0])
    m_sw = [results[s]["RR_vs_Swiss"]["M_mean"] for s in superiorities]
    m_el = [results[s]["RR_vs_Elim"]["M_mean"]  for s in superiorities]
    ax_m.bar(x - w/2, m_sw, w, color=Q_COLORS["Swiss"], alpha=0.9, label="Швейцарская")
    ax_m.bar(x + w/2, m_el, w, color=Q_COLORS["Elim"],  alpha=0.9, label="Выбывание")
    ax_m.set_xticks(x)
    ax_m.set_xticklabels([s for s in superiorities], color=TEXT, fontsize=8)
    ax_m.set_ylim(0, 1.0)
    _ax(ax_m, title="Совпадение топ-половин M\n(по функциям превосходства)",
        ylabel="M")
    ax_m.legend(facecolor=PANEL, labelcolor=TEXT, fontsize=8)

    # ── Разность (Swiss − Elim) — показывает устойчивость вывода ──
    ax_diff = fig.add_subplot(gs[1, 1])
    diff_r = [results[s]["RR_vs_Swiss"]["R_mean"] - results[s]["RR_vs_Elim"]["R_mean"]
              for s in superiorities]
    colors_diff = [Q_COLORS["Swiss"] if d > 0 else Q_COLORS["Elim"] for d in diff_r]
    ax_diff.bar(x, diff_r, color=colors_diff, alpha=0.9)
    ax_diff.axhline(0, color=MUTED, linewidth=1.2)
    for i, d in enumerate(diff_r):
        ax_diff.text(i, d + (0.005 if d >= 0 else -0.015), f"{d:+.3f}",
                     ha="center", va="bottom" if d >= 0 else "top",
                     color=TEXT, fontsize=8)
    ax_diff.set_xticks(x)
    ax_diff.set_xticklabels([s for s in superiorities], color=TEXT, fontsize=8)
    _ax(ax_diff,
        title="Преимущество швейцарской над выбыванием (R_Swiss − R_Elim)\n"
              "(синий = швейцарская лучше, красный = хуже)",
        ylabel="ΔR")

    plt.savefig(save_path, dpi=130, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  📈 Q3 сохранён: {save_path}")


# ─────────────────────────────────────────────────────────────────
# Q4: Выбор статистической операции
# ─────────────────────────────────────────────────────────────────

def plot_q4(results: dict, n: int, save_path: str) -> None:
    """
    Три метрики × две системы.
    Вопрос: дают ли R, τ и M одинаковые выводы?
    Дополнительно: сравнение стабильности (дисперсии) метрик.
    """
    metrics = list(METRICS.keys())
    systems = list(results.keys())

    fig = _fig(
        "Вопрос 4: Какая статистическая операция лучше?\n"
        f"Сравнение метрик R (Спирмен), τ (Кендалл) и M (топ-половина) — {2*n} участников"
    )
    gs = gridspec.GridSpec(2, 3, figure=fig, hspace=0.60, wspace=0.40,
                           top=0.88, bottom=0.08, left=0.07, right=0.97)

    # ── Строка 1: средние значения по метрикам ──
    ax_bar = fig.add_subplot(gs[0, :2])
    x = np.arange(len(metrics))
    w = 0.3
    for i, sys in enumerate(systems):
        offset = (i - 0.5) * w
        means = [results[sys][m]["mean"] for m in metrics]
        stds  = [results[sys][m]["std"]  for m in metrics]
        ax_bar.bar(x + offset, means, w,
                   color=Q_COLORS[sys], alpha=0.85, label=sys,
                   yerr=stds, capsize=4,
                   error_kw={"color": TEXT, "linewidth": 1})
        for j, (mean, std) in enumerate(zip(means, stds)):
            ax_bar.text(x[j] + offset, mean + std + 0.005,
                        f"{mean:.3f}", ha="center", va="bottom",
                        color=Q_COLORS[sys], fontsize=7.5)
    ax_bar.set_xticks(x)
    ax_bar.set_xticklabels(metrics, color=TEXT, fontsize=9)
    ax_bar.set_ylim(0, 1.1)
    ax_bar.axhline(1.0, color=MUTED, linewidth=0.7, linestyle="--", alpha=0.5)
    _ax(ax_bar,
        title="Средние значения трёх метрик для Swiss и Elim\n"
              "(чем выше — тем точнее система воспроизводит круговой турнир)",
        ylabel="Значение метрики")
    ax_bar.legend(facecolor=PANEL, labelcolor=TEXT, fontsize=9)

    # ── Стабильность: стандартное отклонение метрик ──
    ax_std = fig.add_subplot(gs[0, 2])
    for i, sys in enumerate(systems):
        offset = (i - 0.5) * w
        stds = [results[sys][m]["std"] for m in metrics]
        ax_std.bar(x + offset, stds, w, color=Q_COLORS[sys], alpha=0.85, label=sys)
    ax_std.set_xticks(x)
    ax_std.set_xticklabels(metrics, color=TEXT, fontsize=8)
    _ax(ax_std,
        title="Стабильность метрик (σ)\n(чем ниже σ — тем стабильнее оценка)",
        ylabel="Стандартное отклонение σ")
    ax_std.legend(facecolor=PANEL, labelcolor=TEXT, fontsize=8)

    # ── Строка 2: гистограммы распределений по метрикам ──
    for col, m in enumerate(metrics):
        ax = fig.add_subplot(gs[1, col])
        for sys in systems:
            vals = np.array(results[sys][m]["vals"])
            ax.hist(vals, bins=25, alpha=0.6, color=Q_COLORS[sys],
                    label=f"{sys}: {vals.mean():.3f}±{vals.std():.3f}",
                    density=True)
            ax.axvline(vals.mean(), color=Q_COLORS[sys], linewidth=2, linestyle="--")
        _ax(ax, title=m, xlabel="Значение", ylabel="Плотность")
        ax.legend(facecolor=PANEL, labelcolor=TEXT, fontsize=7)
        ax.set_xlim(-0.1, 1.1)

    plt.savefig(save_path, dpi=130, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  📈 Q4 сохранён: {save_path}")


# ─────────────────────────────────────────────────────────────────
# Сводный отчёт по всем вопросам
# ─────────────────────────────────────────────────────────────────

def build_research_report(q1, q2, q2_all, q2_n_values, q3, q4,
                           n: int, outputs_dir: str) -> None:
    os.makedirs(outputs_dir, exist_ok=True)
    plot_q1(q1, n, os.path.join(outputs_dir, "q1_seeding.png"))
    plot_q2(q2, q2_n_values, q2_all, os.path.join(outputs_dir, "q2_swiss_draw.png"))
    plot_q3(q3, n, os.path.join(outputs_dir, "q3_superiority.png"))
    plot_q4(q4, n, os.path.join(outputs_dir, "q4_statistics.png"))
