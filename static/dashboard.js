const ctx = document.getElementById('attackChart');

new Chart(ctx, {

type: 'bar',

data: {
labels: ['Normal','DOS','Probe','R2L','U2R'],

datasets: [{
label: 'Network Traffic',

data: [50,12,6,3,1],

borderWidth: 1
}]
},

options: {
scales: {
y: {
beginAtZero: true
}
}
}

});