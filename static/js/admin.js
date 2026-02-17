document.addEventListener("DOMContentLoaded", function () {

    const ctxNotas = document.getElementById('graficoNotas');
    const ctxUso = document.getElementById('graficoUso');

    if (ctxNotas) {
        new Chart(ctxNotas, {
            type: 'bar',
            data: {
                labels: window.notasLabels,
                datasets: [{
                    label: 'Quantidade',
                    data: window.notasData
                }]
            }
        });
    }

    if (ctxUso) {
        new Chart(ctxUso, {
            type: 'line',
            data: {
                labels: window.diasLabels,
                datasets: [{
                    label: 'Gráficos gerados',
                    data: window.quantidadesData,
                    fill: false,
                    tension: 0.3
                }]
            }
        });
    }

});
