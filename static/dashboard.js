let total = 0;
let attacks = 0;
let normal = 0;

const ctx = document.getElementById('chart');

const chart = new Chart(ctx, {
    type: 'bar',
    data: {
        labels: ['Normal','Attack'],
        datasets: [{
            label: 'Traffic',
            data: [0,0],
            backgroundColor: ['#22d3ee','#ef4444']
        }]
    },
    options: {
        scales: {
            y: { beginAtZero: true, ticks: { color: 'white' }},
            x: { ticks: { color: 'white' }}
        },
        plugins: {
            legend: { labels: { color: 'white' }}
        }
    }
});

function update(result) {

    total++;

    if(result === "Intrusion Detected") {
        attacks++;
        document.getElementById("status").innerText = "⚠ Attack Detected";
        document.getElementById("status").style.color = "red";
    } else {
        normal++;
        document.getElementById("status").innerText = "Normal Traffic";
        document.getElementById("status").style.color = "#22d3ee";
    }

    document.getElementById("total").innerText = total;
    document.getElementById("attacks").innerText = attacks;
    document.getElementById("normal").innerText = normal;

    chart.data.datasets[0].data = [normal, attacks];
    chart.update();
}


// 🔴 BUTTON FUNCTION
function manualDetect() {
    fetch("/api/detect")
    .then(res => res.json())
    .then(data => {
        update(data.result);
    });
}


// 🔴 AUTO SYSTEM
function autoDetect() {
    fetch("/api/detect")
    .then(res => res.json())
    .then(data => {

        update(data.result);

        document.getElementById("status").innerText =
            data.result + " (" + data.attack_type + ")";

        if(data.result === "Intrusion Detected"){
            document.getElementById("status").style.color = "red";
        } else {
            document.getElementById("status").style.color = "#22d3ee";
        }

        console.log("Blocked IP:", data.ip);
    });
}

setInterval(autoDetect, 3000);