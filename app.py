import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error
import folium
from streamlit_folium import st_folium
import numpy as np

# APP TITTLE
st.title(" AirBnB Analysis - Thessaloniki")
st.subheader("Team A: Ampelokipoi-Menemeni, Evosmos, Stavroupoli")

@st.cache_data
def load_data():
    df = pd.read_csv("airbnb_clean.csv")
    return df

df = load_data()

st.write(f"Total places/houses: **{len(df)}**")
st.dataframe(df)
 

st.header(" General Statistics by Region")

stats = df.groupby("region").agg(
    Μέση_Τιμή=("price_per_night", "mean"),
    Μέση_Βαθμολογία=("review_index", "mean"),
    Πλήθος=("url", "count")
).reset_index()

st.dataframe(stats)


fig1 = px.bar(
    stats,
    x="region",
    y="Μέση_Τιμή",
    title="Μέση Τιμή ανά Περιοχή",
    color="region",
    labels={"region": "Περιοχή", "Μέση_Τιμή": "Μέση Τιμή (€)"}
)
st.plotly_chart(fig1)

fig2 = px.bar(
    stats,
    x="region",
    y="Μέση_Βαθμολογία",
    title="Μέση Βαθμολογία ανά Περιοχή",
    color="region",
    labels={"region": "Περιοχή", "Μέση_Βαθμολογία": "Μέση Βαθμολογία"}
)
st.plotly_chart(fig2)


st.header(" Correlation Matrix of Price and Accommodation Type")

corr_cols = ["price_per_night", "guests", "beds", "bedrooms", "baths", "review_index"]

corr_matrix = df[corr_cols].corr()

fig3 = px.imshow(
    corr_matrix,
    title="Correlation Matrix",
    color_continuous_scale="RdBu",
    zmin=-1,
    zmax=1,
    text_auto=True
)
st.plotly_chart(fig3)

st.write("""
**How to read the table:**
- **1.0** → perfect positive correlation (when one goes up, the other goes up too)
- **-1.0** → perfect negative correlation (when one goes up, the other goes down)
- **0.0** → no correlation
""")


st.header(" Top-10 και Bottom-10 Places/Houses")

df["score"] = df["review_index"] * df["num_reviews"]

top10 = df.nlargest(10, "score")[["url", "region", "price_per_night", "review_index", "num_reviews", "score"]]
st.subheader("Top 10 Καταλύματα")
st.dataframe(top10)

fig4 = px.bar(
    top10,
    x="url",
    y="score",
    title="Top 10 Καταλύματα",
    color="region",
    labels={"url": "Κατάλυμα", "score": "Score"}
)
st.plotly_chart(fig4)


bottom10 = df.nsmallest(10, "score")[["url", "region", "price_per_night", "review_index", "num_reviews", "score"]]
st.subheader("⬇ Bottom 10 Καταλύματα")
st.dataframe(bottom10)

fig5 = px.bar(
    bottom10,
    x="url",
    y="score",
    title="Bottom 10 Καταλύματα",
    color="region",
    labels={"url": "Κατάλυμα", "score": "Score"}
)
st.plotly_chart(fig5)

st.header(" Πιο Κοινά Characteristics")

all_chars = []
for chars in df["characteristics"].dropna():
    try:
        chars_list = eval(chars)
        if isinstance(chars_list, list):
            all_chars.extend(chars_list)
    except:
        pass

chars_df = pd.Series(all_chars).value_counts().reset_index()
chars_df.columns = ["Characteristic", "Count"]

chars_df = chars_df.head(15)

fig6 = px.bar(
    chars_df,
    x="Count",
    y="Characteristic",
    orientation="h",
    title="Πιο Κοινά Characteristics",
    labels={"Count": "Πλήθος", "Characteristic": "Χαρακτηριστικό"}
)
st.plotly_chart(fig6)

# MAP
st.header(" Χάρτης Καταλυμάτων")

map_df = df.dropna(subset=["latitude", "longitude"])

m = folium.Map(location=[40.6401, 22.9444], zoom_start=12)

for _, row in map_df.iterrows():
    folium.Marker(
        location=[row["latitude"], row["longitude"]],
        popup=folium.Popup(
            f"""
            <b>Περιοχή:</b> {row['region']}<br>
            <b>Τιμή:</b> €{row['price_per_night']}<br>
            <b>Βαθμολογία:</b> {row['review_index']}<br>
            <b>Host:</b> {row['host_name']}
            """,
            max_width=200
        ),
        tooltip=f"€{row['price_per_night']}",
        icon=folium.Icon(color="red", icon="home")
    ).add_to(m)

st_folium(m, width=700, height=500)

st.header(" Detailed Statistics by Region")

for region in df["region"].unique():
    region_df = df[df["region"] == region]
    
    st.subheader(f" {region}")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Μέση Τιμή",
            f"€{region_df['price_per_night'].mean():.0f}"
        )
    with col2:
        st.metric(
            "Μέση Βαθμολογία",
            f"{region_df['review_index'].mean():.2f}"
        )
    with col3:
        st.metric(
            "Superhost %",
            f"{region_df['superhost'].mean()*100:.0f}%"
        )
    with col4:
        st.metric(
            "Καταλύματα",
            f"{len(region_df)}"
        )
    
    fig7 = px.histogram(
        region_df,
        x="price_per_night",
        title=f"Κατανομή Τιμών - {region}",
        labels={"price_per_night": "Τιμή (€)", "count": "Πλήθος"},
        color_discrete_sequence=["#FF5A5F"]
    )
    st.plotly_chart(fig7)

# ML CLASSIFIER
st.header(" Price Forecasting with Machine Learning")


ml_df = df[["price_per_night", "guests", "beds", 
            "bedrooms", "baths", "superhost", 
            "guest_favourite", "review_index"]].dropna()

X = ml_df.drop("price_per_night", axis=1)
y = ml_df["price_per_night"]

X["superhost"] = X["superhost"].astype(int)
X["guest_favourite"] = X["guest_favourite"].astype(int)

# training and test set
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
mae = mean_absolute_error(y_test, y_pred)

st.write(f"**Mean Absolute Error (MAE):** €{mae:.2f}")
st.write("*In other words, the model is wrong on average €{:.2f}*".format(mae))

st.subheader(" Try the Model!")
st.write("Enter the details of a house and we'll estimate the price:")

col1, col2 = st.columns(2)

with col1:
    guests_input = st.slider("Αριθμός Επισκεπτών", 1, 10, 2)
    beds_input = st.slider("Αριθμός Κρεβατιών", 1, 10, 1)
    bedrooms_input = st.slider("Αριθμός Υπνοδωματίων", 1, 10, 1)

with col2:
    baths_input = st.slider("Αριθμός Μπάνιων", 1, 5, 1)
    superhost_input = st.checkbox("Superhost")
    guest_fav_input = st.checkbox("Guest Favourite")
    review_input = st.slider("Βαθμολογία", 1.0, 5.0, 4.5)

if st.button(" Πρόβλεψε Τιμή!"):
    input_data = pd.DataFrame([{
        "guests": guests_input,
        "beds": beds_input,
        "bedrooms": bedrooms_input,
        "baths": baths_input,
        "superhost": int(superhost_input),
        "guest_favourite": int(guest_fav_input),
        "review_index": review_input
    }])
    
    prediction = model.predict(input_data)[0]
    
    st.success(f" Estimated Price: **€{prediction:.0f}** per night")

