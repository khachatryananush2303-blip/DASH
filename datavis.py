import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output
import dash_bootstrap_components as dbc

# 1. Dashboard-ի ստեղծում
app = Dash(__name__, external_stylesheets=[dbc.themes.DARKLY])

# 2. Տվյալների մշակում
DATA_PATH = "portfolio.xlsx"
df = pd.read_excel(DATA_PATH)
df['issue_date'] = pd.to_datetime(df['issue_date'])
df['Good Or Bad Loan'] = df['Good Or Bad Loan'].astype(str).str.strip()
df['grade'] = df['grade'].astype(str).str.strip()
# Գույների քարտեզ
grade_colors = {
    "A": "#228B22", "B": "#ADFF2F", "C": "#FFFF00",
    "D": "#FFCC00", "E": "#FFB347", "F": "#FF4500", "G": "#FF0000"
}
THEME_GREEN = "#54A24B"

# Վերնագրերի սթայլ
LABEL_STYLE = {'color': '#ffffff', 'fontWeight': 'bold', 'fontSize': '18px', 'marginBottom': '10px'}

# CARD_STYLE
CARD_STYLE = {
    'backgroundColor': "#2b2b2b",
    'border': '1px solid #3d3d3d',
    'padding': '15px',
    'borderRadius': '10px',
    'height': '520px'
}

# 3. Layout
app.layout = html.Div(style={'backgroundColor': "#1e1e1e", 'padding': '25px', 'minHeight': '100vh'}, children=[

    html.Div([
        html.Script(children='''
            var style = document.createElement('style');
            style.innerHTML = `
                .DateRangePickerInput, .DateInput, .DateInput_input { background-color: #3d3d3d !important; color: white !important; border: none !important; }
                .CalendarMonth, .CalendarMonthGrid, .DayPickerNavigation_button, .DayPicker, .DayPicker_white_1 { background-color: #3d3d3d !important; }
                .CalendarDay__default { background-color: #3d3d3d !important; border: 1px solid #444 !important; color: white !important; }
                .CalendarDay__selected { background: #228B22 !important; }
                .CalendarMonth_caption { color: white !important; }
                .js-plotly-plot .hoverlayer .line { display: none !important; }
            `;
            document.head.appendChild(style);
        ''')
    ]),

    html.H1("Loan Portfolio Dashboard", className="text-center mb-5",
            style={'color': 'white', 'fontWeight': 'bold', 'letterSpacing': '1px'}),

    dbc.Row([
        dbc.Col([
            html.Div(style=CARD_STYLE, children=[
                dbc.Row([
                    dbc.Col(dcc.Dropdown(id="grade_filter",
                                         options=[{"label": g, "value": g} for g in sorted(df["grade"].unique())],
                                         multi=True, value=['A', 'B', 'C', 'D', 'E'], style={'color': 'black'}),
                            width=6),
                    dbc.Col(dcc.DatePickerRange(id="date_g1", start_date=df['issue_date'].min(),
                                                end_date=df['issue_date'].max(), display_format='YYYY-MM-DD'), width=6),
                ], className="mb-3"),
                html.P("Monthly Loan Amount by Grade", className="text-center", style=LABEL_STYLE),
                dcc.Graph(id="graph1", style={'height': '350px'})
            ])
        ], width=6),
        dbc.Col([
            html.Div(style=CARD_STYLE, children=[
                html.P("Loan Portfolio Map", className="text-center", style=LABEL_STYLE),
                html.Div(dcc.DatePickerRange(id="date_map", start_date=df['issue_date'].min(),
                                             end_date=df['issue_date'].max(), display_format='YYYY-MM-DD'),
                         className="d-flex justify-content-end mb-3"),
                dcc.Graph(id="map_graph", style={'height': '350px'})
            ])
        ], width=6),
    ], className="mb-4"),

    dbc.Row([
        dbc.Col([
            html.Div(style=CARD_STYLE, children=[
                dbc.Row([
                    dbc.Col(dcc.DatePickerRange(id="date_g3", start_date=df['issue_date'].min(),
                                                end_date=df['issue_date'].max(), display_format='YYYY-MM-DD'), width=4),
                    dbc.Col(html.Div([html.Span("Subgrade Mode ",
                                                style={'color': 'white', 'marginRight': '10px', 'fontWeight': 'bold'}),
                                      dbc.Switch(id="subgrade_toggle", value=False)],
                                     style={'display': 'flex', 'alignItems': 'center', 'justifyContent': 'center'}),
                            width=4),
                    dbc.Col(dcc.Dropdown(id="grade_select_sub", placeholder="Select Grade", style={'color': 'black'}),
                            width=4),
                ], className="mb-3"),
                dcc.Graph(id="graph3", style={'height': '400px'})
            ])
        ], width=12),
    ], className="mb-4"),

    dbc.Row([
        dbc.Col([
            html.Div(style=CARD_STYLE, children=[
                html.Div(dcc.DatePickerRange(id="date_g4", start_date=df['issue_date'].min(),
                                             end_date=df['issue_date'].max(), display_format='YYYY-MM-DD'),
                         className="mb-3 d-flex justify-content-center"),
                html.P("Loan Amount by Grade and Subgrade", className="text-center", style=LABEL_STYLE),
                dcc.Graph(id="graph4", style={'height': '380px'})
            ])
        ], width=5),

        dbc.Col([
            html.Div(style=CARD_STYLE, children=[
                dbc.Row([
                    dbc.Col(dcc.DatePickerRange(id="date_g5", start_date=df['issue_date'].min(),
                                                end_date=df['issue_date'].max(), display_format='YYYY-MM-DD'), width=6),
                    dbc.Col(dcc.Dropdown(id="dist_col", options=[
                        {"label": "Purpose", "value": "purpose"},
                        {"label": "Home Ownership", "value": "home_ownership"},
                        {"label": "Employment Length", "value": "emp_length"}
                    ], value="purpose", style={'color': 'black'}), width=6),
                ], className="mb-3"),
                dcc.Graph(id="graph5", style={'height': '380px'})
            ])
        ], width=7),
    ], className="g-4"),
])


