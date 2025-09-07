# dashboard.py

import streamlit as st
import pandas as pd
import plotly.express as px
from aura_agent import run_analysis # Import the main function
import config # To display the brand being tracked

#  Dashboard UI Configuration 
st.set_page_config(page_title="Aura SoV Agent", layout="wide")

st.title(f"🤖 Aura: Share of Voice Agent for '{config.PRIMARY_BRAND.capitalize()}'")
st.markdown("This tool analyzes the top 25 YouTube search results for a given keyword to calculate the **Weighted Engagement Share of Voice (WESoV)**.")

#  User Input 
query = st.text_input("Enter a search query (e.g., 'smart fan', 'bldc fan india'):", "smart fan")

if st.button("Analyze Now 🚀"):
    if not query:
        st.warning("Please enter a search query.")
    else:
        with st.spinner('Aura is analyzing YouTube... This may take a moment.'):
            try:
                # Run Analysis
                results_df, final_sov, final_sopv = run_analysis(query)

                if final_sov:
                    st.success("Analysis Complete!")
                    
                    # Display KPIs and Charts
                    col1, col2 = st.columns(2)

                    with col1:
                        st.subheader("Weighted Engagement SoV (WESoV)")
                        fig_sov = px.pie(
                            values=final_sov.values(), 
                            names=final_sov.keys(), 
                            title='Overall Share of Voice Distribution',
                            hole=0.3
                        )
                        st.plotly_chart(fig_sov, use_container_width=True)

                    with col2:
                        st.subheader("Share of Positive Voice (SoPV)")
                        if final_sopv:
                            fig_sopv = px.bar(
                                x=list(final_sopv.keys()),
                                y=list(final_sopv.values()),
                                title='Positive Voice Distribution',
                                labels={'x': 'Brand', 'y': 'Positive Impact Score'}
                            )
                            st.plotly_chart(fig_sopv, use_container_width=True)
                        else:
                            st.info("No content with positive sentiment was found for the tracked brands.")

                    # Display Raw Data Table
                    st.subheader("Top Video Analysis Details")
                    st.dataframe(results_df[['title', 'views', 'likes', 'comments', 'analysis']])

                else:
                    st.error(f"No mentions of '{config.PRIMARY_BRAND}' or its competitors were found for the query '{query}'. Please try a different query.")
            
            except Exception as e:
                st.error(f"An error occurred: {e}")
                st.error("Please ensure your YouTube API key in `config.py` is correct and has not exceeded its quota.")