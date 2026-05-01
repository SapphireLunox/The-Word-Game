import streamlit as st
import streamlit.components.v1 as components

# Set the page to be wide so the game has plenty of room
st.set_page_config(page_title="Say The Word!", layout="wide")

# The entire game logic, UI, and leaderboard is contained in this secure HTML/JS block.
# This ensures perfect timing and state management without Streamlit reloading.
game_html = """
<!DOCTYPE html>
<html>
<head>
<style>
    body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #FDF9F3; margin: 0; padding: 20px; color: #333; }
    .header { text-align: center; color: #E67E22; margin-bottom: 20px; }
    .container { display: flex; gap: 20px; max-width: 1000px; margin: 0 auto; }
    
    /* Left Panel: Controls & Game */
    .game-panel { flex: 3; background: white; padding: 20px; border-radius: 12px; border: 2px solid #2C3E50; }
    .controls { display: flex; gap: 10px; margin-bottom: 20px; align-items: center; }
    input, select, button { padding: 10px; font-size: 16px; border: 1px solid #ccc; border-radius: 6px; }
    button { background-color: #2C3E50; color: white; cursor: pointer; font-weight: bold; border: none; }
    button:hover { background-color: #1A252F; }
    button:disabled { background-color: #95a5a6; cursor: not-allowed; }
    
    /* The Grid */
    .grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-top: 20px; }
    .card { 
        border: 2px solid #bdc3c7; border-radius: 8px; padding: 20px; text-align: center; 
        font-size: 24px; font-weight: bold; transition: all 0.2s; background: #fafafa;
    }
    .card span { display: block; font-size: 40px; margin-bottom: 10px; }
    .active { background-color: #2ECC71 !important; color: white; border-color: #27ae60; transform: scale(1.05); }
    .success { background-color: #f1c40f !important; } /* Gold if they said it right */
    
    /* Right Panel: Leaderboard & Logs */
    .side-panel { flex: 1; display: flex; flex-direction: column; gap: 20px; }
    .box { background: white; padding: 15px; border-radius: 12px; border: 2px solid #2C3E50; }
    .box h3 { margin-top: 0; text-align: center; border-bottom: 2px solid #eee; padding-bottom: 10px; }
    .mic-status { font-family: monospace; color: #e74c3c; font-weight: bold; }
    
    ol { padding-left: 20px; margin: 0; }
    li { margin-bottom: 8px; }
</style>
</head>
<body>

<h1 class="header">🎤 SAY THE WORD! - ON THE BEAT CHALLENGE</h1>

<div class="container">
    <div class="game-panel">
        <div class="controls">
            <input type="text" id="playerName" placeholder="Enter your name..." />
            <select id="levelSelect">
                <option value="1500">LVL 1 - EASY (1.5s)</option>
                <option value="1000">LVL 2 - MEDIUM (1.0s)</option>
                <option value="700">LVL 3 - HARD (0.7s)</option>
                <option value="500">LVL 4 - EXTREME (0.5s)</option>
            </select>
            <button id="startBtn" onclick="startGame()">▶ START</button>
        </div>
        
        <h3 id="roundDisplay">ROUND 1 / 5</h3>
        <p id="instructionText">GET READY — MEMORIZE THESE WORDS!</p>
        
        <div class="grid" id="cardGrid">
            </div>
    </div>
    
    <div class="side-panel">
        <div class="box">
            <h3>🏆 LEADERBOARD</h3>
            <ol id="leaderboardList">
                <li>No scores yet!</li>
            </ol>
        </div>
        
        <div class="box">
            <h3>🔍 MIC LOG</h3>
            <p class="mic-status" id="micStatus">Waiting for game to start...</p>
            <p style="font-size: 12px; color: #666;" id="heardWords">Last heard: none</p>
        </div>
    </div>
</div>

<script>
    // --- Game State ---
    let leaderboard = [];
    let currentCards = [];
    let activeIndex = -1;
    let score = 0;
    let gameInterval;
    let round = 1;
    
    const wordPool = [
        { icon: '🎩', text: 'hat' },
        { icon: '🐱', text: 'cat' }
    ];

    // --- Speech Recognition Setup ---
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    let recognition;
    
    if (SpeechRecognition) {
        recognition = new SpeechRecognition();
        recognition.continuous = true;
        recognition.interimResults = true;
        
        recognition.onstart = () => {
            document.getElementById('micStatus').innerText = "Mic ACTIVE! Listening...";
            document.getElementById('micStatus').style.color = "#2ecc71";
        };
        
        recognition.onend = () => {
            document.getElementById('micStatus').innerText = "Mic OFF.";
            document.getElementById('micStatus').style.color = "#e74c3c";
        };
        
        recognition.onresult = (event) => {
            // Get the most recent word spoken
            let transcript = "";
            for (let i = event.resultIndex; i < event.results.length; ++i) {
                transcript += event.results[i][0].transcript;
            }
            let currentWordSpoken = transcript.trim().toLowerCase();
            document.getElementById('heardWords').innerText = "Heard: " + currentWordSpoken;
            
            // Check if it matches the CURRENTLY active card
            if (activeIndex >= 0 && activeIndex < 8) {
                let targetWord = currentCards[activeIndex].text;
                if (currentWordSpoken.includes(targetWord)) {
                    score++;
                    document.getElementById(`card-${activeIndex}`).classList.add('success');
                    // Clear transcript so we don't double count
                    currentWordSpoken = ""; 
                }
            }
        };
    } else {
        alert("Speech Recognition is not supported in this browser. Please use Google Chrome.");
    }

    // --- Core Game Functions ---
    function generateGrid() {
        const grid = document.getElementById('cardGrid');
        grid.innerHTML = "";
        currentCards = [];
        
        for (let i = 0; i < 8; i++) {
            let randomWord = wordPool[Math.floor(Math.random() * wordPool.length)];
            currentCards.push(randomWord);
            
            grid.innerHTML += `
                <div class="card" id="card-${i}">
                    <span>${randomWord.icon}</span>
                    ${randomWord.text.toUpperCase()}
                </div>
            `;
        }
    }

    function startGame() {
        const name = document.getElementById('playerName').value.trim();
        if (!name) {
            alert("Please enter your name first!");
            return;
        }
        
        document.getElementById('startBtn').disabled = true;
        score = 0;
        round = 1;
        document.getElementById('roundDisplay').innerText = `ROUND ${round} / 5 ⭐ ${score}`;
        
        playRound();
    }

    function playRound() {
        generateGrid();
        activeIndex = -1;
        document.getElementById('instructionText').innerText = "MEMORIZE! 2 seconds...";
        
        // 2 Second Memorization Phase
        setTimeout(() => {
            document.getElementById('instructionText').innerText = "GO! Say the words as they light up!";
            if(recognition) recognition.start();
            
            const speedMs = parseInt(document.getElementById('levelSelect').value);
            
            // The Beat Engine
            gameInterval = setInterval(() => {
                // Clear previous card highlight
                if (activeIndex >= 0 && activeIndex < 8) {
                    document.getElementById(`card-${activeIndex}`).classList.remove('active');
                }
                
                activeIndex++;
                
                if (activeIndex < 8) {
                    // Highlight current card
                    document.getElementById(`card-${activeIndex}`).classList.add('active');
                } else {
                    // Round Over
                    clearInterval(gameInterval);
                    if(recognition) recognition.stop();
                    
                    document.getElementById('roundDisplay').innerText = `ROUND ${round} / 5 ⭐ ${score}`;
                    
                    if (round < 5) {
                        round++;
                        setTimeout(playRound, 2000); // 2 second break between rounds
                    } else {
                        endGame();
                    }
                }
            }, speedMs);
            
        }, 2000); // 2000ms = 2s countdown
    }

    function endGame() {
        const name = document.getElementById('playerName').value;
        alert(`Game Over! Great job ${name}, you scored ${score} points!`);
        
        // Add to Leaderboard
        leaderboard.push({ name: name, score: score });
        leaderboard.sort((a, b) => b.score - a.score); // Sort highest first
        
        // Update Leaderboard UI
        const list = document.getElementById('leaderboardList');
        list.innerHTML = "";
        leaderboard.forEach(entry => {
            list.innerHTML += `<li><b>${entry.name}</b>: ${entry.score} pts</li>`;
        });
        
        document.getElementById('startBtn').disabled = false;
        document.getElementById('instructionText').innerText = "Game Complete. Press Start to play again!";
    }

    // Initialize an empty grid on load
    generateGrid();
</script>

</body>
</html>
"""

# Render the HTML block inside Streamlit
components.html(game_html, height=850, scrolling=True)