# --- Callbacks ---

@app.callback(Output("graph1", "figure"),
              [Input("date_g1", "start_date"), Input("date_g1", "end_date"), Input("grade_filter", "value")])
def update_g1(start, end, grades):
    d = df[(df.issue_date >= start) & (df.issue_date <= end)].copy()
    if grades: d = d[d.grade.isin(grades)]
    res = d.groupby([pd.Grouper(key='issue_date', freq='ME'), 'grade'])['loan_amount'].sum().reset_index()
    fig = px.line(res, x='issue_date', y='loan_amount', color='grade', markers=True, color_discrete_map=grade_colors,
                  category_orders={"grade": ["A", "B", "C", "D", "E", "F", "G"]})
    fig.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5, title=None),
                      margin=dict(l=10, r=10, t=50, b=10), yaxis_title=None, xaxis_title=None)
    fig.update_xaxes(dtick="M1", tickformat="%Y-%m", ticklabelmode="period")
    fig.update_yaxes(tickvals=[i * 10000000 for i in range(8)],
                     ticktext=[f"{i * 10}M" if i > 0 else "0" for i in range(8)],
                     range=[0, 75000000], gridcolor='#3d3d3d')
    return fig


@app.callback(Output("map_graph", "figure"), [Input("date_map", "start_date"), Input("date_map", "end_date")])
def update_map(start, end):
    mask = (df.issue_date >= start) & (df.issue_date <= end)
    d = df.loc[mask].copy()
    map_data = d.groupby("address_state").agg(Loans=('id', 'count'), Loan_Amount=('loan_amount', 'sum'),
                                              Avg_Income=('annual_income', 'mean')).reset_index()
    bad_df = d[d['Good Or Bad Loan'] == 'Bad Loan'].groupby("address_state").agg(Bad_Loans=('id', 'count'),
                                                                                 Bad_Amount=('loan_amount',
                                                                                             'sum')).reset_index()
    map_data = pd.merge(map_data, bad_df, on="address_state", how="left").fillna(0)
    map_data['Bad_Loan_Pct'] = (map_data['Bad_Amount'] / map_data['Loan_Amount'] * 100).round(2)
    map_data['hover_text'] = ("State: " + map_data['address_state'] + "<br>" +
                              "Loans: " + map_data['Loans'].map('{:,.0f}'.format) + "<br>" +
                              "Loan Amount: $" + map_data['Loan_Amount'].map('{:,.0f}'.format) + "<br>" +
                              "Bad Loans: " + map_data['Bad_Loans'].map('{:,.0f}'.format) + "<br>" +
                              "Bad Amount: $" + map_data['Bad_Amount'].map('{:,.0f}'.format) + "<br>" +
                              "Bad Loan %: " + map_data['Bad_Loan_Pct'].map('{:.2f}%'.format) + "<br>" +
                              "Avg Income: $" + map_data['Avg_Income'].map('{:,.0f}'.format))
    fig = px.choropleth(map_data, locations="address_state", locationmode="USA-states", color="Loan_Amount",
                        scope="usa", color_continuous_scale="Greens", custom_data=['hover_text'])
    fig.update_traces(hovertemplate="%{customdata[0]}<extra></extra>",
                      hoverlabel=dict(bgcolor="#2b2b2b", font_size=13, font_family="monospace", align="left"))
    fig.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', geo_bgcolor='rgba(0,0,0,0)',
                      margin=dict(l=0, r=0, t=0, b=0), coloraxis_showscale=True)
    return fig


