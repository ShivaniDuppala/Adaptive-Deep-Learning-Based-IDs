let total = 0;
let attacks = 0;
let normal = 0;

let intervalId = null;

// 🔊 CONTINUOUS ALARM SYSTEM
let alertAudio = null;
let soundReady = false;
let isAlarmPlaying = false;

// 🔓 ENABLE SOUND (ON USER CLICK)
function enableSound() {

    if(soundReady) return;

    alertAudio = new Audio("/static/beep.wav");

    alertAudio.loop = true;   // 🔥 CONTINUOUS LOOP

    alertAudio.play()
    .then(() => {
        alertAudio.pause();
        alertAudio.currentTime = 0;
        soundReady = true;
        console.log("✅ Sound Ready");
    })
    .catch(() => {
        console.log("❌ Sound blocked");
    });
}

// 🔊 START ALARM
function startAlarm() {

    if(!soundReady || isAlarmPlaying) return;

    alertAudio.currentTime = 0;
    alertAudio.play();
    isAlarmPlaying = true;
}

// 🔇 STOP ALARM
function stopAlarm() {

    if(alertAudio) {
        alertAudio.pause();
        alertAudio.currentTime = 0;
    }

    isAlarmPlaying = false;
}

// ================= CHART =================
const ctx = document.getElementById('chart');

const chart = new Chart(ctx, {
    type: 'bar',
    data: {
        labels: ['Normal','Attack'],
        datasets: [{
            data: [0,0],
            backgroundColor: ['#22d3ee','#ef4444']
        }]
    }
});

// ================= ALERT =================
function showAlert(data) {

    const box = document.getElementById("alert-box");

    box.style.display = "block";

    box.innerHTML = `
        🚨 <b>INTRUSION DETECTED</b><br><br>
        Attack Type: ${data.attack_type}<br>
        Source IP: ${data.ip}<br><br>
        🛑 Mitigation: IP Blocked Successfully
    `;
}

// ================= UPDATE =================
function update(data) {

    total++;

    if(data.result === "Intrusion Detected") {

        attacks++;

        document.getElementById("status").innerText =
            "🚨 Intrusion Detected (" + data.attack_type + ")";
        document.getElementById("status").style.color = "red";

        document.getElementById("blocked").innerText =
            "🛑 Blocked IP: " + data.ip;

        showAlert(data);

        startAlarm();   // 🔥 START CONTINUOUS SOUND

    } else {

        normal++;

        document.getElementById("status").innerText = "✅ Normal Traffic";
        document.getElementById("status").style.color = "#22d3ee";

        document.getElementById("alert-box").style.display = "none";
        document.getElementById("blocked").innerText = "";

        stopAlarm();   // 🔥 STOP SOUND
    }

    document.getElementById("total").innerText = total;
    document.getElementById("attacks").innerText = attacks;
    document.getElementById("normal").innerText = normal;

    chart.data.datasets[0].data = [normal, attacks];
    chart.update();
}

// ================= DETECTION =================
function detectOnce() {
    fetch("/api/detect")
    .then(res => res.json())
    .then(update);
}

// ▶ START
function startDetection() {

    if(intervalId !== null) return;

    enableSound();   // 🔥 REQUIRED

    intervalId = setInterval(detectOnce, 3000);

    document.getElementById("status").innerText = "🔄 Detection Started...";
}

// ⏹ STOP
function stopDetection() {

    clearInterval(intervalId);
    intervalId = null;

    stopAlarm();   // 🔥 stop if running

    document.getElementById("status").innerText = "⏹ Detection Stopped";
}

// ================= LOGS =================
function loadLogs() {
    fetch("/api/logs")
    .then(res => res.json())
    .then(data => {

        const logsDiv = document.getElementById("logs");

        if(data.logs.length === 0) {
            logsDiv.innerHTML = "No logs yet...";
            return;
        }

        logsDiv.innerHTML = "";

        data.logs.forEach(log => {
            const p = document.createElement("p");
            p.textContent = log;
            logsDiv.appendChild(p);
        });

    });
}

setInterval(loadLogs, 3000);