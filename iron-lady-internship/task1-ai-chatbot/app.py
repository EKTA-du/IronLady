import streamlit as st
import json
import os
from openai import OpenAI
from typing import Dict, List

# Initialize OpenAI client (use your API key)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Load Iron Lady knowledge base
def load_knowledge_base():
    return {
        "programs": [
            {
                "name": "Tech Accelerator Program",
                "description": "Comprehensive coding bootcamp for women starting in tech",
                "duration": "6 months",
                "prerequisites": "No coding experience required",
                "outcomes": "Full-stack developer skills, portfolio projects, job placement support",
                "ideal_for": "Career switchers, beginners in tech"
            },
            {
                "name": "Leadership Excellence",
                "description": "Executive leadership development for women managers",
                "duration": "4 months",
                "prerequisites": "3+ years work experience, management role",
                "outcomes": "Strategic leadership, team management, executive presence",
                "ideal_for": "Mid-career professionals, aspiring executives"
            },
            {
                "name": "Data Science Masters",
                "description": "Advanced data science and ML program",
                "duration": "8 months",
                "prerequisites": "Basic Python knowledge, statistics background",
                "outcomes": "ML modeling, data engineering, AI applications",
                "ideal_for": "Analysts, software engineers, STEM graduates"
            }
        ],
        "services": [
            "1-on-1 Mentorship",
            "Career Coaching",
            "Interview Preparation",
            "Resume Building",
            "Networking Events"
        ],
        "process": [
            "Step 1: Free consultation call",
            "Step 2: Program recommendation",
            "Step 3: Application submission",
            "Step 4: Enrollment confirmation",
            "Step 5: Program commencement"
        ]
    }

def get_ai_recommendation(user_query: str, user_context: Dict) -> str:
    """Get AI-powered response based on user query and context"""
    
    knowledge_base = load_knowledge_base()
    
    prompt = f"""
    You are Iron Lady's AI Career Advisor. Help users navigate programs and services.
    
    Available Programs:
    {json.dumps(knowledge_base['programs'], indent=2)}
    
    Services:
    {json.dumps(knowledge_base['services'], indent=2)}
    
    Enrollment Process:
    {json.dumps(knowledge_base['process'], indent=2)}
    
    User Query: {user_query}
    
    User Context: {json.dumps(user_context, indent=2)}
    
    Provide a helpful, personalized response that:
    1. Directly addresses the query
    2. Recommends relevant programs/services if appropriate
    3. Explains the next steps
    4. Keeps the tone supportive and professional
    5. Reference specific Iron Lady offerings when relevant
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are an expert career advisor for Iron Lady, a women's career development platform."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=500
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"I recommend exploring our Tech Accelerator Program for beginners or Leadership Excellence for experienced professionals. Visit iamironlady.com for details."

# Streamlit UI
def main():
    st.set_page_config(page_title="Iron Lady Career Advisor", page_icon="👩‍💼")
    
    st.title("👩‍💼 Iron Lady AI Career Advisor")
    st.markdown("### Get personalized program recommendations for your career growth")
    
    # Initialize session state
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "user_context" not in st.session_state:
        st.session_state.user_context = {
            "background": "",
            "goals": "",
            "experience_level": ""
        }
    
    # Sidebar for user context
    with st.sidebar:
        st.header("Tell us about yourself")
        st.session_state.user_context["experience_level"] = st.selectbox(
            "Current experience level",
            ["Beginner (0-2 years)", "Intermediate (2-5 years)", "Advanced (5+ years)"]
        )
        st.session_state.user_context["background"] = st.text_input("Current role/background")
        st.session_state.user_context["goals"] = st.text_input("Career goals")
        
        if st.button("Update Profile"):
            st.success("Profile updated!")
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask about programs, services, or career advice..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Get AI response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = get_ai_recommendation(prompt, st.session_state.user_context)
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
    
    # Quick action buttons
    st.divider()
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🤔 Which program for me?"):
            st.chat_input("Which Iron Lady program is best for my career goals?", key="q1")
    with col2:
        if st.button("📅 Application process"):
            st.chat_input("How do I apply to Iron Lady programs?", key="q2")
    with col3:
        if st.button("💼 Career services"):
            st.chat_input("What career support services do you offer?", key="q3")

if __name__ == "__main__":
    main()