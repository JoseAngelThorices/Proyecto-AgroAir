// Chart configuration constants
export default {
  TYPES: {
    LINE: 'line',
    BAR: 'bar',
    PIE: 'pie',
    GAUGE: 'gauge',
    SCATTER: 'scatter',
    HISTOGRAM: 'histogram'
  },

  DEFAULT_OPTIONS: {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: true,
        position: 'top'
      },
      tooltip: {
        enabled: true,
        mode: 'index',
        intersect: false
      }
    },
    scales: {
      x: {
        display: true,
        grid: {
          display: false
        }
      },
      y: {
        display: true,
        grid: {
          display: true,
          color: '#f0f0f0'
        }
      }
    }
  },

  COLORS: [
    '#007bff',
    '#28a745',
    '#ffc107',
    '#dc3545',
    '#17a2b8',
    '#6c757d',
    '#e83e8c',
    '#fd7e14'
  ]
}