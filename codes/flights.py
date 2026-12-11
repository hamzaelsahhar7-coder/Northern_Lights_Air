import dash
from dash import html, dcc
import pandas as pd
import plotly.express as px

dash.register_page(__name__)

df = pd.read_csv("clean_airline_data.csv")

points = df.groupby("Year")[["Points Accumulated","Points Redeemed"]].sum().reset_index()

fig = px.bar(
    points,
    x="Year",
    y=["Points Accumulated","Points Redeemed"],
    template="plotly_dark"
)

layout = html.Div([

    html.H2("Flights & Points"),

    dcc.Graph(figure=fig)

])