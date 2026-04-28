const loginOverlay = document.getElementById('login-overlay');
const mainApp = document.getElementById('main-app');
const loginBtn = document.getElementById('login-btn');
const loginId = document.getElementById('login-id');
const loginName = document.getElementById('login-firstname');
const loginEmail = document.getElementById('login-email');
const loginPass = document.getElementById('login-pass');

const studentNameDisplay = document.getElementById('student-name');
const studentEmailDisplay = document.getElementById('student-email-display');
const avatarIcon = document.getElementById('u-avatar-icon');

const chatDisplay = document.getElementById('chat-display');
const userInput = document.getElementById('user-input');
const sendBtn = document.getElementById('send-btn');
const micBtn = document.getElementById('mic-btn');

let currentName = '';
let currentStudentId = '';

// --- Mouse Tracking ---
document.addEventListener('mousemove', (e) => {
    const x = (e.clientX / window.innerWidth) * 100;
    const y = (e.clientY / window.innerHeight) * 100;
    document.documentElement.style.setProperty('--x', `${x}%`);
    document.documentElement.style.setProperty('--y', `${y}%`);
});

// --- Login Logic ---
loginBtn.addEventListener('click', async () => {
    const id = loginId.value.trim().toUpperCase();
    const nameInput = loginName.value.trim() || 'Student';
    const email = loginEmail.value.trim();
    
    if (email.includes('@') && loginPass.value === 'admin') {
        currentStudentId = id;
        currentName = nameInput;
        
        await fetch('http://localhost:5000/api/login', {
            method: 'POST', 
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ student_id: id, email: email, name: currentName }) // Send the name!
        });

        loginOverlay.style.display = 'none';
        mainApp.style.display = 'flex';
        
        studentNameDisplay.innerText = currentName;
        studentEmailDisplay.innerText = email;
        avatarIcon.innerText = currentName.charAt(0).toUpperCase();

        addMessage(`Hello **${currentName}**! I have initialized your session. How can I assist you today?`, 'bot');
    }
});

// --- Speech Engine ---
const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
if (Recognition) {
    const rec = new Recognition();
    rec.onresult = (e) => { userInput.value = e.results[0][0].transcript; processInput(); };
    micBtn.addEventListener('click', () => { rec.start(); micBtn.style.color = '#ef4444'; setTimeout(()=>micBtn.style.color='white', 3000); });
}

const addMessage = (text, type) => {
    const wrapper = document.createElement('div');
    wrapper.className = `msg-wrapper ${type === 'bot' ? 'bot' : 'user'}`;
    const bubble = document.createElement('div');
    bubble.className = 'msg-bubble';
    bubble.innerText = text;
    wrapper.appendChild(bubble);
    chatDisplay.appendChild(wrapper);
    chatDisplay.scrollTop = chatDisplay.scrollHeight;
    if (type === 'bot') window.speechSynthesis.speak(new SpeechSynthesisUtterance(text));
};

const handleQuery = async (query) => {
    try {
        const response = await fetch('http://localhost:5000/api/query', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query: query, student_id: currentStudentId })
        });
        const data = await response.json();
        return data.answer;
    } catch (e) { return "⚠️ Server Sync Error."; }
};

const processInput = async () => {
    const text = userInput.value.trim();
    if (!text) return;
    addMessage(text, 'user');
    userInput.value = '';
    const botMsg = await handleQuery(text);
    addMessage(botMsg, 'bot');
};

sendBtn.addEventListener('click', processInput);
userInput.addEventListener('keypress', (e) => { if(e.key === 'Enter') processInput(); });
