import streamlit as st
import random
import time
import pandas as pd

# Page Configuration for a clean, single-column layout
st.set_page_config(page_title="Say The Word!", layout="centered", initial_sidebar_state="collapsed")

# Custom CSS to mimic the layout and color scheme of the screenshot
st.markdown("""
    <style>
    /* Main background color from screenshot */
    .stApp { background-color: #FDF9F3; }

    /* Main UI elements */
    .st-bb { border: 1px solid #2C3E50 !important; border-radius: 8px !important; }
    .leaderboard-box { 
        border: 2px solid #2C3E50; 
        border-radius: 8px; 
        padding: 15px; 
        background: white; 
        text-align: center;
    }
    .mic-debug {
        background-color: #1A1A1A;
        color: #00FF00; /* Green text like in image */
        font-family: monospace;
        padding: 10px;
        border-radius: 8px;
        border: 1px solid #2C3E50;
        margin-bottom: 20px;
    }
    .active-card {
        background-color: #2ECC71 !important; /* Green highlight */
        color: white !important;
        transform: scale(1.05);
    }
    </style>
    """, unsafe_allow_html=True)

# 1. Page Layout (Main Column vs. Leaderboard)
col_main, col_leaderboard = st.columns([3, 1], gap="large")

with col_leaderboard:
    st.markdown("<div class='leaderboard-box'><strong>🏆 LEADERBOARD</strong><br><br><small>No scores yet! Be the first to play.</small></div>", unsafe_allow_html=True)

with col_main:
    st.image("https://i.imgur.com/your-logo.png", use_column_width=False, width=250, output_format="PNG") # Use a clean title image
    st.markdown("<h3>ON THE BEAT CHALLENGE 🎤</h3>", unsafe_allow_html=True)

    # UI Elements from Screenshot
    st.text_input("Player Name", placeholder="Enter your name...", label_visibility="collapsed")
    st.markdown("<div class='mic-debug'>🔍 MIC DEBUG: Waiting for mic...</div>", unsafe_allow_html=True)
    st.text_input("Enter Name", placeholder="Enter name...", label_visibility="collapsed")

    # Difficulty Level Buttons
    col_l1, col_l2, col_l3, col_l4 = st.columns(4)
    level1 = col_l1.button("LVL 1 - EASY")
    level2 = col_l2.button("LVL 2 - MEDIUM")
    level3 = col_l3.button("LVL 3 - HARD")
    level4 = col_l4.button("LVL 4 - EXTREME")

    # Game Content (The Grid)
    st.markdown("### ROUND 1 / 5")
    st.markdown("#### GET READY — MEMORISE THESE WORDS!")
    st.markdown("<h2 style='text-align:center;'>=</h2><h4 style='text-align:center;'>vs</h4>", unsafe_allow_html=True)

    # Generate 8 cards based on the rhyming pattern in the image (Hat vs. Cat)
    words = [("🎩", "Hat"), ("🐱", "Cat")]
    grid_words = [random.choice(words) for _ in range(8)]
    
    # Render the 4x2 grid of cards
    grid_cols = st.columns(4)
    grid_cols2 = st.columns(4)
    
    for i in range(4):
        grid_cols[i].markdown(f"""
            <div id='card-{i}' class='st-bb' style='text-align:center; padding:15px; background:white;'>
                <h3>{grid_words[i][0]}</h3>
                <p>{grid_words[i][1]}</p>
            </div>
            """, unsafe_allow_html=True)
            
    for i in range(4, 8):
        grid_cols2[i-4].markdown(f"""
            <div id='card-{i}' class='st-bb' style='text-align:center; padding:15px; background:white;'>
                <h3>{grid_words[i][0]}</h3>
                <p>{grid_words[i][1]}</p>
            </div>
            """, unsafe_allow_html=True)

    # Start Button with JavaScript "Beat Engine"
    if st.button("▶ START"):
        # This injects the game's core logic: a rhythmic timer and speech recognition.
        # It handles the "flashing green" rule automatically.
        st.components.v1.html(f"""
            <script>
            // 1. Core game variables from Python
            const target_words = { [w[1].lower() for w in grid_words] };
            const beat_interval = 1000; // 1 second "beat"
            let current_beat = 0;
            
            // 2. Locate the card elements in the main Python page
            // Streamlit renders in an iframe, so we must target the parent document.
            const cards = window.parent.document.querySelectorAll('.st-bb[id^="card-"]');

            // 3. Initialize Browser Voice Recognition
            const recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
            recognition.continuous = true;
            recognition.interimResults = false;
            
            function startGame() {{
                console.log("Game started...");
                recognition.start();
                
                // 4. Run the "Beat Engine"
                const interval = setInterval(() => {{
                    
                    // Reset previous card state
                    if (current_beat > 0) {{
                        cards[current_beat - 1].classList.remove('active-card');
                    }}
                    
                    // Light up the current card
                    if (current_beat < 8) {{
                        cards[current_beat].classList.add('active-card');
                        current_beat++;
                    }} else {{
                        // Game Over!
                        clearInterval(interval);
                        recognition.stop();
                        console.log("Sequence Complete!");
                    }}
                    
                }}, beat_interval);
            }}

            // 5. Speech Validation Logic
            recognition.onresult = (event) => {{
                const transcript = event.results[event.results.length - 1][0].transcript.trim().toLowerCase();
                console.log("We heard: " + transcript);
                
                // Add your scoring logic here based on whether 'transcript' matches target_words[current_beat]
            }};

            // Auto-run when the START button component loads
            startGame();
            </script>
        """, height=0)

    # Build the 'How to Play' box
    st.markdown("""
        <div class="st-bb" style="background: white; padding: 20px; margin-top: 20px;">
            <b style="color:red">HOW TO PLAY</b>
            <ol>
                <li>Enter your name, pick a level, click START.</li>
                <li>2s countdown — memorise the two rhyming words.</li>
                <li><b>GO!</b> All 8 cards flash green in <b>1 SECONDS</b> each. Say each word as it lights up!</li>
                <li>Score added to the leaderboard on the right!</li>
            </ol>
        </div>
        """, unsafe_allow_html=True)