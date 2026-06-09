import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
import os
import math

st.set_page_config(page_title="Liczby w Polsce, Polska w liczbach", page_icon="📊", layout="wide")

st.title(" 🇵🇱 🗺️🔵📊")
st.markdown("wartości bezwzględne vs per capita")

sciezka_csv = "miasta.csv"

if os.path.exists(sciezka_csv):
    df = pd.read_csv(sciezka_csv)
    
    # MATEMATYKA BIZNESOWA: Wyliczamy wskaźnik na 10 000 mieszkańców
    # Mnożymy przez 10 000, żeby liczby nie były mikroskopijnymi ułamkami
    df['Wskaźnik per 10k'] = (df['Wartosc'] / df['Ludnosc']) * 10000
    df['Wskaźnik per 10k'] = df['Wskaźnik per 10k'].round(3)

    # Filtrujemy tylko aktywne miasta do wizualizacji
    df_active = df[df['Wartosc'] > 0].sort_values(by='Wartosc', ascending=False)

    # Panel boczny
    with st.sidebar:
        st.header("📊 podsumowanie")
        st.metric(label="suma", value=int(df['Wartosc'].sum()))
        st.metric(label="aktywne miasta", value=len(df_active))
        
        st.subheader("🔝 Top 5 (wartości bezwzględne):")
        for idx, row in df_active.head(5).iterrows():
            st.write(f"**{row['Miasto']}**: {int(row['Wartosc'])}")

    st.subheader("🗺️ 1. Rozkład geograficzny (wartości bezwzględne)")
    
    MAX_ALLOWED_RADIUS = 30
    MIN_ALLOWED_RADIUS = 5
    max_value = df_active['Wartosc'].max()

    mapa_polska = folium.Map(location=[52.0689, 19.4797], zoom_start=6, tiles="OpenStreetMap")

    for idx, row in df_active.iterrows():
        if max_value > 0:
            radius_size = (math.sqrt(row['Wartosc']) / math.sqrt(max_value)) * MAX_ALLOWED_RADIUS
        else:
            radius_size = MIN_ALLOWED_RADIUS
            
        if radius_size < MIN_ALLOWED_RADIUS:
            radius_size = MIN_ALLOWED_RADIUS
        
        popup_text = f"""
        <b>{row['Miasto']}</b><br>
        Wartość: {int(row['Wartosc'])}<br>
        Populacja: {row['Ludnosc']:,}<br>
        Wskaźnik na 10k: {row['Wskaźnik per 10k']}
        """
        
        marker = folium.CircleMarker(
            location=[row['Lat'], row['Lon']],
            radius=radius_size,
            popup=popup_text,
            tooltip=row['Miasto'],
            color="#2B579A",       
            fill=True,
            fill_color="#00A1F1",  
            fill_opacity=0.6
        )
        mapa_polska.add_child(marker)

    st_folium(mapa_polska, width=None, height=700, returned_objects=[])

    st.markdown("---")

    st.subheader("📈 wartość na 10 000 mieszkańców")
    df_chart = df_active.sort_values(by='Wskaźnik per 10k', ascending=False)
    chart_data = df_chart.set_index('Miasto')[['Wskaźnik per 10k']]
    st.bar_chart(chart_data, color="#00A1F1", use_container_width=True)

else:
    st.error(f"Plik `{sciezka_csv}` nie istnieje!")