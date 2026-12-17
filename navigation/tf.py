import streamlit as st
from pathlib import Path
import base64
from navigation.tf_pages.activities import display_tf_activities
from navigation.tf_pages.litcovid import display_litcovid_data
from navigation.tf_pages.mrna import display_tf_target_data
from navigation.tf_pages.tf_protein_corr import display_tf_protein_corr_data
from texts.descriptions import Desc
from utils.api import litcov_search

from utils.components import display_ppi_data
import hydralit_components as hc
import pandas as pd
from io import BytesIO
from PIL import Image
import seaborn as sns
import matplotlib.pyplot as plt

import requests

tf_bar = {'txc_inactive': 'black','menu_background':'white','txc_active':'white','option_active':'blueviolet'}




def download_button(desc: str, data, fname: str, label: str = 'Download', format: str ='text/csv'):
    left_col, right_col = st.columns([2, 1])
    right_col.download_button(
        label=label,
        data=data,
        file_name=fname,
        mime=format,
    )
        
    left_col.write(desc)

def img_path2buffer(img_path: str):
    response = requests.get(img_path)
    img = Image.open(BytesIO(response.content))
    # img = Image.open(img_path)
    buf = BytesIO()
    img.save(buf, format='PNG')
    png = buf.getvalue()
    return png

    

    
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


VIOLIN_DIR = Path(__file__).resolve().parent.parent / 'data' / 'tf_violin'


def available_plots():
    """(region, cell_type, tf) for every violin plot named REGION_CELLTYPE_TF.png."""
    plots = set()
    for p in VIOLIN_DIR.glob('*_*_*.png'):
        region, cell_type, tf = p.stem.split('_', 2)
        plots.add((region, cell_type, tf))
    return plots


def display_violin_plot(region, cell_type, tf):
    img = VIOLIN_DIR / f'{region}_{cell_type}_{tf}.png'
    if img.exists():
        # Send the full-resolution PNG and scale it in the browser; st.image(width=...)
        # downsamples on the server, which looks blurry on high-DPI (Retina) screens.
        b64 = base64.b64encode(img.read_bytes()).decode()
        st.markdown(
            f'<img src="data:image/png;base64,{b64}" style="width:450px; max-width:100%; height:auto;" '
            f'alt="{tf} activity in {region} {cell_type}">',
            unsafe_allow_html=True)
    else:
        st.warning(f'No violin plot available for {tf} in {BRAIN_REGIONS[region]} ({region}) / {CELL_TYPES.get(cell_type, cell_type)} ({cell_type}).')



def tf_page(datacore):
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

    litcovdf = litcov_search(selected_tf)

    placeholder_tabs = ['TF-ligand', 'TF-receptor', 'TF-TF', 'TF-target gene']

    subtabs = [
        'TF activities', 
        *placeholder_tabs,
        f'Literature references ({len(litcovdf)})', 
        'PPI', 
        'Download'
    ]

    option_data2 = [
        {'icon': icon, 'label':label}
            for label, icon in zip(
                            subtabs, 
                            ['📈', '🧪', '📡', '🔗', '🎯', '📚','🔄', '📩']
                        )
    ]
    
    chosen_subtab = hc.option_bar(
        option_definition=option_data2,
        title='',
        key='Sub1',
        override_theme=tf_bar,
        horizontal_orientation=True)
    
    
    
    
    
    if chosen_subtab == 'TF activities':  
        display_violin_plot(region, cell_type, selected_tf)
        
        
                
    elif chosen_subtab in placeholder_tabs:
        st.info(f'{chosen_subtab} figures for {selected_tf} in {BRAIN_REGIONS[region]} ({region}) / {CELL_TYPES.get(cell_type, cell_type)} ({cell_type}) coming soon.')
        
    elif 'Literature references' in chosen_subtab:
        display_litcovid_data(litcovdf, selected_tf)
        
    elif chosen_subtab == 'PPI':
        display_ppi_data(selected_tf)
        
    elif chosen_subtab == 'Download':
        info = st.empty()
        info.info('⌛ Generating files')
        
        html_ppi, wiki_csv =  display_ppi_data(selected_tf, disabled = True)
        
        download_button(
                desc = 'Literature references\n', 
                label = 'Download as CSV', 
                data = litcovdf.to_csv(), 
                fname = f'{selected_tf}_litcovid_references.csv'
        )
        
        if html_ppi:
            download_button(
                    desc = f'{selected_tf} StringDB network\n', 
                    label = 'Download as HTML', 
                    data = html_ppi, 
                    fname = f'{selected_tf}_ppi.html'
            )
        
        info.success('Downloads ready!')
