import streamlit as st
import hydralit_components as hc

from navigation.tf_pages.violin import available_combinations, display_violin_plot
from texts.descriptions import Desc

tf_bar = {'txc_inactive': 'black','menu_background':'white','txc_active':'white','option_active':'blueviolet'}

BRAIN_REGIONS = {
    'EC': 'Entorhinal cortex',
    'HC': 'Hippocampus',
    'TH': 'Anterior thalamus',
    'AG': 'Angular gyrus',
    'MTC': 'Midtemporal cortex',
    'PFC': 'Prefrontal cortex',
}

CELL_TYPES = {
    'Exc': 'Excitatory neurons',
    'Inh': 'Inhibitory neurons',
    'Oli': 'Oligodendrocytes',
    'OPC': 'Oligodendrocyte precursor cells',
    'Ast': 'Astrocytes',
    'Mic': 'Microglia/immune cells',
}

# Sub-tabs; only 'TF activities' has content for now.
SUBTABS = [
    ('TF activities', '📈'),
    ('TF-ligand', '🧪'),
    ('TF-receptor', '📡'),
    ('TF-TF', '🔗'),
    ('TF-target gene', '🎯'),
    ('Literature references', '📚'),
    ('PPI', '🔄'),
    ('Download', '📩'),
]


def available_plots():
    """(region, cell_type, tf) for every combination in data/TF_violins.csv."""
    return set(available_combinations().itertuples(index=False, name=None))


def tf_page():
    st.markdown(f'### Analysis by transcription factor')

    st.info(Desc.tf)
    aa, ba, ca = st.columns(3)

    region = aa.selectbox(
        f'Brain region ({len(BRAIN_REGIONS)})', list(BRAIN_REGIONS),
        format_func=lambda k: f'{BRAIN_REGIONS[k]} ({k})')
    plots = available_plots()

    region_cell_types = {ct for r, ct, _ in plots if r == region}
    cell_types = [ct for ct in CELL_TYPES if ct in region_cell_types] + sorted(region_cell_types - set(CELL_TYPES))
    cell_type = ba.selectbox(
        f'Cell Type ({len(cell_types)})', cell_types,
        format_func=lambda k: f'{CELL_TYPES[k]} ({k})' if k in CELL_TYPES else k)

    tfs = sorted({tf for r, ct, tf in plots if r == region and ct == cell_type})

    selected_tf = ca.selectbox(
        f'Transcription factor of interest ({len(tfs)})', tfs)

    if not cell_types:
        st.warning(f'No data available yet for {BRAIN_REGIONS[region]} ({region}).')
        return

    chosen_subtab = hc.option_bar(
        option_definition=[{'icon': icon, 'label': label} for label, icon in SUBTABS],
        title='',
        key='Sub1',
        override_theme=tf_bar,
        horizontal_orientation=True)

    if chosen_subtab == 'TF activities':
        display_violin_plot(region, cell_type, selected_tf)
