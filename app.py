"""
Umrah Journey Planner
Three crewAI agents plan an Umrah trip. Streamlit is the interface, Groq is the LLM.

Run:  streamlit run app.py
"""
import os

import streamlit as st
from crewai import LLM, Agent, Crew, Process, Task
from dotenv import load_dotenv

st.set_page_config(page_title="Umrah Journey Planner", page_icon="🕋", layout="wide")
load_dotenv()  # local: reads GROQ_API_KEY from the .env file

# Deployed: the key comes from Streamlit Secrets
if not os.getenv("GROQ_API_KEY"):
    try:
        os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]
    except Exception:
        pass


# =====================================================================
# 1. THE AI PART: agents, tasks and crew
# =====================================================================
def plan_umrah(trip, on_step):
    llm = LLM(model="groq/llama-3.3-70b-versatile", api_key=os.getenv("GROQ_API_KEY"))

    # --- Agents: who does the work ---
    route_agent = Agent(
        role="Umrah Route Researcher",
        goal="Find the best routes from the departure city to Makkah and Madinah",
        backstory="Experienced Umrah consultant who knows flights to Jeddah/Madinah "
                  "and transfers between Makkah and Madinah.",
        llm=llm,
    )
    itinerary_agent = Agent(
        role="Umrah Itinerary Planner",
        goal="Create a realistic day-by-day Umrah schedule",
        backstory="Plans trips for families and elderly pilgrims, balancing "
                  "worship, travel and rest.",
        llm=llm,
    )
    budget_agent = Agent(
        role="Umrah Budget and Visa Advisor",
        goal="Estimate the budget and list visa and document requirements",
        backstory="Expert in Umrah costs, the visa process and required documents.",
        llm=llm,
    )

    # --- Tasks: what each agent must do ---
    route_task = Task(
        description=f"Suggest 3 Umrah route options from {trip['city']} for "
                    f"{trip['people']} person(s) travelling in {trip['month']}. "
                    f"Preferred style: {trip['route']}. Cover flights, Jeddah or "
                    "Madinah entry, and Makkah-Madinah transfer. Recommend the best one.",
        expected_output="3 route options with pros/cons and one recommendation, in markdown.",
        agent=route_agent,
    )
    itinerary_task = Task(
        description=f"Using the recommended route, create a {trip['days']}-day itinerary: "
                    f"{trip['makkah']} days in Makkah and {trip['madinah']} days in Madinah. "
                    "Include travel days, Umrah timing, ziyarat and rest.",
        expected_output="Day-by-day itinerary in markdown, one heading per day.",
        agent=itinerary_agent,
    )
    budget_task = Task(
        description=f"For a {trip['budget']} trip from {trip['city']}, {trip['people']} "
                    f"person(s), {trip['days']} days: estimate the cost (flights, hotel, "
                    "transport, food, visa) and list visa and document requirements. "
                    "State that rules must be verified from official sources.",
        expected_output="Budget table in PKR and a document checklist, in markdown.",
        agent=budget_agent,
    )

    # --- Crew: runs the tasks one after another ---
    crew = Crew(
        agents=[route_agent, itinerary_agent, budget_agent],
        tasks=[route_task, itinerary_task, budget_task],
        process=Process.sequential,
        task_callback=lambda out: on_step(f"✅ {out.agent} finished"),
    )
    return [t.raw for t in crew.kickoff().tasks_output]


# =====================================================================
# 2. THE LOOK: styling and header
# =====================================================================
st.markdown("""
<style>
.hero {background: linear-gradient(135deg,#0b3d2e,#1b7f5c); color:#fff; padding:30px 34px;
       border-radius:18px; border-bottom:5px solid #d4a73c; margin-bottom:20px;}
.hero h1 {margin:0; color:#fff; font-size:2.1rem;}
.hero .ar {font-size:1.3rem; color:#f0d28a; margin-bottom:4px;}
.hero p {margin:6px 0 0 0; opacity:.92;}
.step {border:1px solid rgba(128,128,128,.3); border-top:4px solid #d4a73c;
       border-radius:14px; padding:16px 18px; height:100%;}
.step h4 {margin:0 0 6px 0;}
.step p {margin:0; opacity:.85; font-size:.93rem;}
</style>
<div class="hero">
  <div class="ar">رحلة العمرة</div>
  <h1>Umrah Journey Planner</h1>
  <p>Three AI agents research your route, plan your days and estimate your budget.</p>
</div>
""", unsafe_allow_html=True)


