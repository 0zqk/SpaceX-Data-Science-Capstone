from pathlib import Path
import pandas as pd
from dash import Dash, html, dcc, Input, Output
import plotly.express as px

spacex_df = pd.read_csv(Path(__file__).with_name('spacex_launch_dash.csv'))
min_payload = spacex_df['Payload Mass (kg)'].min()
max_payload = spacex_df['Payload Mass (kg)'].max()
app = Dash(__name__)
app.layout = html.Div([
    html.H1('SpaceX Launch Records Dashboard', style={'textAlign':'center','color':'#503D36','fontSize':40}),
    dcc.Dropdown(id='site-dropdown', options=[{'label':'All Sites','value':'ALL'}]+[{'label':s,'value':s} for s in sorted(spacex_df['Launch Site'].unique())], value='ALL', clearable=False),
    html.Br(), dcc.Graph(id='success-pie-chart'), html.Br(),
    html.P('Payload range (Kg):'),
    dcc.RangeSlider(id='payload-slider', min=0, max=10000, step=1000, marks={i:str(i) for i in range(0,10001,1000)}, value=[float(min_payload),float(max_payload)]),
    dcc.Graph(id='success-payload-scatter-chart')
])

@app.callback(Output('success-pie-chart','figure'), Input('site-dropdown','value'))
def get_pie_chart(site):
    if site == 'ALL':
        counts = spacex_df.loc[spacex_df['class']==1].groupby('Launch Site').size().reset_index(name='count')
        return px.pie(counts, names='Launch Site', values='count', title='Total successful launches by site')
    counts = spacex_df.loc[spacex_df['Launch Site']==site,'class'].value_counts().reindex([0,1],fill_value=0).rename_axis('class').reset_index(name='count')
    counts['Outcome'] = counts['class'].map({0:'Failed',1:'Successful'})
    return px.pie(counts, names='Outcome', values='count', title=f'Launch outcomes for {site}')

@app.callback(Output('success-payload-scatter-chart','figure'), Input('site-dropdown','value'), Input('payload-slider','value'))
def get_scatter_chart(site, payload_range):
    data = spacex_df.loc[spacex_df['Payload Mass (kg)'].between(*payload_range)]
    if site != 'ALL':
        data = data.loc[data['Launch Site']==site]
    fig = px.scatter(data, x='Payload Mass (kg)', y='class', color='Booster Version Category', hover_data=['Launch Site'], title=f'Payload and launch outcome: {site}')
    fig.update_yaxes(tickvals=[0,1], ticktext=['Failed (0)','Successful (1)'])
    return fig

if __name__ == '__main__':
    app.run()
