import streamlit as st
import pandas as pd
import plotly.express as px
import kagglehub
import os
import re

# Page config
st.set_page_config(page_title="India Paper Leaks Dashboard", layout="wide")

# --- Color palette ---
ERA_COLORS = {
    "UPA (2004-May2014)": "#3E7CB1",   # muted blue
    "NDA (May2014-now)": "#E8743B",    # warm orange
}
SEQUENTIAL_SCALE = px.colors.sequential.Teal  # for single-series bars

# --- Custom styling ---
# --- Custom styling ---
st.markdown("""
    <style>
    .stApp { background-color: #F5F1E8; }
    
    h1, h2, h3, h4, h5, h6, p, span, div, label, 
    .stMarkdown, .stMetric, .stSelectbox, .stDataFrame {
        font-family: 'Times New Roman', Times, serif !important;
        color: #2B2B2B !important;
    }
    
    /* Exclude icon fonts so icons render correctly */
    [data-testid="stIconMaterial"], 
    .material-symbols-outlined,
    .material-symbols-rounded {
        font-family: 'Material Symbols Rounded' !important;
    }
    </style>
""", unsafe_allow_html=True)

def clean_area(area):
    if pd.isna(area):
        return area
    cleaned = re.sub(r'\s*\(.*?\)', '', area).strip()
    return cleaned

def clean_action(action):
    if pd.isna(action):
        return action
    raw_parts = action.split('+')
    parts = [p.strip() for p in raw_parts]
    cleaned_parts = []
    for p in parts:
        if p.startswith('Probe'):
            cleaned_parts.append('Probe')
        else:
            cleaned_parts.append(p)
    seen = set()
    unique_parts = []
    for p in cleaned_parts:
        if p not in seen:
            seen.add(p)
            unique_parts.append(p)
    action_order = ['Exam cancelled', 'Retest', 'Arrests-FIR', 'Probe', 'None reported']
    def sort_key(item):
        if item in action_order:
            return action_order.index(item)
        return len(action_order)
    unique_parts.sort(key=sort_key)
    return ' + '.join(unique_parts)

# Load data
@st.cache_data
def load_data():
    path = kagglehub.dataset_download("sujaynadkarni/india-paper-leaks-from-2004-to-2026")
    df = pd.read_csv(os.path.join(path, "paper_leaks.csv"))
    df['date'] = pd.to_datetime(df['date'])
    df['year'] = df['date'].dt.year
    
    df['area'] = df['area'].apply(clean_area)
    df.loc[df['area'].str.contains('Bihar', na=False), 'area'] = 'Bihar'
    df['action_taken'] = df['action_taken'].apply(clean_action)
    return df

df = load_data()

st.title("India Exam Paper Leaks Dashboard (2004–2026)")
st.markdown("Tracking exam paper leak incidents across Indian government eras")

# --- Headline metrics ---
col1, col2, col3 = st.columns(3)
col1.metric("Total Incidents", len(df))
col2.metric("UPA Era", len(df[df['era'] == 'UPA (2004-May2014)']))
col3.metric("NDA Era", len(df[df['era'] == 'NDA (May2014-now)']))

st.divider()

# --- Row 1: Era comparison (raw + normalized), side by side ---
st.subheader("Leaks by Government Era")

era_counts = df['era'].value_counts().reset_index()
era_counts.columns = ['era', 'count']
era_years = {'UPA (2004-May2014)': 10, 'NDA (May2014-now)': 12}
era_counts['years'] = era_counts['era'].map(era_years)
era_counts['per_year'] = (era_counts['count'] / era_counts['years']).round(2)

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    fig1 = px.bar(era_counts, x='era', y='count', color='era',
                  color_discrete_map=ERA_COLORS,
                  title="Total Leak Incidents by Era",
                  text='count')
    fig1.update_traces(textposition='outside')
    fig1.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)',
                        paper_bgcolor='rgba(0,0,0,0)', font_color='#2B2B2B', font_family="Times New Roman", title_font=dict(color='#2B2B2B', family="Times New Roman", size=18))
    st.plotly_chart(fig1, width='stretch')

with chart_col2:
    fig2 = px.bar(era_counts, x='era', y='per_year', color='era',
                  color_discrete_map=ERA_COLORS,
                  title="Average Leaks per Year by Era",
                  text='per_year')
    fig2.update_traces(textposition='outside')
    fig2.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)',
                        paper_bgcolor='rgba(0,0,0,0)', font_color='#2B2B2B', font_family="Times New Roman", title_font=dict(color='#2B2B2B', family="Times New Roman", size=18))
    st.plotly_chart(fig2, width='stretch')

st.divider()

# --- Row 2: Interactive filtered trend (moved up) ---
st.subheader("Explore: Leaks Over Time by Era and Area")

col_a, col_b = st.columns(2)

with col_a:
    era_options = ["All"] + sorted(df['era'].unique().tolist())
    selected_era = st.selectbox("Select Government Era", era_options)

if selected_era == "All":
    filtered_for_area = df
else:
    filtered_for_area = df[df['era'] == selected_era]

with col_b:
    area_options = ["All"] + sorted(filtered_for_area['area'].unique().tolist())
    selected_area = st.selectbox("Select State / Area", area_options)

filtered_df = df.copy()
if selected_era != "All":
    filtered_df = filtered_df[filtered_df['era'] == selected_era]
if selected_area != "All":
    filtered_df = filtered_df[filtered_df['area'] == selected_area]

st.write(f"Showing **{len(filtered_df)}** incidents matching your filters")

