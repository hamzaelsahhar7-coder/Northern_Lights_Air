import pandas as pd
import numpy as np
import dash
from dash import dcc, html, Input, Output
import plotly.express as px
import plotly.graph_objects as go
import dash_bootstrap_components as dbc
from dash_bootstrap_templates import load_figure_template

# ============================================================
# Load and preprocess data
# ============================================================
df = pd.read_csv("clean_airline_data.csv")

# Convert date columns to datetime
df['Enrollment Date'] = pd.to_datetime(df['Enrollment Date'], errors='coerce')
df['Cancellation Date'] = pd.to_datetime(df['Cancellation Date'], errors='coerce')

# Create derived columns
df['Enrollment Year'] = df['Enrollment Date'].dt.year
df['Cancellation Year'] = df['Cancellation Date'].dt.year
df['Season'] = df['Month'].apply(lambda x: 'Summer' if x in [6,7,8] else 'Other')

# Calculate redemption rate at member level (avoid division by zero)
member_stats = df.groupby('Loyalty Number').agg({
    'Points Accumulated': 'sum',
    'Points Redeemed': 'sum',
    'Total Flights': 'sum',
    'Distance': 'sum'
}).reset_index()
member_stats['Redemption Rate'] = np.where(
    member_stats['Points Accumulated'] > 0,
    member_stats['Points Redeemed'] / member_stats['Points Accumulated'],
    0
)
member_stats['Avg Distance per Flight'] = np.where(
    member_stats['Total Flights'] > 0,
    member_stats['Distance'] / member_stats['Total Flights'],
    0
)

# ============================================================
# Global KPIs (static, not filter‑dependent for simplicity)
# ============================================================
total_members = df['Loyalty Number'].nunique()
total_flights = df['Total Flights'].sum()
total_points_acc = df['Points Accumulated'].sum()
total_points_red = df['Points Redeemed'].sum()
total_distance = df['Distance'].sum()
avg_distance_per_flight = total_distance / total_flights if total_flights else 0
redemption_rate = total_points_red / total_points_acc if total_points_acc else 0

kpi_cards = dbc.Row([
    dbc.Col(dbc.Card([
        dbc.CardHeader("Total Members"),
        dbc.CardBody(html.H2(f"{total_members:,}"))
    ], color="primary", inverse=True), width=2),
    dbc.Col(dbc.Card([
        dbc.CardHeader("Total Flights"),
        dbc.CardBody(html.H2(f"{total_flights:,}"))
    ], color="success", inverse=True), width=2),
    dbc.Col(dbc.Card([
        dbc.CardHeader("Distance (km)"),
        dbc.CardBody(html.H2(f"{total_distance:,.0f}"))
    ], color="info", inverse=True), width=2),
    dbc.Col(dbc.Card([
        dbc.CardHeader("Points Accumulated"),
        dbc.CardBody(html.H2(f"{total_points_acc:,.0f}"))
    ], color="warning", inverse=True), width=2),
    dbc.Col(dbc.Card([
        dbc.CardHeader("Points Redeemed"),
        dbc.CardBody(html.H2(f"{total_points_red:,.0f}"))
    ], color="danger", inverse=True), width=2),
    dbc.Col(dbc.Card([
        dbc.CardHeader("Redemption Rate"),
        dbc.CardBody(html.H2(f"{redemption_rate:.1%}"))
    ], color="secondary", inverse=True), width=2),
])

# ============================================================
# Filters
# ============================================================
filter_card = dbc.Card([
    dbc.CardHeader("Filters", className="h5"),
    dbc.CardBody([
        dbc.Row([
            dbc.Col([
                html.Label("Gender"),
                dcc.Dropdown(
                    options=[{'label': g, 'value': g} for g in sorted(df['Gender'].dropna().unique())],
                    multi=True,
                    id='gender-filter',
                    placeholder="Select gender..."
                )
            ], width=3),
            dbc.Col([
                html.Label("Education"),
                dcc.Dropdown(
                    options=[{'label': e, 'value': e} for e in sorted(df['Education'].dropna().unique())],
                    multi=True,
                    id='education-filter',
                    placeholder="Select education..."
                )
            ], width=3),
            dbc.Col([
                html.Label("Province"),
                dcc.Dropdown(
                    options=[{'label': p, 'value': p} for p in sorted(df['Province'].dropna().unique())],
                    multi=True,
                    id='province-filter',
                    placeholder="Select province..."
                )
            ], width=3),
            dbc.Col([
                html.Label("Marital Status"),
                dcc.Dropdown(
                    options=[{'label': m, 'value': m} for m in sorted(df['Marital Status'].dropna().unique())],
                    multi=True,
                    id='marital-filter',
                    placeholder="Select marital status..."
                )
            ], width=3),
        ]),
        dbc.Row([
            dbc.Col([
                html.Label("Loyalty Card"),
                dcc.Dropdown(
                    options=[{'label': l, 'value': l} for l in sorted(df['Loyalty Card'].dropna().unique())],
                    multi=True,
                    id='loyalty-filter',
                    placeholder="Select loyalty card..."
                )
            ], width=3),
            dbc.Col([
                html.Label("Campaign Period"),
                dcc.Dropdown(
                    options=[{'label': c, 'value': c} for c in sorted(df['Campaign Period'].dropna().unique())],
                    multi=True,
                    id='campaign-filter',
                    placeholder="Select campaign period..."
                )
            ], width=3),
            dbc.Col([
                html.Label("Year"),
                dcc.Dropdown(
                    options=[{'label': y, 'value': y} for y in sorted(df['Year'].dropna().unique())],
                    multi=True,
                    id='year-filter',
                    placeholder="Select year..."
                )
            ], width=3),
            dbc.Col([
                html.Label("Month"),
                dcc.Dropdown(
                    options=[{'label': m, 'value': m} for m in sorted(df['Month'].dropna().unique())],
                    multi=True,
                    id='month-filter',
                    placeholder="Select month..."
                )
            ], width=3),
        ])
    ])
])

