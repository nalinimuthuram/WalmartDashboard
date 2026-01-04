import pandas as pd
import dash
from dash import dcc, html, Input, Output
import plotly.express as px
import matplotlib
# Use non-interactive backend for server environments
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from wordcloud import WordCloud
import base64
from io import BytesIO

# Initialize the Dash app
app = dash.Dash(__name__, suppress_callback_exceptions=True)
# Expose the server variable for deployments (like Render or Heroku)
server = app.server

# --- DATA LOADING ---
def load_data():
    try:
        # Load the CSV from the same directory as this script
        # NOTE: You must upload 'Walmart_customer_purchases.csv' to GitHub alongside this file
        df = pd.read_csv('Walmart_customer_purchases.csv')
        
        # Ensure Purchase_Date is datetime
        df['Purchase_Date'] = pd.to_datetime(df['Purchase_Date'])
        
        # Convert Discount_Applied to boolean if it's not already
        if df['Discount_Applied'].dtype == 'object':
            df['Discount_Applied'] = df['Discount_Applied'].map({'True': True, 'False': False})
        
        # Convert Repeat_Customer to boolean if it's not already
        if df['Repeat_Customer'].dtype == 'object':
            df['Repeat_Customer'] = df['Repeat_Customer'].map({'True': True, 'False': False})
            
        return df
    except FileNotFoundError:
        print("Error: 'Walmart_customer_purchases.csv' not found. Please upload the data file.")
        return pd.DataFrame() # Return empty if fails

df = load_data()

# --- LAYOUT ---
colors = {
    'background': '#F9F9F9',
    'text': '#333333',
    'walmart_blue': '#0071CE',
    'walmart_yellow': '#FFC220',
    'light_gray': '#EEEEEE'
}