if len(filtered_df) > 0:
    yearly_filtered = filtered_df.groupby('year').size().reset_index(name='count')
    fig_trend = px.line(yearly_filtered, x='year', y='count', markers=True,
                         title=f"Yearly Leak Incidents — Era: {selected_era}, Area: {selected_area}",
                         color_discrete_sequence=["#4FD1C5"])
    fig_trend.update_traces(line=dict(width=3), marker=dict(size=8))
    fig_trend.update_layout(plot_bgcolor='rgba(0,0,0,0)',
                             paper_bgcolor='rgba(0,0,0,0)', font_color='#2B2B2B', font_family="Times New Roman", title_font=dict(color='#2B2B2B', family="Times New Roman", size=18))
    st.plotly_chart(fig_trend, width='stretch')

    with st.expander("View filtered incident details"):
        st.dataframe(filtered_df[['incident_id', 'date', 'exam_name', 'area',
                                    'leak_status', 'action_taken', 'confidence']])
else:
    st.info("No incidents match this filter combination.")

st.divider()


# --- Helper for percentage bars with count on hover ---
def make_pct_bar(data, x_col, y_col, title, color_col=None, color_map=None, height=500):
    data = data.copy()
    total = data[x_col].sum()
    data['pct'] = (data[x_col] / total * 100).round(1)

    if color_col:
        fig = px.bar(data, x='pct', y=y_col, color=color_col, orientation='h',
                     title=title, height=height,
                     color_discrete_map=color_map,
                     custom_data=[x_col])
    else:
        fig = px.bar(data, x='pct', y=y_col, orientation='h',
                     title=title, height=height,
                     color='pct', color_continuous_scale=SEQUENTIAL_SCALE,
                     custom_data=[x_col])
        fig.update_layout(coloraxis_showscale=False)

    fig.update_traces(
        hovertemplate="<b>%{y}</b><br>Count: %{customdata[0]}<br>Share: %{x:.1f}%<extra></extra>"
    )
    fig.update_layout(
        yaxis={'categoryorder': 'total ascending'},
        xaxis_title="Share of Incidents (%)",
        plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
        font_color='#2B2B2B', font_family="Times New Roman", title_font=dict(color='#2B2B2B', family="Times New Roman", size=18)
    )
    return fig


# --- State-wise breakdown ---
st.subheader("Leaks by State / Area")
area_counts = df['area'].value_counts().reset_index()
area_counts.columns = ['area', 'count']
fig_state = make_pct_bar(area_counts, 'count', 'area',
                          "Share of Total Incidents by State/Area", height=650)
st.plotly_chart(fig_state, width='stretch')

# State breakdown split by era
st.subheader("Leaks by State, Split by Era")
area_era = df.groupby(['area', 'era']).size().reset_index(name='count')
fig_state_era = make_pct_bar(area_era, 'count', 'area',
                              "State-wise Share of Leaks by Era",
                              color_col='era', color_map=ERA_COLORS, height=750)
st.plotly_chart(fig_state_era, width='stretch')

st.divider()

# --- Expanded action_taken ---
st.subheader("Actions Taken (Expanded)")

actions_expanded = df['action_taken'].dropna().str.split('+').explode().str.strip()
action_counts = actions_expanded.value_counts().reset_index()
action_counts.columns = ['action', 'count']

fig_actions = make_pct_bar(action_counts, 'count', 'action',
                            "Share of Each Action Type Across All Incidents", height=500)
st.plotly_chart(fig_actions, width='stretch')

st.caption("Note: Categories are not mutually exclusive — an incident with multiple actions "
           "(e.g. arrest + investigation) is counted in each relevant category. "
           "Percentages will not sum to 100%.")


# Same, but split by era
st.subheader("Actions Taken by Era")
df_actions_era = df[['era', 'action_taken']].dropna().copy()
df_actions_era['action_taken'] = df_actions_era['action_taken'].str.split('+')
df_actions_era = df_actions_era.explode('action_taken')
df_actions_era['action_taken'] = df_actions_era['action_taken'].str.strip()
action_era_counts = df_actions_era.groupby(['action_taken', 'era']).size().reset_index(name='count')

fig_actions_era = make_pct_bar(action_era_counts, 'count', 'action_taken',
                                "Share of Actions Taken, Split by Era",
                                color_col='era', color_map=ERA_COLORS, height=500)
st.plotly_chart(fig_actions_era, width='stretch')


st.divider()

st.subheader("Connect with Me")

st.markdown(
    """
    <div style='text-align: center; padding: 20px 0;'>
        <p style='font-size: 18px; margin-bottom: 15px;'>
            Built by <b>Atul Bharti</b>
        </p>
        <p>
            <a href='https://www.linkedin.com/in/atul-bharti-/' target='_blank' style='margin: 0 15px; text-decoration: none; color: #2B2B2B;'>LinkedIn</a>
            &nbsp;•&nbsp;
            <a href='https://github.com/atulbharti1' target='_blank' style='margin: 0 15px; text-decoration: none; color: #2B2B2B;'>GitHub</a>
            &nbsp;•&nbsp;
            <a href='https://www.instagram.com/trailsofatul/' target='_blank' style='margin: 0 15px; text-decoration: none; color: #2B2B2B;'>Instagram</a>
            &nbsp;•&nbsp;
            <a href='https://www.youtube.com/@atulbharti1' target='_blank' style='margin: 0 15px; text-decoration: none; color: #2B2B2B;'>YouTube</a>
        </p>
    </div>
    """,
    unsafe_allow_html=True
)