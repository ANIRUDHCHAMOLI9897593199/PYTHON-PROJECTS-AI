import streamlit as st
import pandas as pd
import plotly.express as px
import pydeck as pdk
from datetime import datetime

st.set_page_config(
    page_title="DisasterX AI",
    page_icon="🛰️",
    layout="wide"
)

# -------------------- DESIGN --------------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #07111f, #10283b);
    color: white;
}
[data-testid="stSidebar"] {
    background-color: #091725;
}
h1, h2, h3 {
    color: #54e3c2;
}
div[data-testid="stMetric"] {
    background: #102b3d;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #24536a;
}
</style>
""", unsafe_allow_html=True)

st.title("🛰️ DISASTERX AI")
st.subheader("Intelligent Disaster Management & Emergency Response")
st.caption("Hackathon prototype | Simulated data | Human review required")

# -------------------- SAMPLE DATABASE --------------------

SAMPLE_DATA = [
    {
        "ID": "DX-001",
        "Disaster": "Flood",
        "Location": "Delhi Demo Zone A",
        "Latitude": 28.6139,
        "Longitude": 77.2090,
        "Severity": "Critical",
        "People": 180,
        "Status": "Needs response",
        "Description": "Flooding reported in a low-lying area."
    },
    {
        "ID": "DX-002",
        "Disaster": "Earthquake",
        "Location": "Delhi Demo Zone B",
        "Latitude": 28.6250,
        "Longitude": 77.2150,
        "Severity": "High",
        "People": 45,
        "Status": "Team assigned",
        "Description": "Possible structural damage reported."
    },
    {
        "ID": "DX-003",
        "Disaster": "Medical Emergency",
        "Location": "Delhi Demo Zone C",
        "Latitude": 28.6060,
        "Longitude": 77.2250,
        "Severity": "High",
        "People": 15,
        "Status": "Needs response",
        "Description": "Medical assistance requested."
    },
    {
        "ID": "DX-004",
        "Disaster": "Blocked Road",
        "Location": "Delhi Demo Zone D",
        "Latitude": 28.6320,
        "Longitude": 77.1950,
        "Severity": "Medium",
        "People": 0,
        "Status": "Monitoring",
        "Description": "Road access may be obstructed."
    }
]

if "incidents" not in st.session_state:
    st.session_state.incidents = pd.DataFrame(SAMPLE_DATA)

if "activity" not in st.session_state:
    st.session_state.activity = [
        "DisasterX AI demo initialized"
    ]

# -------------------- TRIAGE ENGINE --------------------

def calculate_priority(row):
    severity_scores = {
        "Critical": 80,
        "High": 60,
        "Medium": 35,
        "Low": 15
    }

    score = severity_scores.get(row["Severity"], 15)

    score += min(int(row["People"]), 100) * 0.1

    if row["Status"] == "Needs response":
        score += 10

    return min(round(score), 100)


def recommend_actions(disaster, severity):
    actions = {
        "Flood": [
            "Verify the report with local responders.",
            "Assess safe access and water conditions.",
            "Request an authorized evacuation assessment if necessary."
        ],
        "Earthquake": [
            "Keep the public away from potentially unstable structures.",
            "Request assessment by trained emergency personnel.",
            "Check whether medical support is needed."
        ],
        "Medical Emergency": [
            "Contact qualified medical responders.",
            "Confirm the number of people needing assistance.",
            "Coordinate access for medical teams."
        ],
        "Blocked Road": [
            "Verify the reported obstruction.",
            "Coordinate safe alternate access with authorities."
        ],
        "Fire": [
            "Notify authorized fire and rescue services.",
            "Keep people away from the reported hazard."
        ]
    }

    result = actions.get(
        disaster,
        [
            "Verify the incident report.",
            "Identify assistance and access requirements.",
            "Escalate to the appropriate response coordinator."
        ]
    )

    if severity in ["Critical", "High"]:
        result.append(
            "Flag for immediate human review."
        )

    return result


df = st.session_state.incidents.copy()
df["Priority"] = df.apply(calculate_priority, axis=1)

# -------------------- NAVIGATION --------------------

page = st.sidebar.radio(
    "COMMAND CENTER",
    [
        "Dashboard",
        "Incident Intelligence",
        "Report Disaster",
        "Resource Planner",
        "Activity Log"
    ]
)

st.sidebar.markdown("---")
st.sidebar.success("Demo engine online")
st.sidebar.caption("All initial incident records are simulated.")

if st.sidebar.button("Reset demo incidents"):
    st.session_state.incidents = pd.DataFrame(SAMPLE_DATA)
    st.session_state.activity = ["Demo data reset"]
    st.rerun()

# -------------------- DASHBOARD --------------------

if page == "Dashboard":

    active = df[df["Status"] != "Resolved"]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Open Incidents",
        len(active)
    )

    col2.metric(
        "Critical Incidents",
        int((active["Severity"] == "Critical").sum())
    )

    col3.metric(
        "People Reported",
        int(active["People"].sum())
    )

    col4.metric(
        "Awaiting Response",
        int((active["Status"] == "Needs response").sum())
    )

    st.markdown("---")
    st.subheader("🌍 Geospatial Incident Intelligence")

    st.caption(
        "The map uses illustrative coordinates, not verified live incidents."
    )

    map_df = df.copy()

    color_map = {
        "Critical": [255, 60, 80, 220],
        "High": [255, 145, 60, 220],
        "Medium": [255, 205, 60, 220],
        "Low": [70, 220, 170, 220]
    }

    map_df["Color"] = map_df["Severity"].map(color_map)

    layer = pdk.Layer(
        "ScatterplotLayer",
        data=map_df,
        get_position="[Longitude, Latitude]",
        get_fill_color="Color",
        get_radius=1000,
        pickable=True,
        auto_highlight=True
    )

    view = pdk.ViewState(
        latitude=28.6139,
        longitude=77.2090,
        zoom=10,
        pitch=30
    )

    deck = pdk.Deck(
        layers=[layer],
        initial_view_state=view,
        tooltip={
            "html": """
            <b>{ID}</b><br/>
            Disaster: {Disaster}<br/>
            Severity: {Severity}<br/>
            Status: {Status}
            """
        }
    )

    st.pydeck_chart(deck, use_container_width=True)

    st.subheader("📊 Incident Analytics")

    chart = px.bar(
        df,
        x="Disaster",
        y="People",
        color="Severity",
        title="Reported People by Incident",
        color_discrete_map={
            "Critical": "#ff3c50",
            "High": "#ff914d",
            "Medium": "#ffcd3c",
            "Low": "#46dcaa"
        }
    )

    chart.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="white"
    )

    st.plotly_chart(chart, use_container_width=True)

    st.subheader("🚨 Priority Queue")

    st.dataframe(
        active.sort_values(
            "Priority",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

# -------------------- INCIDENT INTELLIGENCE --------------------

elif page == "Incident Intelligence":

    st.header("🧠 Incident Intelligence Engine")

    selected_id = st.selectbox(
        "Select an incident",
        df["ID"].tolist()
    )

    row = df[df["ID"] == selected_id].iloc[0]

    st.subheader(
        f"{row['ID']} — {row['Disaster']}"
    )

    st.write("Location:", row["Location"])
    st.write("Description:", row["Description"])
    st.write("Severity:", row["Severity"])

    st.progress(
        int(row["Priority"]) / 100,
        text=f"Prototype priority score: {row['Priority']}/100"
    )

    st.markdown("### Recommended response actions")

    for action in recommend_actions(
        row["Disaster"],
        row["Severity"]
    ):
        st.markdown(f"- {action}")

    st.warning(
        "Recommendations are rule-based examples, not verified AI predictions. "
        "Authorized personnel must make operational decisions."
    )

    status_options = [
        "Needs response",
        "Team assigned",
        "Monitoring",
        "Resolved"
    ]

    current_status = row["Status"]

    new_status = st.selectbox(
        "Update incident status",
        status_options,
        index=(
            status_options.index(current_status)
            if current_status in status_options
            else 0
        )
    )

    if st.button("Save status", type="primary"):
        st.session_state.incidents.loc[
            st.session_state.incidents["ID"] == selected_id,
            "Status"
        ] = new_status

        st.session_state.activity.insert(
            0,
            f"{datetime.now():%H:%M} — {selected_id}: {new_status}"
        )

        st.success("Incident status updated.")
        st.rerun()

# -------------------- REPORT A DISASTER --------------------

elif page == "Report Disaster":

    st.header("📡 Disaster Report Intake")

    st.info(
        "Reports are saved only in this running demo session. "
        "This form does not contact emergency services."
    )

    with st.form("disaster_form"):

        disaster = st.selectbox(
            "Disaster type",
            [
                "Flood",
                "Earthquake",
                "Medical Emergency",
                "Blocked Road",
                "Fire",
                "Other"
            ]
        )

        location = st.text_input(
            "Location or landmark"
        )

        severity = st.select_slider(
            "Reported severity",
            options=[
                "Low",
                "Medium",
                "High",
                "Critical"
            ],
            value="Medium"
        )

        people = st.number_input(
            "Estimated people affected",
            min_value=0,
            max_value=100000,
            value=1
        )

        latitude = st.number_input(
            "Latitude",
            min_value=-90.0,
            max_value=90.0,
            value=28.6139
        )

        longitude = st.number_input(
            "Longitude",
            min_value=-180.0,
            max_value=180.0,
            value=77.2090
        )

        description = st.text_area(
            "Incident description and help requested"
        )

        submit = st.form_submit_button(
            "Submit incident report"
        )

    if submit:

        if not location.strip() or not description.strip():
            st.error(
                "Enter both a location and an incident description."
            )

        else:
            number = len(st.session_state.incidents) + 1

            record = {
                "ID": f"DX-{number:03d}",
                "Disaster": disaster,
                "Location": location.strip(),
                "Latitude": latitude,
                "Longitude": longitude,
                "Severity": severity,
                "People": int(people),
                "Status": "Needs response",
                "Description": description.strip()
            }

            st.session_state.incidents = pd.concat(
                [
                    st.session_state.incidents,
                    pd.DataFrame([record])
                ],
                ignore_index=True
            )

            st.session_state.activity.insert(
                0,
                f"{datetime.now():%H:%M} — New report {record['ID']}"
            )

            st.success(
                f"Incident {record['ID']} added successfully."
            )

            st.rerun()

# -------------------- RESOURCE PLANNER --------------------

elif page == "Resource Planner":

    st.header("🚑 Emergency Resource Planner")

    st.caption(
        "Illustrative planning estimates; not an operational dispatch system."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        teams = st.number_input(
            "Available rescue teams",
            min_value=0,
            value=6
        )

    with col2:
        medical = st.number_input(
            "Medical units",
            min_value=0,
            value=3
        )

    with col3:
        shelters = st.number_input(
            "Available shelter spaces",
            min_value=0,
            value=500
        )

    open_df = df[df["Status"] != "Resolved"].copy()

    open_people = int(open_df["People"].sum())

    st.markdown("### Resource overview")

    a, b, c = st.columns(3)

    a.metric(
        "Open incidents",
        len(open_df)
    )

    b.metric(
        "People reported",
        open_people
    )

    c.metric(
        "Estimated shelter-space gap",
        max(0, open_people - shelters)
    )

    st.markdown("### Prioritized incident list")

    st.dataframe(
        open_df.sort_values(
            "Priority",
            ascending=False
        )[
            [
                "ID",
                "Disaster",
                "Location",
                "Severity",
                "People",
                "Priority",
                "Status"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    st.write(f"Available rescue teams: {teams}")
    st.write(f"Available medical units: {medical}")

    st.download_button(
        "Export incident plan as CSV",
        data=open_df.to_csv(index=False),
        file_name="disaster_response_plan.csv",
        mime="text/csv"
    )

# -------------------- ACTIVITY LOG --------------------

elif page == "Activity Log":

    st.header("📋 System Activity Log")

    for item in st.session_state.activity:
        st.markdown(f"- {item}")

    st.markdown("---")

    st.download_button(
        "Export all incident records",
        data=st.session_state.incidents.to_csv(index=False),
        file_name="disasterx_incidents.csv",
        mime="text/csv"
    )

# -------------------- FOOTER --------------------

st.markdown("---")

st.caption(
    "DISASTERX AI | Hackathon prototype | Simulated data | "
    "Human verification required"
)