# ============================================================
# Initialise the app with Bootstrap theme
# ============================================================
load_figure_template('cyborg')
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.CYBORG])
app.title = "Airline Loyalty Analytics"

# ============================================================
# Layout
# ============================================================
app.layout = dbc.Container([
    html.H1("✈ Airline Loyalty Dashboard", className="text-center my-4"),
    kpi_cards,
    html.Hr(),
    filter_card,
    html.Br(),

    # Row 1: Time series & points comparison
    dbc.Row([
        dbc.Col(dcc.Graph(id='fig-flights'), width=6),
        dbc.Col(dcc.Graph(id='fig-points'), width=6),
    ]),

    # Row 2: Demographics & distribution
    dbc.Row([
        dbc.Col(dcc.Graph(id='fig-gender'), width=3),
        dbc.Col(dcc.Graph(id='fig-education'), width=3),
        dbc.Col(dcc.Graph(id='fig-salary'), width=3),
        dbc.Col(dcc.Graph(id='fig-loyalty'), width=3),
    ]),

    # Row 3: Cancellation & enrollment trends
    dbc.Row([
        dbc.Col(dcc.Graph(id='fig-cancel'), width=6),
        dbc.Col(dcc.Graph(id='fig-enroll'), width=6),
    ]),

    # Row 4: Campaign & seasonality
    dbc.Row([
        dbc.Col(dcc.Graph(id='fig-campaign'), width=6),
        dbc.Col(dcc.Graph(id='fig-heatmap'), width=6),
    ]),

    # Row 5: Scatter & map
    dbc.Row([
        dbc.Col(dcc.Graph(id='fig-scatter'), width=6),
        dbc.Col(dcc.Graph(id='fig-map'), width=6),
    ]),

], fluid=True)

