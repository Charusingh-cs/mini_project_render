import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

# Load Airbnb dataset
url = "https://raw.githubusercontent.com/Coding-with-Adam/Dash-by-Plotly/master/Other/Monterrey/airbnb.csv"

df = pd.read_csv(url)

# Data cleaning
required_columns = [
    'latitude',
    'longitude',
    'price',
    'minimum_nights'
]

missing = [c for c in required_columns if c not in df.columns]

if missing:
    raise ValueError(f"Missing columns: {missing}")

df['price'] = pd.to_numeric(
    df['price'].astype(str).str.replace(
        r'[^\d.]', '', regex=True
    ),
    errors='coerce'
)

for col in ['latitude', 'longitude', 'minimum_nights']:
    df[col] = pd.to_numeric(df[col], errors='coerce')

df = df.dropna(subset=required_columns)

df = df[
    df['latitude'].between(-90, 90) &
    df['longitude'].between(-180, 180) &
    (df['price'] >= 0) &
    (df['minimum_nights'] >= 1)
].copy()

if df.empty:
    raise ValueError("No valid Airbnb records found.")

print("Dataset loaded:", df.shape)

# Price settings
max_price = max(1000, int(df['price'].max()))
initial_max = min(2500, max_price)

# Create Dash application
app = Dash(__name__)
server = app.server

app.layout = html.Div([

    html.H1(
        "AIRBNB MONTERREY ANALYTICS DASHBOARD",
        style={
            'textAlign': 'center',
            'backgroundColor': '#172554',
            'color': 'white',
            'padding': '25px',
            'borderRadius': '12px'
        }
    ),

    html.Div([
        html.H3("Minimum Nights"),

        dcc.Slider(
            id='night-slider',
            min=1,
            max=30,
            step=1,
            value=3,
            marks={i: str(i) for i in range(1, 31, 5)}
        ),

        html.Br(),

        html.H3("Price Range"),

        dcc.RangeSlider(
            id='price-slider',
            min=0,
            max=max_price,
            value=[0, initial_max],
            step=100,
            tooltip={
                'placement': 'bottom',
                'always_visible': True
            }
        )
    ], style={
        'backgroundColor': 'white',
        'padding': '25px',
        'borderRadius': '12px',
        'marginBottom': '20px'
    }),

    html.Div(
        id='count',
        style={
            'textAlign': 'center',
            'fontSize': '24px',
            'fontWeight': 'bold',
            'padding': '20px',
            'backgroundColor': '#dbeafe',
            'borderRadius': '10px'
        }
    ),

    dcc.Graph(
        id='airbnb-map',
        style={'height': '700px'}
    ),

    dcc.Graph(id='price-chart'),

    dcc.Graph(id='room-chart')

], style={
    'backgroundColor': '#f1f5f9',
    'padding': '25px',
    'fontFamily': 'Arial',
    'minHeight': '100vh'
})


# Dashboard callback
@app.callback(
    Output('airbnb-map', 'figure'),
    Output('count', 'children'),
    Output('price-chart', 'figure'),
    Output('room-chart', 'figure'),
    Input('night-slider', 'value'),
    Input('price-slider', 'value')
)

def update_graph(nights, price_range):

    dff = df[
        (df['minimum_nights'] >= nights) &
        (df['price'] >= price_range[0]) &
        (df['price'] <= price_range[1])
    ]

    count = len(dff)

    if dff.empty:
        empty_fig = px.scatter(title="No listings found. Adjust filters.")
        empty_fig.update_layout(template='plotly_white')
        return (
            empty_fig,
            "No Airbnb listings found",
            empty_fig,
            empty_fig
        )

    # Map visualization
    hover_columns = ['minimum_nights']

    for col in ['room_type', 'name']:
        if col in dff.columns and col != 'name':
            hover_columns.append(col)

    fig_map = px.scatter_map(
        dff,
        lat='latitude',
        lon='longitude',
        color='price',
        hover_name='name' if 'name' in dff.columns else None,
        hover_data=hover_columns,
        color_continuous_scale='Sunset',
        zoom=11,
        height=700,
        title='Geographical Distribution of Airbnb Listings'
    )

    fig_map.update_layout(
        map_style='open-street-map',
        margin=dict(l=10, r=10, t=50, b=10)
    )

    # Price distribution
    fig_price = px.histogram(
        dff,
        x='price',
        nbins=30,
        title='Airbnb Price Distribution',
        labels={'price': 'Price'}
    )

    fig_price.update_layout(
        template='plotly_white',
        xaxis_title='Price',
        yaxis_title='Number of Listings'
    )

    # Room type distribution
    if 'room_type' in dff.columns:
        fig_room = px.pie(
            dff,
            names='room_type',
            title='Room Type Distribution',
            hole=0.45
        )
    else:
        fig_room = px.bar(
            title='Room type information unavailable'
        )

    fig_room.update_layout(template='plotly_white')

    return (
        fig_map,
        f"Total Airbnb Listings Found: {count}",
        fig_price,
        fig_room
    )


# Run application
if __name__ == '__main__':
    import os

    app.run(
        debug=False,
        host='0.0.0.0',
        port=int(os.environ.get('PORT', 8050))
    )
