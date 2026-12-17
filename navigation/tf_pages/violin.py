"""Violin plots of residualized TF activity by AD stage, drawn on the fly from
data/TF_violins.csv (per-group summary + 50-point KDE) and data/TF_stats.csv
(pairwise comparisons).

The styling follows Jiahui's `plot_tf_violins` (20261207_Liu2025_AD_stage_diff_TF_violin_plot.ipynb)
so the figures match the PNGs she exported; the only difference is that the violin
outline comes from the precomputed KDE in the CSV instead of the raw residuals.
"""
import base64
from io import BytesIO
from itertools import combinations
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np
import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).resolve().parents[2] / 'data'

STAGE_ORDER = ['nonAD', 'earlyAD', 'lateAD']
STAGE_COLORS = {'nonAD': '#00E5EE', 'earlyAD': '#FF9900', 'lateAD': '#E41A1C'}

# (cutoff, label) pairs, checked from most to least stringent (same as the notebook).
SIG_THRESHOLDS = ((1e-4, '****'), (1e-3, '***'), (1e-2, '**'), (5e-2, '*'))

# Notebook defaults.
BRACKET_STEP = 0.09
LABEL_FONTSIZE = 12
Y_SCI_POWER = -5
TICK_FONTSIZE = 14
AXIS_LABEL_FONTSIZE = 16
TITLE_FONTSIZE = 16
LEGEND_FONTSIZE = 13
LEGEND_TITLE_FONTSIZE = 15

DISPLAY_WIDTH_PX = 450  # on-page width; the PNG itself is rendered at 300 dpi


@st.cache_data
def load_violins() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / 'TF_violins.csv')


@st.cache_data
def load_stats() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / 'TF_stats.csv')


def available_combinations() -> pd.DataFrame:
    """Unique (Region, CellType, TF) rows that have violin data."""
    return load_violins()[['Region', 'CellType', 'TF']].drop_duplicates()


def _p_to_label(p):
    if p is None or pd.isna(p):
        return None
    for cutoff, stars in SIG_THRESHOLDS:
        if p <= cutoff:
            return stars
    return 'ns'


def _draw_violin(ax, row, x, width, color):
    """Solid fill, black outline, thin range line, white median dot."""
    dens = np.array([float(d) for d in row['kde_density'].split(';')])
    ys = np.linspace(row['min'], row['max'], len(dens))
    half = dens / dens.max() * width / 2  # matplotlib scales the widest point to `width`
    ax.fill_betweenx(ys, x - half, x + half, facecolor=color, edgecolor='black',
                     linewidth=1.0, zorder=2)
    ax.vlines(x, row['min'], row['max'], color='black', linewidth=1.0, zorder=3)
    ax.scatter([x], [row['median']], s=36, facecolor='white', edgecolor='black',
               linewidth=1.0, zorder=5)


def _draw_sig_brackets(ax, positions, ranges, pvals, slot):
    y_min = min(lo for lo, _ in ranges.values())
    y_max = max(hi for _, hi in ranges.values())
    y_range = (y_max - y_min) if y_max > y_min else 1.0
    step = BRACKET_STEP * y_range
    tip = 0.015 * y_range
    inset = slot * 0.06
    overall_top = y_max
    base = y_max + 0.05 * y_range

    brackets = []
    for a, b in combinations(STAGE_ORDER, 2):
        if a not in positions or b not in positions:
            continue
        label = _p_to_label(pvals.get(frozenset((a, b))))
        if label is not None:
            brackets.append((positions[a], positions[b], label))

    # Shortest brackets first, each placed on the lowest level where it doesn't overlap.
    brackets.sort(key=lambda br: (br[1] - br[0], br[0]))
    levels = []
    for x1, x2, label in brackets:
        x1i, x2i = x1 + inset, x2 - inset
        for lvl, occupied in enumerate(levels):
            if all(x2i < lo or x1i > hi for lo, hi in occupied):
                occupied.append((x1i, x2i))
                break
        else:
            levels.append([(x1i, x2i)])
            lvl = len(levels) - 1

        y = base + lvl * step
        ax.plot([x1i, x1i, x2i, x2i], [y, y + tip, y + tip, y], color='black', linewidth=1.0, zorder=6)
        ax.text((x1i + x2i) / 2, y + tip, label, ha='center', va='bottom',
                fontsize=LABEL_FONTSIZE, zorder=6)
        overall_top = max(overall_top, y + tip + 0.6 * step)

    ax.set_ylim(top=overall_top + 0.02 * y_range)