@app.callback(
    [Output("graph3", "figure"), Output("grade_select_sub", "disabled"), Output("grade_select_sub", "options")],
    [Input("date_g3", "start_date"), Input("date_g3", "end_date"), Input("subgrade_toggle", "value"),
     Input("grade_select_sub", "value")])
def update_g3(start, end, toggle, selected_grade):
    d = df[(df.issue_date >= start) & (df.issue_date <= end)].copy()
    options = [{"label": g, "value": g} for g in sorted(df["grade"].unique())]
    if toggle and selected_grade:
        res = d[d.grade == selected_grade].groupby("sub_grade")['loan_amount'].sum().reset_index()
        title_text = f"Loan Amount by Subgrade ({selected_grade})"
        x_col = "sub_grade"
    else:
        res = d.groupby("grade")['loan_amount'].sum().reset_index()
        title_text = "Loan Amount by Grade"
        x_col = "grade"
    fig = px.bar(res, x=x_col, y="loan_amount", text="loan_amount", color_discrete_sequence=[THEME_GREEN],
                 title=f"<b>{title_text}</b>")
    fig.update_traces(texttemplate='%{text:,.0f}', textposition='outside', cliponaxis=False)
    fig.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                      title={'x': 0.5, 'xanchor': 'center', 'font': {'size': 18}},
                      xaxis={'categoryorder': 'array',
                             'categoryarray': ["A", "B", "C", "D", "E", "F", "G"] if not toggle else None},
                      yaxis_title=None, xaxis_title=None)
    return fig, not toggle, options


@app.callback(Output("graph4", "figure"), [Input("date_g4", "start_date"), Input("date_g4", "end_date")])
def update_g4(start, end):
    d = df[(df.issue_date >= start) & (df.issue_date <= end)].copy()
    fig = px.sunburst(d, path=['grade', 'sub_grade'], values='loan_amount', color='grade',
                      color_discrete_map=grade_colors)
    fig.update_traces(
        hovertemplate="<b>%{label}</b><br>Loan Amount: %{value:,.0f}<br>Percent of parent: %{percentParent:.1%}<br>Percent of total: %{percentRoot:.1%}<extra></extra>")
    fig.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', margin=dict(l=0, r=0, t=20, b=0))
    return fig


@app.callback(Output("graph5", "figure"),
              [Input("dist_col", "value"), Input("date_g5", "start_date"), Input("date_g5", "end_date")])
def update_g5(col, start, end):
    d = df[(df.issue_date >= start) & (df.issue_date <= end)].copy()

    # Հաշվում ենք քանակները
    res = d[col].value_counts().reset_index()
    res.columns = [col, 'count']


    res = res[res['count'] > 0]

    title_text = f"Count by {col.replace('_', ' ').title()}"

    fig = px.bar(res, x='count', y=col, orientation='h', text='count',
                 color_discrete_sequence=[THEME_GREEN],
                 title=f"<b>{title_text}</b>")

    fig.update_traces(texttemplate='%{text:,}', textposition='inside',
                      insidetextfont=dict(color='white', size=12))

    # Գտնում ենք մաքսիմալ արժեքը, որպեսզի range-ը ճիշտ դնենք
    max_val = res['count'].max() if not res.empty else 10000

    # X առանցք
    fig.update_xaxes(
        type='log',
        gridcolor='#444',
        tickvals=[10, 100, 1000, 10000],
        ticktext=['10', '100', '1k', '10k'],
        tickfont=dict(color='white'),
        range=[0, 4.1] if max_val < 10000 else None
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        title={'x': 0.5, 'xanchor': 'center', 'font': {'color': 'white', 'size': 18}},
        yaxis={'categoryorder': 'total ascending', 'tickfont': {'color': 'white'}},
        xaxis_title=None,
        yaxis_title=None,
        margin=dict(l=10, r=20, t=50, b=60)
    )

    return fig


if __name__ == "__main__":
    app.run(debug=True, port=8294)