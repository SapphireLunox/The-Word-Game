import streamlit as st
import streamlit.components.v1 as components
import random

# Page Setup
st.set_page_config(page_title="Say The Word!", layout="centered")

# Visual Styling
st.markdown("""
    <style>
    .main { background-color: #FDF9F3; font-family: 'Helvetica', sans-serif; }
    .stApp { max-width: 800px; margin: 0 auto; }
    .game-header { text-align: center; color: #E67E22; margin-bottom: 20px; }
    .card-container { display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; margin: 20px 0; }
    .game-card { 
        border: 3px solid #2C3E50; border-radius: 12px; padding: 20px; 
        text-align: center; background: white; font-size: 1.2rem; font-weight: bold;
    }
    .how-to-play { 
        background: #FFF; border: 2px dashed #E67E22; border-radius: 10px; 
        padding: 20px; margin-top: 30px; 
    }
    .how-to-play h3 { color: #E67E22; margin-top: 0; }
    </style>
    """, unsafe_allow_html=True)

st.markdown("<h1 class='game-header'>🎤 SAY THE WORD!</h1>", unsafe_allow_html=True)

# 1. Inputs
col1, col2 = st.columns([2, 1])
with col1:
    user_name = st.text_input("Player Name", placeholder="Enter your name...")
with col2:
    level = st.selectbox("Difficulty", ["Easy", "Medium", "Hard", "Extreme"])

# 2. Game Setup (The 8 Cards)
word_pairs = [("🎩", "Hat"), ("🐱", "Cat")]
game_data = [random.choice(word_pairs) for _ in range(8)]
target_words = [w[1].lower() for w in game_data]

# Grid Display
st.markdown("### ROUND 1 / 5")
cols = st.columns(4)
for i, item in enumerate(game_data[:4]):
    cols[i].markdown(f"<div id='card-{i}' class='game-card'><h1>{item[0]}</h1>{item[1]}</div>", unsafe_allow_html=True)

cols2 = st.columns(4)
for i, item in enumerate(game_data[4:]):
    cols2[i].markdown(f"<div id='card-{i+4}' class='game-card'><h1>{item[0]}</h1>{item[1]}</div>", unsafe_allow_html=True)

# 3. Game Trigger & Voice Logic
if st.button("🚀 START GAME", use_container_width=True):
    if not user_name:
        st.warning("Please enter your name to start!")
    else:
        # The JavaScript "Engine"
        components.html(f"""
            <script>
            const words = {target_words};
            const cards = window.parent.document.querySelectorAll('.game-card');
            
            // Voice setup
            const recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
            recognition.continuous = true;
            recognition.interimResults = false;
            
            function startSequence() {{
                let currentBeat = 0;
                recognition.start();
                
                const interval = setInterval(() => {{
                    // Reset previous card color
                    if (currentBeat > 0) cards[currentBeat-1].style.backgroundColor = "white";
                    
                    if (currentBeat < 8) {{
                        // Light up current card
                        cards[currentBeat].style.backgroundColor = "#2ECC71";
                        cards[currentBeat].style.color = "white";
                        currentBeat++;
                    }} else {{
                        clearInterval(interval);
                        recognition.stop();
                        alert("Game Complete! Great job, " + "{user_name}");
                    }}
                }}, 1000); // 1 second per word
            }}

            startSequence();
            </script>
        """, height=0)

# 4. How To Play Section
st.markdown(f"""
    <div class="how-to-play">
        <h3>📖 HOW TO PLAY</h3>
        <ol>
            <li><b>Identity:</b> Enter your name and select your level above.</li>
            <li><b>Memorize:</b> Look at the 8 cards. You'll see rhyming words like "Hat" and "Cat".</li>
            <li><b>The Beat:</b> When you hit <b>START</b>, the cards will flash <b>GREEN</b> one by one.</li>
            <li><b>Speak:</b> Say the word out loud exactly when the card lights up.</li>
            <li><b>Score:</b> Complete all 5 rounds to climb the leaderboard!</li>
        </ol>
        <p><i>Note: Please ensure your browser has <b>microphone permissions</b> enabled for this site.</i></p>
    </div>
    """, unsafe_allow_html=True)