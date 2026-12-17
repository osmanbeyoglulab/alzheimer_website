from navigation.contact import contact_page
from navigation.datasets import dataset_page
from navigation.home import home_page
from navigation.download import download_page
from navigation.stats import stats_page
from navigation.tf import tf_page
from navigation.spatial import spatial_page
from utils.components import footer_style, footer
from utils.dataloaders import make_datacore
from PIL import Image

import streamlit as st
import hydralit_components as hc

st.set_page_config(
        page_title='Alzheimer website',
        initial_sidebar_state="expanded",
        layout= 'wide'
)

# def define_layout(max_width, padding_top='0rem', padding_right='0rem', padding_left='0rem', padding_bottom='0rem'):


#     st.markdown(
#         f"""
#         <style>
#             .appview-container .main .block-container{{
#                 max-width: {max_width};
#                 padding-top: {padding_top};
#                 padding-right: {padding_right};
#                 padding-left: {padding_left};
#                 padding-bottom: {padding_bottom};
#             }}
          
#         </style>
#         """,
#         unsafe_allow_html=True,
#     )


# define_layout(max_width='80%', padding_top='2rem', padding_right='0rem', padding_left='0rem', padding_bottom='0rem')


max_width_str = f"max-width: {100}%;"
st.markdown(f"""
        <style>
        .appview-container .main .block-container{{{max_width_str}}}
        </style>
        """,
        unsafe_allow_html=True,
    )

st.markdown("""
        <style>
               .block-container {
                    padding-top: 0rem;
                    padding-bottom: 0rem;
                    
                }
        </style>
        """, unsafe_allow_html=True)


Image.MAX_IMAGE_PIXELS = None

HOME = "Home"
DATASET = "Datasets"
TF = "Transcription factors"
SPATIAL = "Spatial transcriptome"
CONTACT = "Contact"
STATS = "Usage"
DOWNLOAD = "Download"


datacore =  make_datacore()()
ds = datacore.metadata

st.markdown(footer_style, unsafe_allow_html=True) ## Footer

tabs = [
    HOME,
    DATASET,
    TF,
    SPATIAL,
    STATS,
    CONTACT,
    DOWNLOAD
]

option_data = [
   {'icon': "🏠", 'label':HOME},
   {'icon':"💾",'label':DATASET},
   {'icon': "🔎", 'label':TF},
   {'icon': "🗺", 'label':SPATIAL},
   {'icon': "📞", 'label':CONTACT},
   {'icon': "📈", 'label':STATS},
   {'icon': "📥", 'label':DOWNLOAD},
   
]

over_theme = {'txc_inactive': 'black','menu_background':'white','txc_active':'white','option_active':'red'}
font_fmt = {'font-class':'h3','font-size':'50%'}

chosen_tab = hc.option_bar(
    option_definition=option_data,
    title='',
    key='PrimaryOptionx',
    override_theme=over_theme,
    horizontal_orientation=True)


if chosen_tab == HOME:
    home_page()
    
elif chosen_tab == CONTACT:
    contact_page()
    
elif chosen_tab == DATASET:
    dataset_page(ds, datacore)
    
elif chosen_tab == TF:
    tf_page(datacore)
    
elif chosen_tab == SPATIAL:
    spatial_page(datacore)
    
elif chosen_tab == STATS:
    stats_page()
    
elif chosen_tab == DOWNLOAD:
    download_page()


for i in range(6):
    st.markdown('#')
st.markdown(footer,unsafe_allow_html=True)
        
# st.markdown(icons, unsafe_allow_html=True)