app.layout = html.Div(style={'backgroundColor': colors['background'], 'fontFamily': 'Arial, sans-serif'}, children=[
    html.Div(style={'backgroundColor': colors['walmart_blue'], 'padding': '20px', 'color': 'white'}, children=[
        html.H1('Walmart Purchase Analytics Dashboard', style={'textAlign': 'center'}),
    ]),
    
    html.Div(style={'padding': '20px'}, children=[
        html.Div(style={'display': 'flex', 'flexWrap': 'wrap', 'justifyContent': 'space-between'}, children=[
            # Date range filter
            html.Div(style={'width': '100%', 'marginBottom': '20px'}, children=[
                html.H4('Select Date Range:', style={'color': colors['text']}),
                dcc.DatePickerRange(
                    id='date-range',
                    min_date_allowed=df['Purchase_Date'].min().date() if not df.empty else None,
                    max_date_allowed=df['Purchase_Date'].max().date() if not df.empty else None,
                    start_date=df['Purchase_Date'].min().date() if not df.empty else None,
                    end_date=df['Purchase_Date'].max().date() if not df.empty else None,
                    style={'width': '100%'}
                ),
            ]),
            
            # Category dropdown filter
            html.Div(style={'width': '30%', 'marginBottom': '20px'}, children=[
                html.H4('Select Category:', style={'color': colors['text']}),
                dcc.Dropdown(
                    id='category-dropdown',
                    options=[{'label': 'All Categories', 'value': 'All'}] + 
                            [{'label': cat, 'value': cat} for cat in sorted(df['Category'].unique())] if not df.empty else [],
                    value='All',
                    clearable=False
                ),
            ]),
            
            # City dropdown filter
            html.Div(style={'width': '30%', 'marginBottom': '20px'}, children=[
                html.H4('Select City:', style={'color': colors['text']}),
                dcc.Dropdown(
                    id='city-dropdown',
                    options=[{'label': 'All Cities', 'value': 'All'}] + 
                            [{'label': city, 'value': city} for city in sorted(df['City'].unique())] if not df.empty else [],
                    value='All',
                    clearable=False
                ),
            ]),
            
            # Payment method dropdown filter
            html.Div(style={'width': '30%', 'marginBottom': '20px'}, children=[
                html.H4('Select Payment Method:', style={'color': colors['text']}),
                dcc.Dropdown(
                    id='payment-dropdown',
                    options=[{'label': 'All Payment Methods', 'value': 'All'}] + 
                            [{'label': pm, 'value': pm} for pm in sorted(df['Payment_Method'].unique())] if not df.empty else [],
                    value='All',
                    clearable=False
                ),
            ]),
        ]),
        
        # KPI Cards
        html.Div(style={'display': 'flex', 'justifyContent': 'space-between', 'marginBottom': '20px'}, children=[
            html.Div(id='total-sales-card', style={'width': '23%', 'padding': '15px', 'backgroundColor': 'white', 'boxShadow': '0px 0px 10px rgba(0, 0, 0, 0.1)', 'borderRadius': '5px', 'textAlign': 'center'}),
            html.Div(id='avg-purchase-card', style={'width': '23%', 'padding': '15px', 'backgroundColor': 'white', 'boxShadow': '0px 0px 10px rgba(0, 0, 0, 0.1)', 'borderRadius': '5px', 'textAlign': 'center'}),
            html.Div(id='unique-customers-card', style={'width': '23%', 'padding': '15px', 'backgroundColor': 'white', 'boxShadow': '0px 0px 10px rgba(0, 0, 0, 0.1)', 'borderRadius': '5px', 'textAlign': 'center'}),
            html.Div(id='total-orders-card', style={'width': '23%', 'padding': '15px', 'backgroundColor': 'white', 'boxShadow': '0px 0px 10px rgba(0, 0, 0, 0.1)', 'borderRadius': '5px', 'textAlign': 'center'}),
        ]),
        
        # Graphs section
        html.Div(style={'display': 'flex', 'flexWrap': 'wrap', 'justifyContent': 'space-between'}, children=[
            html.Div(style={'width': '48%', 'marginBottom': '20px'}, children=[
                html.Div(style={'backgroundColor': 'white', 'boxShadow': '0px 0px 10px rgba(0, 0, 0, 0.1)', 'borderRadius': '5px', 'padding': '15px'}, children=[
                    html.H3('Sales by Category', style={'textAlign': 'center', 'color': colors['text']}),
                    dcc.Graph(id='category-sales-graph')
                ])
            ]),
            html.Div(style={'width': '48%', 'marginBottom': '20px'}, children=[
                html.Div(style={'backgroundColor': 'white', 'boxShadow': '0px 0px 10px rgba(0, 0, 0, 0.1)', 'borderRadius': '5px', 'padding': '15px'}, children=[
                    html.H3('Sales by Payment Method', style={'textAlign': 'center', 'color': colors['text']}),
                    dcc.Graph(id='payment-sales-pie')
                ])
            ]),
            html.Div(style={'width': '48%', 'marginBottom': '20px'}, children=[
                html.Div(style={'backgroundColor': 'white', 'boxShadow': '0px 0px 10px rgba(0, 0, 0, 0.1)', 'borderRadius': '5px', 'padding': '15px'}, children=[
                    html.H3('Monthly Sales Trend', style={'textAlign': 'center', 'color': colors['text']}),
                    dcc.Graph(id='monthly-sales-trend')
                ])
            ]),
            html.Div(style={'width': '48%', 'marginBottom': '20px'}, children=[
                html.Div(style={'backgroundColor': 'white', 'boxShadow': '0px 0px 10px rgba(0, 0, 0, 0.1)', 'borderRadius': '5px', 'padding': '15px'}, children=[
                    html.H3('Customer Gender Distribution', style={'textAlign': 'center', 'color': colors['text']}),
                    dcc.Graph(id='gender-distribution-pie')
                ])
            ]),
            html.Div(style={'width': '48%', 'marginBottom': '20px'}, children=[
                html.Div(style={'backgroundColor': 'white', 'boxShadow': '0px 0px 10px rgba(0, 0, 0, 0.1)', 'borderRadius': '5px', 'padding': '15px'}, children=[
                    html.H3('Customer Age Distribution', style={'textAlign': 'center', 'color': colors['text']}),
                    dcc.Graph(id='age-distribution-hist')
                ])
            ]),
            html.Div(style={'width': '48%', 'marginBottom': '20px'}, children=[
                html.Div(style={'backgroundColor': 'white', 'boxShadow': '0px 0px 10px rgba(0, 0, 0, 0.1)', 'borderRadius': '5px', 'padding': '15px'}, children=[
                    html.H3('Product Word Cloud', style={'textAlign': 'center', 'color': colors['text']}),
                    html.Img(id='wordcloud-image', style={'width': '100%'})
                ])
            ]),
        ]),
    ]),
])