@st.cache_data(max_entries=256)
def make_violin_png(region: str, cell_type: str, tf: str):
    """Render the figure for one region / cell type / TF; returns PNG bytes or None."""
    v = load_violins()
    v = v[(v.Region == region) & (v.CellType == cell_type) & (v.TF == tf)]
    if v.empty:
        return None
    s = load_stats()
    s = s[(s.Region == region) & (s.CellType == cell_type) & (s.TF == tf)]
    pvals = {}
    for comp, p in zip(s.comparison, s.pval_adj):
        parts = str(comp).split('_vs_')
        if len(parts) == 2:
            pvals.setdefault(frozenset(parts), p)

    n_stages = len(STAGE_ORDER)
    group_width = 0.8
    slot = group_width / n_stages
    violin_width = slot * 0.85
    offsets = (np.arange(n_stages) - (n_stages - 1) / 2) * slot

    fig, ax = plt.subplots(figsize=(6, 6))
    positions, ranges = {}, {}
    for j, stage in enumerate(STAGE_ORDER):
        rows = v[v.Pathology == stage]
        if rows.empty:
            continue
        row = rows.iloc[0]
        x = offsets[j]
        positions[stage] = x
        ranges[stage] = (row['min'], row['max'])
        _draw_violin(ax, row, x, violin_width, STAGE_COLORS[stage])

    if pvals:
        _draw_sig_brackets(ax, positions, ranges, pvals, slot)

    ax.set_xticks([0])
    ax.set_xticklabels([region])
    ax.set_xlim(-0.5, 0.5)

    ax.ticklabel_format(axis='y', style='sci', scilimits=(Y_SCI_POWER, Y_SCI_POWER), useOffset=False)
    ax.tick_params(axis='both', labelsize=TICK_FONTSIZE)
    ax.yaxis.get_offset_text().set_fontsize(TICK_FONTSIZE)

    handles = [Patch(facecolor=STAGE_COLORS[s_], edgecolor='black', label=s_)
               for s_ in STAGE_ORDER if s_ in positions]
    legend = ax.legend(handles=handles, title='AD Stage', bbox_to_anchor=(1.02, 1),
                       loc='upper left', frameon=False, fontsize=LEGEND_FONTSIZE)
    legend.get_title().set_fontsize(LEGEND_TITLE_FONTSIZE)
    legend.get_title().set_fontweight('bold')

    ax.set_title(f'Residualized Activity of {tf} in Cell Type: {cell_type}',
                 fontsize=TITLE_FONTSIZE, fontweight='bold')
    ax.set_xlabel('Brain Region', fontsize=AXIS_LABEL_FONTSIZE, fontweight='bold')
    ax.set_ylabel('Residualized TF Activity', fontsize=AXIS_LABEL_FONTSIZE, fontweight='bold')
    fig.tight_layout()

    buf = BytesIO()
    fig.savefig(buf, format='png', dpi=300, bbox_inches='tight')
    plt.close(fig)
    return buf.getvalue()


def display_violin_plot(region: str, cell_type: str, tf: str):
    png = make_violin_png(region, cell_type, tf)
    if png is None:
        st.warning(f'No violin data available for {tf} in {region} / {cell_type}.')
        return
    # Full-resolution PNG scaled by the browser so it stays sharp on high-DPI screens
    # (st.image(width=...) would downsample it on the server).
    b64 = base64.b64encode(png).decode()
    st.markdown(
        f'<img src="data:image/png;base64,{b64}" style="width:{DISPLAY_WIDTH_PX}px; max-width:100%; height:auto;" '
        f'alt="Residualized activity of {tf} in {cell_type}, {region}">',
        unsafe_allow_html=True)
