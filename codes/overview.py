import dash
from dash import html, dcc
import pandas as pd
import plotly.express as px

dash.register_page(__name__, path="/")

df = pd.read_csv("clean_airline_data.csv")

flights = df.groupby(["Year","Month"])["Total Flights"].sum().reset_index()

fig = px.line(
    flights,
    x="Month",
    y="Total Flights",
    color="Year",
    markers=True,
    template="plotly_dark",
    title="Flights Trend"
)

layout = html.Div([

    html.H2("Overview"),

    dcc.Graph(
        figure=fig,
        animate=True
    )

])