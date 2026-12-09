import streamlit as st
from streamlit_folium import st_folium
import pandas as pd
import folium #On myös muita karttakirjastoja
import numpy as np

st.title('Hiihtoreissu')

df = pd.read_csv('https://raw.githubusercontent.com/ilpovirt/Soveltava_matematiikka_ja_fysiikka_ohjelmoinnissa_2026/refs/heads/main/Data/GPS_data.csv')

#Rajoitetaan epätarkka data pois
df = df[df['Horizontal Accuracy (m)'] < 6].reset_index(drop = True)


# Haversinen kaava
from math import radians, cos, sin, asin, sqrt
def haversine(lon1, lat1, lon2, lat2):
    """
    Calculate the great circle distance in kilometers between two points 
    on the earth (specified in decimal degrees)
    """
    # convert decimal degrees to radians 
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
    # haversine formula 
    dlon = lon2 - lon1 
    dlat = lat2 - lat1 
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a)) 
    r = 6371 # Radius of earth in kilometers. Use 3956 for miles. Determines return value units.
    return c * r

#Lasketaan kuljettu matka:
df['distance_calc'] = np.zeros(len(df))

#Lasketaan havaintopisteiden välimatkat for-luuppia käyttäen
for i in range(len(df)-1):
    lon_1 = df['Longitude (°)'][i]
    lon_2 = df['Longitude (°)'][i+1]
    lat_1 = df['Latitude (°)'][i]
    lat_2 = df['Latitude (°)'][i+1]
    df.loc[i+1,'distance_calc'] =haversine(lon_1, lat_1, lon_2, lat_2) #Peräkkäisten pisteiden välimatkat
#Lasketaan kokonaismatka
df['total_distance'] = df['distance_calc'].cumsum()

#Nopeus: Speed (m/s)

# Piirretään kuvaajia:
# Streamlitin grafiikka:

st.line_chart(df,x = 'Time (s)', y = 'total_distance', x_label= 'Aika', y_label='Etäisyys')

#Kuvaaja matplotlibillä:
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize = (10,5))
plt.plot(df['Time (s)'],df['Speed (m/s)'])
plt.xlabel('Aika')
plt.ylabel('Nopeus (m/s)')
st.pyplot(fig)



lat1 = df['Latitude (°)'].mean()
lon1 = df['Longitude (°)'].mean()
my_map = folium.Map(location = [lat1,lon1],zoom_start=15) #Määritellään keskipiste ja zoomi
folium.PolyLine(df[['Latitude (°)','Longitude (°)']],color = 'blue', weight = 3.5,opacity = 1).add_to(my_map) #reitti
st_map = st_folium(my_map,width = 900, height = 450)
#Ajetaan terminaalissa: streamlit run GPS.py 
