"""
AI-Powered Guest Inquiry Assistant for Eldorado Home Rentals
Built by Michael Zhang | www.eldoradohomerentals.com

This tool helps prioritize and respond to guest inquiries by:
- Scoring guests based on booking potential and fit
- Extracting key details from unstructured messages
- Flagging high-value opportunities (long stays, corporate, photo shoots)
- Drafting personalized responses
"""

import streamlit as st
import anthropic
import json
from datetime import datetime

# Page config
st.set_page_config(
    page_title="Guest Inquiry Assistant | Eldorado Home Rentals",
    page_icon="🏠",
    layout="wide"
)

# Custom CSS matching Eldorado brand
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700&family=Inter:wght@300;400;500;600&display=swap');
    
    .main-header {
        font-family: 'Playfair Display', serif;
        font-size: 2.5rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
        color: #1a1a1a;
    }
    .sub-header {
        font-family: 'Inter', sans-serif;
        font-size: 1.1rem;
        color: #666;
        margin-bottom: 2rem;
        font-weight: 300;
    }
    .score-high {
        background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
        border: none;
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
    }
    .score-medium {
        background: linear-gradient(135deg, #fff3cd 0%, #ffeeba 100%);
        border: none;
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
    }
    .score-low {
        background: linear-gradient(135deg, #f8d7da 0%, #f5c6cb 100%);
        border: none;
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
    }
    .stButton > button {
        background-color: #1a1a1a;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 2rem;
        font-family: 'Inter', sans-serif;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        background-color: #333;
        transform: translateY(-1px);
    }
    .property-tag {
        display: inline-block;
        background-color: #f5f5f5;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.85rem;
        margin-right: 8px;
        margin-bottom: 8px;
    }
    div[data-testid="stSidebar"] {
        background-color: #fafafa;
    }
</style>
""", unsafe_allow_html=True)

# Header with Eldorado branding
st.markdown('<p class="main-header">🏠 Eldorado Guest Inquiry Assistant</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">AI-powered guest screening and response generation for your Las Vegas rental properties</p>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://images.squarespace-cdn.com/content/v1/67ead288d1d22b65b807b97b/14e1c5aa-f610-4861-bec6-ebee1426a489/eldorado+%281%29.png", width=200)
    
    st.header("⚙️ Configuration")
    api_key = st.text_input("Anthropic API Key", type="password", help="Get your API key at console.anthropic.com")
    
    st.divider()
    
    st.header("🏡 Your Properties")
    st.markdown("""
    **Eldorado Ln**
    - Resort-style, pool, white kitchen
    - Best for: Families, photo shoots
    
    **Katie Ave**
    - Modern smart home, private backyard
    - Best for: Professionals, small groups
    
    **Runestone St**
    - Japanese wabi-sabi, mountain views
    - Best for: Creatives, couples, influencers
    """)
    
    st.divider()
    
    st.header("📊 Guest Scoring")
    st.markdown("""
    **Priority Guests (8-10):**
    - 14+ night stays
    - Corporate/relocation
    - Photo shoot bookings
    - Clear dates & budget
    
    **Good Fit (5-7):**
    - 7-13 night stays
    - Traveling professionals
    - Small families
    
    **Standard (1-4):**
    - Weekend stays
    - Large groups (party risk)
    - Vague inquiries
    """)

# Sample inquiries
SAMPLE_INQUIRIES = {
    "High Value - Corporate Relocation": """Hi there,

I'm relocating to Las Vegas for a 3-month work assignment starting March 1st. I'm a software engineer working remotely for a Bay Area company and need a quiet, comfortable space with good WiFi.

I saw your Runestone St property and love the aesthetic - the Japanese style is exactly what I'm looking for. I'm a single professional, non-smoker, no pets. Very clean and respectful of properties.

Is the property available March through May? What's your monthly rate for a 3-month stay? I can provide employment verification and references from previous landlords.

Thanks,
Jennifer Walsh
jennifer.walsh@techcorp.com
(415) 555-0189""",

    "High Value - Photo Shoot": """Hello!

I'm a commercial photographer scouting locations for an upcoming lifestyle brand shoot. Your Eldorado Ln property caught my eye - the white kitchen and pool area would be perfect for our summer campaign.

We'd need the space for 3 days (July 15-17) with a crew of about 8 people. We carry full liability insurance and always leave properties in pristine condition. Happy to share our portfolio and references.

What's your rate for a photo shoot booking? Do you allow commercial photography?

Best,
Marcus Chen
Luminary Studios
marcus@luminarystudios.com""",

    "Medium - Family Vacation": """Hi,

We're planning a family trip to Vegas for my parents' 40th anniversary - 6 of us total (2 grandparents, us, and our 2 kids ages 8 and 12).

Looking at the week of April 10-17. The kids would love a pool! Is Katie Ave or Eldorado Ln available? What's the total cost including cleaning fees?

Thanks!
Sarah""",

    "Caution - Party Signals": """Yo! 

Me and my boys are coming to Vegas for my bachelor party March 8-10. There's gonna be like 12-15 of us. Which of your places is biggest? We need space to pregame before hitting the clubs.

Is there a hot tub? Can we have people over?

Let me know the damage 💰

Mike""",

    "New Inquiry - Enter Your Own": ""
}

# Main content
col1, col2 = st.columns([1, 1])

with col1:
    st.header("📥 Guest Inquiry")
    
    sample_choice = st.selectbox(
        "Load sample inquiry:",
        list(SAMPLE_INQUIRIES.keys()),
        index=4
    )
    
    inquiry_text = st.text_area(
        "Paste the guest message below:",
        value=SAMPLE_INQUIRIES[sample_choice],
        height=300,
        placeholder="Paste an Airbnb message, email, or contact form submission..."
    )
    
    process_btn = st.button("🔍 Analyze Guest", type="primary", use_container_width=True)

with col2:
    st.header("📊 Guest Analysis")
    
    if process_btn and inquiry_text:
        if not api_key:
            st.error("Please enter your Anthropic API key in the sidebar.")
        else:
            with st.spinner("Analyzing inquiry with Claude..."):
                try:
                    client = anthropic.Anthropic(api_key=api_key)
                    
                    system_prompt = """You are a guest screening assistant for Eldorado Home Rentals, a premium mid-term rental company in Las Vegas with three properties:

1. **Eldorado Ln** - Single story resort-style home with pool, beautiful white kitchen, expansive backyard. Best for families and photo shoots.
2. **Katie Ave** - Modern smart home with stunning private backyard. Best for professionals and small groups.
3. **Runestone St** - Japanese wabi-sabi style with mountain views. Best for creatives, couples, and influencers.

Your job is to analyze guest inquiries and help the host prioritize responses.

Respond with valid JSON only:

{
    "guest_info": {
        "name": "string or null",
        "email": "string or null",
        "phone": "string or null",
        "company": "string or null if business/corporate"
    },
    "trip_details": {
        "check_in": "string date or null",
        "check_out": "string date or null",
        "duration_nights": number or null,
        "duration_category": "weekend|short-term|mid-term|long-term|unknown",
        "group_size": number or null,
        "group_composition": "string description (solo, couple, family, professionals, bachelor party, etc.)",
        "trip_purpose": "string (vacation, work, relocation, photo shoot, event, etc.)",
        "property_interest": ["list of properties mentioned or that would fit"]
    },
    "guest_profile": {
        "guest_type": "corporate|professional|family|couple|creative|group|unknown",
        "experience_signals": ["list of positive indicators: references, insurance, previous rentals, etc."],
        "risk_signals": ["list of concerns: large group, party mentions, vague details, etc."],
        "special_requests": ["list of any special needs or requests"]
    },
    "qualification": {
        "score": number 1-10,
        "score_reasoning": "2-3 sentence explanation",
        "priority": "high|medium|low",
        "revenue_potential": "string estimate or range",
        "recommended_action": "respond immediately|respond today|standard response|proceed with caution|decline politely"
    },
    "property_match": {
        "best_fit": "Eldorado Ln|Katie Ave|Runestone St",
        "match_reasoning": "why this property fits",
        "alternative": "second choice property or null"
    },
    "response_strategy": {
        "tone": "string describing appropriate tone",
        "key_points_to_address": ["list of things to cover in response"],
        "questions_to_ask": ["qualifying questions if needed"],
        "upsell_opportunities": ["photo shoot add-on, early check-in, etc."]
    },
    "draft_response": "A warm, professional response (2-3 paragraphs) matching Eldorado's boutique hospitality brand voice"
}

Scoring guidelines:
- 9-10: Long-term stays (30+ nights), corporate relocations, photo shoots with insurance, excellent references
- 7-8: Mid-term stays (14-29 nights), traveling professionals, families with clear details
- 5-6: Week-long stays, small groups with legitimate purpose, some details missing
- 3-4: Weekend stays, larger groups, vague purpose, some risk signals
- 1-2: Clear party intent, excessive guests, red flags, likely to decline

Be protective of the properties while remaining warm and hospitable. Eldorado prioritizes quality guests over maximum bookings."""

                    message = client.messages.create(
                        model="claude-sonnet-4-20250514",
                        max_tokens=2000,
                        system=system_prompt,
                        messages=[
                            {
                                "role": "user",
                                "content": f"Analyze this guest inquiry:\n\n{inquiry_text}"
                            }
                        ]
                    )
                    
                    response_text = message.content[0].text
                    
                    try:
                        if "```json" in response_text:
                            response_text = response_text.split("```json")[1].split("```")[0]
                        elif "```" in response_text:
                            response_text = response_text.split("```")[1].split("```")[0]
                        
                        result = json.loads(response_text.strip())
                    except json.JSONDecodeError:
                        st.error("Failed to parse response. Please try again.")
                        st.code(response_text)
                        st.stop()
                    
                    # Display results
                    score = result["qualification"]["score"]
                    priority = result["qualification"]["priority"]
                    action = result["qualification"]["recommended_action"]
                    
                    if score >= 7:
                        score_class = "score-high"
                        score_emoji = "🌟"
                    elif score >= 4:
                        score_class = "score-medium"
                        score_emoji = "👍"
                    else:
                        score_class = "score-low"
                        score_emoji = "⚠️"
                    
                    st.markdown(f"""
                    <div class="{score_class}">
                        <h2 style="margin:0; font-family: 'Playfair Display', serif;">{score_emoji} Guest Score: {score}/10</h2>
                        <p style="margin:0.5rem 0 0 0"><strong>Priority:</strong> {priority.upper()} &nbsp;|&nbsp; <strong>Action:</strong> {action.replace('_', ' ').title()}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.markdown(f"**Assessment:** {result['qualification']['score_reasoning']}")
                    
                    if result["qualification"].get("revenue_potential"):
                        st.markdown(f"**💰 Revenue Potential:** {result['qualification']['revenue_potential']}")
                    
                    # Property Match
                    st.subheader("🏡 Property Recommendation")
                    match = result["property_match"]
                    st.success(f"**Best Fit: {match['best_fit']}** — {match['match_reasoning']}")
                    if match.get("alternative"):
                        st.info(f"**Alternative:** {match['alternative']}")
                    
                    # Guest Info
                    st.subheader("👤 Guest Information")
                    guest = result["guest_info"]
                    trip = result["trip_details"]
                    
                    cols = st.columns(2)
                    with cols[0]:
                        st.write(f"**Name:** {guest['name'] or 'Not provided'}")
                        st.write(f"**Email:** {guest['email'] or 'Not provided'}")
                        st.write(f"**Phone:** {guest['phone'] or 'Not provided'}")
                    with cols[1]:
                        st.write(f"**Dates:** {trip.get('check_in', 'TBD')} → {trip.get('check_out', 'TBD')}")
                        st.write(f"**Duration:** {trip.get('duration_nights', '?')} nights ({trip['duration_category']})")
                        st.write(f"**Group:** {trip.get('group_size', '?')} guests — {trip.get('group_composition', 'Unknown')}")
                    
                    st.write(f"**Trip Purpose:** {trip.get('trip_purpose', 'Not specified')}")
                    
                    # Signals
                    col_a, col_b = st.columns(2)
                    with col_a:
                        st.subheader("✅ Positive Signals")
                        for signal in result["guest_profile"]["experience_signals"]:
                            st.write(f"• {signal}")
                        if not result["guest_profile"]["experience_signals"]:
                            st.write("• None identified")
                    with col_b:
                        st.subheader("🚩 Risk Signals")
                        for signal in result["guest_profile"]["risk_signals"]:
                            st.write(f"• {signal}")
                        if not result["guest_profile"]["risk_signals"]:
                            st.write("• None identified")
                    
                    # Questions to Ask
                    if result["response_strategy"]["questions_to_ask"]:
                        st.subheader("❓ Questions to Ask")
                        for q in result["response_strategy"]["questions_to_ask"]:
                            st.write(f"• {q}")
                    
                    # Upsell Opportunities
                    if result["response_strategy"].get("upsell_opportunities"):
                        st.subheader("💡 Upsell Opportunities")
                        for opp in result["response_strategy"]["upsell_opportunities"]:
                            st.write(f"• {opp}")
                    
                    # Draft Response
                    st.subheader("✉️ Draft Response")
                    st.info(f"**Suggested tone:** {result['response_strategy']['tone']}")
                    
                    response_text = st.text_area(
                        "Copy and customize:",
                        value=result["draft_response"],
                        height=200,
                        key="draft"
                    )
                    
                    # Copy button
                    st.markdown(f"""
                    <button onclick="navigator.clipboard.writeText(`{result['draft_response'].replace('`', '')}`)" style="background:#1a1a1a;color:white;border:none;padding:8px 16px;border-radius:6px;cursor:pointer;">
                        📋 Copy Response
                    </button>
                    """, unsafe_allow_html=True)
                    
                    # Export
                    st.subheader("📤 Export Data")
                    
                    export_data = {
                        "inquiry_date": datetime.now().isoformat(),
                        "guest_name": guest["name"],
                        "guest_email": guest["email"],
                        "guest_phone": guest["phone"],
                        "check_in": trip.get("check_in"),
                        "check_out": trip.get("check_out"),
                        "nights": trip.get("duration_nights"),
                        "guests": trip.get("group_size"),
                        "purpose": trip.get("trip_purpose"),
                        "score": score,
                        "priority": priority,
                        "recommended_property": match["best_fit"],
                        "action": action,
                        "notes": result["qualification"]["score_reasoning"]
                    }
                    
                    with st.expander("View JSON"):
                        st.json(export_data)
                    
                    st.download_button(
                        "📥 Download Guest Data",
                        data=json.dumps(export_data, indent=2),
                        file_name=f"guest_{guest['name'] or 'unknown'}_{datetime.now().strftime('%Y%m%d')}.json",
                        mime="application/json"
                    )
                    
                except anthropic.APIError as e:
                    st.error(f"API Error: {str(e)}")
                except Exception as e:
                    st.error(f"Error: {str(e)}")
                    raise e
    
    elif process_btn and not inquiry_text:
        st.warning("Please enter a guest inquiry to analyze.")
    else:
        st.info("👈 Paste a guest inquiry and click 'Analyze Guest' to see AI-powered screening results.")

# Footer
st.divider()
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown("**Eldorado Home Rentals**")
    st.markdown("Premium mid-term rentals in Las Vegas")
with col2:
    st.markdown("**Contact**")
    st.markdown("eldoradohomerentals@gmail.com")
with col3:
    st.markdown("**Powered by**")
    st.markdown("Claude AI by Anthropic")
