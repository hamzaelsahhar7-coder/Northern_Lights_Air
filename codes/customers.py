import dash
from dash import html, dcc
import pandas as pd
import plotly.express as px

dash.register_page(__name__)

df = pd.read_csv("clean_airline_data.csv")

gender = df.groupby("Gender").size().reset_index(name="Members")

fig = px.bar(
    gender,
    x="Gender",
    y="Members",
    color="Gender",
    template="plotly_dark"
)

layout = html.Div([

    html.H2("Customer Demographics"),

    dcc.Graph(figure=fig)

])