# ============================================================
# Callback to update all charts based on filters
# ============================================================
@app.callback(
    [
        Output('fig-flights', 'figure'),
        Output('fig-points', 'figure'),
        Output('fig-gender', 'figure'),
        Output('fig-education', 'figure'),
        Output('fig-salary', 'figure'),
        Output('fig-loyalty', 'figure'),
        Output('fig-cancel', 'figure'),
        Output('fig-enroll', 'figure'),
        Output('fig-campaign', 'figure'),
        Output('fig-heatmap', 'figure'),
        Output('fig-scatter', 'figure'),
        Output('fig-map', 'figure'),
    ],
    [
        Input('gender-filter', 'value'),
        Input('education-filter', 'value'),
        Input('province-filter', 'value'),
        Input('marital-filter', 'value'),
        Input('loyalty-filter', 'value'),
        Input('campaign-filter', 'value'),
        Input('year-filter', 'value'),
        Input('month-filter', 'value'),
    ]
)
def update_dashboard(gender, education, province, marital, loyalty, campaign, years, months):
    dff = df.copy()

    if gender:
        dff = dff[dff['Gender'].isin(gender)]
    if education:
        dff = dff[dff['Education'].isin(education)]
    if province:
        dff = dff[dff['Province'].isin(province)]
    if marital:
        dff = dff[dff['Marital Status'].isin(marital)]
    if loyalty:
        dff = dff[dff['Loyalty Card'].isin(loyalty)]
    if campaign:
        dff = dff[dff['Campaign Period'].isin(campaign)]
    if years:
        dff = dff[dff['Year'].isin(years)]
    if months:
        dff = dff[dff['Month'].isin(months)]

    # If no data after filtering, return empty figures (optional)
    if dff.empty:
        empty_fig = px.scatter(title="No data")
        return [empty_fig]*12

    # ------------------ Flight trend ------------------
    flight_trend = dff.groupby(['Year', 'Month'], as_index=False)['Total Flights'].sum()
    fig_flights = px.line(
        flight_trend, x='Month', y='Total Flights', color='Year',
        markers=True, template='plotly_dark',
        title="Monthly Flights by Year"
    )

    # ------------------ Points comparison ------------------
    points_year = dff.groupby('Year', as_index=False)[['Points Accumulated', 'Points Redeemed']].sum()
    fig_points = px.bar(
        points_year, x='Year', y=['Points Accumulated', 'Points Redeemed'],
        barmode='group', template='plotly_dark',
        title="Points Accumulated vs Redeemed per Year"
    )

    # ------------------ Gender distribution ------------------
    gender_counts = dff['Gender'].value_counts().reset_index()
    gender_counts.columns = ['Gender', 'Count']
    fig_gender = px.pie(
        gender_counts, values='Count', names='Gender',
        title="Gender Distribution", template='plotly_dark'
    )

    # ------------------ Education distribution ------------------
    edu_counts = dff['Education'].value_counts().reset_index()
    edu_counts.columns = ['Education', 'Count']
    fig_education = px.bar(
        edu_counts, x='Education', y='Count',
        title="Education Level", template='plotly_dark'
    )

    # ------------------ Salary Group distribution ------------------
    salary_counts = dff['Salary Group'].value_counts().reset_index()
    salary_counts.columns = ['Salary Group', 'Count']
    fig_salary = px.bar(
        salary_counts, x='Salary Group', y='Count',
        title="Salary Groups", template='plotly_dark'
    )

    # ------------------ Loyalty Card distribution ------------------
    loyalty_counts = dff['Loyalty Card'].value_counts().reset_index()
    loyalty_counts.columns = ['Loyalty Card', 'Count']
    fig_loyalty = px.pie(
        loyalty_counts, values='Count', names='Loyalty Card',
        title="Loyalty Card Type", template='plotly_dark'
    )

    # ------------------ Cancellation trend ------------------
    # Members who cancelled (Cancellation Year not null)
    cancelled = dff.dropna(subset=['Cancellation Year']).copy()
    if not cancelled.empty:
        cancel_trend = cancelled.groupby('Cancellation Year').size().reset_index(name='Cancellations')
        fig_cancel = px.bar(
            cancel_trend, x='Cancellation Year', y='Cancellations',
            title="Members Cancelled by Year", template='plotly_dark'
        )
    else:
        fig_cancel = px.bar(title="No cancellations data", template='plotly_dark')

    # ------------------ Enrollment trend ------------------
    enroll_trend = dff.groupby('Enrollment Year').size().reset_index(name='Enrollments')
    fig_enroll = px.bar(
        enroll_trend, x='Enrollment Year', y='Enrollments',
        title="Enrollments by Year", template='plotly_dark'
    )

    # ------------------ Campaign performance ------------------
    campaign_sum = dff.groupby('Campaign Period', as_index=False)[['Total Flights', 'Points Accumulated']].sum()
    fig_campaign = px.bar(
        campaign_sum, x='Campaign Period', y=['Total Flights', 'Points Accumulated'],
        barmode='group', title="Campaign Performance", template='plotly_dark'
    )

    # ------------------ Heatmap: flights by month/year ------------------
    heat_data = dff.groupby(['Year', 'Month'], as_index=False)['Total Flights'].sum()
    pivot = heat_data.pivot(index='Month', columns='Year', values='Total Flights').fillna(0)
    fig_heatmap = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=pivot.columns,
        y=pivot.index,
        colorscale='Viridis',
        hoverongaps=False
    ))
    fig_heatmap.update_layout(
        title="Flight Intensity (Month vs Year)",
        xaxis_title="Year",
        yaxis_title="Month",
        template='plotly_dark'
    )

    # ------------------ Scatter: Distance vs Points (sample for speed) ------------------
    scatter_sample = dff.sample(min(5000, len(dff)))   # limit points for readability
    fig_scatter = px.scatter(
        scatter_sample, x='Distance', y='Points Accumulated',
        color='Loyalty Card', opacity=0.6,
        title="Distance vs Points (sample)",
        template='plotly_dark'
    )

    # ------------------ Members by province (bar chart) ------------------
    prov_counts = dff['Province'].value_counts().reset_index()
    prov_counts.columns = ['Province', 'Count']
    fig_map = px.bar(
        prov_counts,
        x='Count',
        y='Province',
        orientation='h',
        title="Members by Province",
        template='plotly_dark'
    )
    fig_map.update_layout(yaxis={'categoryorder':'total ascending'})

    return (
        fig_flights, fig_points, fig_gender, fig_education,
        fig_salary, fig_loyalty, fig_cancel, fig_enroll,
        fig_campaign, fig_heatmap, fig_scatter, fig_map
    )

# ============================================================
# Run the app
# ============================================================
if __name__ == '__main__':
    app.run(debug=True)