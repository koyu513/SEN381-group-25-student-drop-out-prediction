from pathlib import Path
import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

df = pd.read_csv(Path(__file__).parent / "student_clean.csv")
ORDER = ["Dropout", "Enrolled", "Graduate"]
COL = {"Dropout": "#C0392B", "Enrolled": "#E0A030", "Graduate": "#1F7A5C"}
AGES = ["19 or under", "20-22", "23-27", "28+"]

app = Dash(__name__, title="Student Dropout Monitor")
server = app.server

def card(label, value, cid):
    return html.Div([html.Div(label, className="lbl"), html.Div(value, id=cid, className="val")], className="card")

def block(gid, cid):
    return html.Div([dcc.Graph(id=gid), html.P(id=cid, className="finding")], className="block")

app.layout = html.Div([
    html.H1("Student Dropout and Academic Success"),
    html.P("Group 25 | SEN381 | UCI dataset 697, 4,424 students at a Portuguese polytechnic", className="sub"),
    html.Div([
        dcc.Dropdown(sorted(df.course_name.unique()), multi=True, placeholder="All courses", id="course"),
        dcc.Dropdown(["Female", "Male"], multi=True, placeholder="All genders", id="gender"),
        dcc.Dropdown(AGES, multi=True, placeholder="All age bands", id="age"),
    ], className="filters"),
    html.Div([card("Students", "", "k1"), card("Dropout rate", "", "k2"), card("Graduate rate", "", "k3"), card("Avg units approved, sem 2", "", "k4")], className="cards"),
    html.Div([block("g_out", "c_out"), block("g_fin", "c_fin")], className="row"),
    html.Div([block("g_units", "c_units"), block("g_age", "c_age")], className="row"),
    block("g_course", "c_course"),
    html.P("Dropout rate = share of students whose outcome is Dropout. Source: UCI Machine Learning Repository.", className="foot"),
], className="page")

def style(fig, h=340):
    fig.update_layout(height=h, margin=dict(l=10, r=10, t=50, b=10), plot_bgcolor="white", font=dict(size=13), title_font_size=15, legend_title=None)
    return fig

@app.callback(
    [Output(i, "children") for i in ["k1", "k2", "k3", "k4"]] + [Output(i, "figure") for i in ["g_out", "g_fin", "g_units", "g_age", "g_course"]] + [Output(i, "children") for i in ["c_out", "c_fin", "c_units", "c_age", "c_course"]],
    [Input("course", "value"), Input("gender", "value"), Input("age", "value")])
def update(course, gender, age):
    d = df
    if course: d = d[d.course_name.isin(course)]
    if gender: d = d[d.gender.isin(gender)]
    if age: d = d[d.age_band.isin(age)]
    if d.empty:
        e = style(px.scatter(title="No students match these filters"))
        return "0", "-", "-", "-", e, e, e, e, e, *["No students match these filters."] * 5
    n = len(d)
    rate = lambda s: round((s == "Dropout").mean() * 100, 1)
    c = d.Target.value_counts().reindex(ORDER).fillna(0).reset_index(); c.columns = ["Outcome", "Students"]
    f_out = style(px.bar(c, x="Outcome", y="Students", color="Outcome", color_discrete_map=COL, text="Students", title="Outcomes"))
    f_out.update_layout(showlegend=False)
    PRE = {"tuition": "Tuition: ", "debtor": "", "scholarship": ""}
    fin = pd.concat([d.groupby(k)["Target"].apply(rate).rename("Dropout rate (%)").reset_index().rename(columns={k: "Group"}).assign(Group=lambda x, k=k: PRE[k] + x["Group"]) for k in ["tuition", "debtor", "scholarship"]])
    f_fin = style(px.bar(fin, x="Group", y="Dropout rate (%)", text="Dropout rate (%)", title="Dropout rate by financial status", color_discrete_sequence=["#1F4E79"]))
    u = d.groupby("Target")[["Curricular units 1st sem (approved)", "Curricular units 2nd sem (approved)"]].mean().round(1).reindex(ORDER).dropna().reset_index()
    u.columns = ["Outcome", "Semester 1", "Semester 2"]
    f_units = style(px.bar(u.melt("Outcome", var_name="Semester", value_name="Units approved"), x="Outcome", y="Units approved", color="Semester", barmode="group", text="Units approved", title="Average curricular units approved", color_discrete_sequence=["#7FA6C9", "#1F4E79"]))
    a = d.groupby("age_band")["Target"].apply(rate).reindex(AGES).dropna().reset_index(); a.columns = ["Age at enrollment", "Dropout rate (%)"]
    f_age = style(px.bar(a, x="Age at enrollment", y="Dropout rate (%)", text="Dropout rate (%)", title="Dropout rate by age at enrollment", color_discrete_sequence=["#C0392B"]))
    cs = d.groupby("course_name")["Target"].agg(n="size", rate=rate).reset_index(); cs = cs[cs.n >= 30].sort_values("rate")
    f_course = style(px.bar(cs, x="rate", y="course_name", orientation="h", text="rate", hover_data={"n": True}, title="Dropout rate by course (courses with 30+ students)", labels={"rate": "Dropout rate (%)", "course_name": ""}, color_discrete_sequence=["#C0392B"]), h=max(320, 28 * len(cs) + 90))
    pct = lambda g, v: round((g == v).mean() * 100, 1)
    c_out = f"Finding: {rate(d.Target)}% of the {n:,} selected students dropped out, {pct(d.Target, 'Graduate')}% graduated and {pct(d.Target, 'Enrolled')}% are still enrolled."
    t = d.groupby("tuition")["Target"].apply(rate)
    c_fin = (f"Finding: students behind on tuition drop out at {t['Behind']}%, against {t['Up to date']}% for those up to date." if {"Behind", "Up to date"} <= set(t.index) else "Finding: this selection has only one tuition group, so no comparison is shown.")
    um = d.groupby("Target")["Curricular units 2nd sem (approved)"].mean().round(1)
    c_units = (f"Finding: dropouts passed {um['Dropout']} units in semester 2 on average, against {um['Graduate']} for graduates." if {"Dropout", "Graduate"} <= set(um.index) else "Finding: this selection lacks dropouts or graduates, so no comparison is shown.")
    c_age = (f"Finding: only the {a.iloc[0, 0]} group is in this selection, with dropout at {a.iloc[0, 1]}%." if len(a) < 2 else f"Finding: dropout is highest for the {a.loc[a['Dropout rate (%)'].idxmax(), 'Age at enrollment']} group at {a['Dropout rate (%)'].max()}% and lowest for {a.loc[a['Dropout rate (%)'].idxmin(), 'Age at enrollment']} at {a['Dropout rate (%)'].min()}%.")
    c_course = (f"Finding: only {cs.iloc[0].course_name} is in this selection, with dropout at {cs.iloc[0].rate}%." if len(cs) == 1 else f"Finding: dropout ranges from {cs.rate.min()}% in {cs.iloc[0].course_name} to {cs.rate.max()}% in {cs.iloc[-1].course_name}." if len(cs) > 1 else "Finding: no course in this selection has 30 or more students.")
    for f in (f_out, f_fin, f_units, f_age, f_course): f.update_traces(textposition="outside", cliponaxis=False)
    return f"{n:,}", f"{rate(d.Target)}%", f"{round((d.Target == 'Graduate').mean() * 100, 1)}%", f"{d['Curricular units 2nd sem (approved)'].mean():.1f}", f_out, f_fin, f_units, f_age, f_course, c_out, c_fin, c_units, c_age, c_course

if __name__ == "__main__":
    import os
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8050)), debug=False)