# =====================================================================
# 3. THE INPUTS: sidebar
# =====================================================================
with st.sidebar:
    st.header("🧳 Your trip")
    if not os.getenv("GROQ_API_KEY"):
        key = st.text_input("Groq API key", type="password")
        if key:
            os.environ["GROQ_API_KEY"] = key

    city = st.text_input("Departure city", "Karachi")
    people = st.number_input("Travelers", 1, 20, 2)
    month = st.selectbox("Travel month", ["January", "February", "March", "April", "May",
                                          "June", "July", "August", "September", "October",
                                          "November", "December"])
    days = st.slider("Total days", 5, 21, 10)
    makkah = st.slider("Days in Makkah", 1, days - 1, days // 2)
    st.caption(f"Days in Madinah: **{days - makkah}**")
    budget = st.selectbox("Budget level", ["Economy", "Standard", "Premium"], index=1)
    route = st.selectbox("Route preference", ["Cheapest", "Fastest / direct",
                                              "Most comfortable", "Any"])
    go = st.button("🕋 Plan my Umrah", type="primary", use_container_width=True)


# =====================================================================
# 4. RUN THE AGENTS
# =====================================================================
if go:
    if not os.getenv("GROQ_API_KEY"):
        st.error("Please add your GROQ_API_KEY (in .env, Secrets, or the sidebar).")
        st.stop()

    trip = {"city": city or "Karachi", "people": int(people), "month": month, "days": days,
            "makkah": makkah, "madinah": days - makkah, "budget": budget, "route": route}

    status = st.status("The agents are planning your journey...", expanded=True)
    try:
        routes, itinerary, costs = plan_umrah(trip, status.write)
        st.session_state.result = {"trip": trip, "routes": routes,
                                   "itinerary": itinerary, "costs": costs}
        status.update(label="Your plan is ready", state="complete", expanded=False)
    except Exception as e:
        status.update(label="Something went wrong", state="error")
        st.error(f"{e}")


# =====================================================================
# 5. SHOW THE RESULT (or the welcome screen)
# =====================================================================
res = st.session_state.get("result")

if not res:
    st.subheader("How it works")
    c1, c2, c3 = st.columns(3)
    c1.markdown('<div class="step"><h4>1 · 🧭 Route Researcher</h4><p>Finds flights, airports '
                'and the Makkah to Madinah transfer.</p></div>', unsafe_allow_html=True)
    c2.markdown('<div class="step"><h4>2 · 🗓️ Itinerary Planner</h4><p>Builds a balanced '
                'day-by-day schedule for worship and rest.</p></div>', unsafe_allow_html=True)
    c3.markdown('<div class="step"><h4>3 · 💰 Budget & Visa Advisor</h4><p>Estimates the cost '
                'and lists the documents you need.</p></div>', unsafe_allow_html=True)
    st.write("")
    st.info("👈 Fill in your trip in the sidebar and press **Plan my Umrah**.")
else:
    t = res["trip"]
    a, b, c, d = st.columns(4)
    a.metric("From", t["city"])
    b.metric("Duration", f"{t['days']} days")
    c.metric("Travelers", t["people"])
    d.metric("Budget", t["budget"])

    tab1, tab2, tab3 = st.tabs(["🧭 Routes", "🗓️ Itinerary", "💰 Budget & Visa"])
    tab1.markdown(res["routes"])
    tab2.markdown(res["itinerary"])
    tab3.markdown(res["costs"])

    full = f"# Routes\n{res['routes']}\n\n# Itinerary\n{res['itinerary']}\n\n# Budget & Visa\n{res['costs']}"
    st.download_button("⬇️ Download my plan", full, file_name="umrah_plan.md")

st.caption("AI-generated estimates. Prices and visa rules change, so confirm with "
           "official sources (e.g. Nusuk) or a licensed agent.")