# --- CALLBACKS ---
@app.callback(
    [Output('total-sales-card', 'children'),
     Output('avg-purchase-card', 'children'),
     Output('unique-customers-card', 'children'),
     Output('total-orders-card', 'children'),
     Output('category-sales-graph', 'figure'),
     Output('payment-sales-pie', 'figure'),
     Output('monthly-sales-trend', 'figure'),
     Output('gender-distribution-pie', 'figure'),
     Output('age-distribution-hist', 'figure'),
     Output('wordcloud-image', 'src')],
    [Input('date-range', 'start_date'),
     Input('date-range', 'end_date'),
     Input('category-dropdown', 'value'),
     Input('city-dropdown', 'value'),
     Input('payment-dropdown', 'value')]
)
def update_dashboard(start_date, end_date, category, city, payment_method):
    if df.empty:
        return ["No Data"] * 4 + [px.scatter(title="No Data")] * 5 + [""]

    # Filter Data
    start_date = pd.to_datetime(start_date)
    end_date = pd.to_datetime(end_date)
    filtered_df = df[(df['Purchase_Date'] >= start_date) & (df['Purchase_Date'] <= end_date)]
    
    if category != 'All': filtered_df = filtered_df[filtered_df['Category'] == category]
    if city != 'All': filtered_df = filtered_df[filtered_df['City'] == city]
    if payment_method != 'All': filtered_df = filtered_df[filtered_df['Payment_Method'] == payment_method]
    
    # Calculate KPIs
    total_sales = filtered_df['Purchase_Amount'].sum()
    avg_purchase = filtered_df['Purchase_Amount'].mean()
    unique_customers = filtered_df['Customer_ID'].nunique()
    total_orders = len(filtered_df)
    
    # KPI Cards
    kpi_style = {'margin': '0', 'color': colors['walmart_blue']}
    val_style = {'margin': '10px 0', 'color': colors['text']}
    desc_style = {'margin': '0', 'color': '#888'}
    
    card1 = [html.H4('Total Sales', style=kpi_style), html.H2(f'${total_sales:,.2f}', style=val_style), html.P('Total Revenue', style=desc_style)]
    card2 = [html.H4('Avg Purchase', style=kpi_style), html.H2(f'${avg_purchase:,.2f}', style=val_style), html.P('Per Transaction', style=desc_style)]
    card3 = [html.H4('Unique Customers', style=kpi_style), html.H2(f'{unique_customers:,}', style=val_style), html.P('Distinct Clients', style=desc_style)]
    card4 = [html.H4('Total Orders', style=kpi_style), html.H2(f'{total_orders:,}', style=val_style), html.P('Transactions', style=desc_style)]
    
    # Charts
    cat_sales = filtered_df.groupby('Category')['Purchase_Amount'].sum().reset_index().sort_values('Purchase_Amount', ascending=False)
    fig_cat = px.bar(cat_sales, x='Category', y='Purchase_Amount', color='Purchase_Amount', color_continuous_scale=px.colors.sequential.Blues)
    fig_cat.update_layout(plot_bgcolor=colors['light_gray'], paper_bgcolor='white', font_color=colors['text'])
    
    pay_sales = filtered_df.groupby('Payment_Method')['Purchase_Amount'].sum().reset_index()
    fig_pay = px.pie(pay_sales, values='Purchase_Amount', names='Payment_Method', color_discrete_sequence=px.colors.sequential.Blues, hole=0.4)
    fig_pay.update_layout(plot_bgcolor=colors['light_gray'], paper_bgcolor='white')
    
    filtered_df['Month'] = filtered_df['Purchase_Date'].dt.strftime('%Y-%m')
    monthly = filtered_df.groupby('Month')['Purchase_Amount'].sum().reset_index().sort_values('Month')
    fig_trend = px.line(monthly, x='Month', y='Purchase_Amount', markers=True)
    fig_trend.update_traces(line_color=colors['walmart_blue'])
    fig_trend.update_layout(plot_bgcolor=colors['light_gray'], paper_bgcolor='white')
    
    gender_dist = filtered_df.groupby('Gender')['Customer_ID'].nunique().reset_index()
    fig_gender = px.pie(gender_dist, values='Customer_ID', names='Gender', color_discrete_sequence=[colors['walmart_blue'], colors['walmart_yellow']], hole=0.4)
    fig_gender.update_layout(plot_bgcolor=colors['light_gray'], paper_bgcolor='white')
    
    fig_age = px.histogram(filtered_df, x='Age', nbins=20, color_discrete_sequence=[colors['walmart_blue']])
    fig_age.update_layout(plot_bgcolor=colors['light_gray'], paper_bgcolor='white')
    
    # Word Cloud
    product_counts = filtered_df['Product_Name'].value_counts().to_dict()
    if product_counts:
        wc = WordCloud(width=800, height=400, background_color='white', colormap='Blues', max_words=100).generate_from_frequencies(product_counts)
        img = BytesIO()
        plt.figure(figsize=(10, 5))
        plt.imshow(wc, interpolation='bilinear')
        plt.axis('off')
        plt.tight_layout(pad=0)
        plt.savefig(img, format='png')
        plt.close()
        img.seek(0)
        wc_src = f"data:image/png;base64,{base64.b64encode(img.getvalue()).decode()}"
    else:
        wc_src = ""
        
    return card1, card2, card3, card4, fig_cat, fig_pay, fig_trend, fig_gender, fig_age, wc_src

if __name__ == '__main__':
    app.run(debug=True)