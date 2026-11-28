from flask import Flask, render_template_string, jsonify
import platform
import socket
import datetime
import random

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Data Analytics Dashboard | Technical Hub</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        body { background-color: #0d1117; color: #c9d1d9; font-family: 'Segoe UI', system-ui, sans-serif; }
        .navbar { background-color: #161b22; border-bottom: 1px solid #30363d; }
        .navbar-brand { font-weight: 800; font-size: 1.45rem; background: linear-gradient(135deg, #22c55e, #06b6d4); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
        .card-custom { background: #161b22; border: 1px solid #30363d; border-radius: 12px; transition: all 0.2s ease; }
        .card-custom:hover { border-color: #38bdf8; }
        .kpi-value { font-size: 1.9rem; font-weight: 700; color: #f0f6fc; }
        .kpi-delta-up { color: #4ade80; font-size: 0.85rem; font-weight: 600; }
        .kpi-delta-down { color: #f87171; font-size: 0.85rem; font-weight: 600; }
        .status-badge { padding: 5px 14px; border-radius: 20px; background: rgba(34, 197, 94, 0.15); color: #4ade80; border: 1px solid #22c55e; font-size: 0.85rem; }
        .table-dark-custom { --bs-table-bg: #161b22; --bs-table-border-color: #30363d; color: #c9d1d9; }
        .chart-container { position: relative; height: 270px; width: 100%; }
        .btn-filter { background: #21262d; color: #c9d1d9; border: 1px solid #30363d; }
        .btn-filter.active, .btn-filter:hover { background: #238636; border-color: #2ea043; color: #ffffff; }
    </style>
</head>
<body>
    <nav class="navbar navbar-expand-lg mb-4 py-3">
        <div class="container">
            <a class="navbar-brand" href="#"><i class="fa-solid fa-chart-line text-success me-2"></i>ANALYTICS PULSE</a>
            <div class="d-flex align-items-center gap-3">
                <span class="text-secondary small d-none d-md-inline">
                    <i class="fa-solid fa-server me-1"></i> {{ info.hostname }} ({{ info.ip }})
                </span>
                <span class="status-badge"><i class="fa-solid fa-circle-dot me-1"></i> Live Stream</span>
            </div>
        </div>
    </nav>

    <div class="container pb-5">
        <!-- Header & Timeframe Filter -->
        <div class="d-flex flex-wrap justify-content-between align-items-center mb-4 gap-3">
            <div>
                <h2 class="fw-bold text-light mb-1">Data Analytics Dashboard</h2>
                <p class="text-secondary mb-0">Real-time traffic, revenue conversion, and cluster telemetry • Updated {{ info.time }} UTC</p>
            </div>
            <div class="btn-group" role="group" aria-label="Timeframe filter">
                <button type="button" class="btn btn-filter btn-sm active" onclick="updateRange('7d', this)">7D</button>
                <button type="button" class="btn btn-filter btn-sm" onclick="updateRange('30d', this)">30D</button>
                <button type="button" class="btn btn-filter btn-sm" onclick="updateRange('90d', this)">90D</button>
                <button type="button" class="btn btn-filter btn-sm" onclick="refreshMetrics()"><i class="fa-solid fa-rotate"></i></button>
            </div>
        </div>

        <!-- KPI Summary Row -->
        <div class="row g-3 mb-4">
            <div class="col-sm-6 col-xl-3">
                <div class="card-custom p-3 h-100">
                    <div class="d-flex justify-content-between align-items-center mb-2">
                        <span class="text-secondary text-uppercase small fw-semibold">Total Events</span>
                        <i class="fa-solid fa-database text-info"></i>
                    </div>
                    <div class="kpi-value" id="kpi-events">{{ metrics.total_events }}</div>
                    <div class="kpi-delta-up"><i class="fa-solid fa-arrow-trend-up"></i> +14.2% vs prior period</div>
                </div>
            </div>
            <div class="col-sm-6 col-xl-3">
                <div class="card-custom p-3 h-100">
                    <div class="d-flex justify-content-between align-items-center mb-2">
                        <span class="text-secondary text-uppercase small fw-semibold">Active Users</span>
                        <i class="fa-solid fa-users text-success"></i>
                    </div>
                    <div class="kpi-value" id="kpi-users">{{ metrics.active_users }}</div>
                    <div class="kpi-delta-up"><i class="fa-solid fa-arrow-trend-up"></i> +8.7% vs prior period</div>
                </div>
            </div>
            <div class="col-sm-6 col-xl-3">
                <div class="card-custom p-3 h-100">
                    <div class="d-flex justify-content-between align-items-center mb-2">
                        <span class="text-secondary text-uppercase small fw-semibold">Conversion Rate</span>
                        <i class="fa-solid fa-bullseye text-warning"></i>
                    </div>
                    <div class="kpi-value" id="kpi-conversion">{{ metrics.conversion_rate }}%</div>
                    <div class="kpi-delta-up"><i class="fa-solid fa-arrow-trend-up"></i> +1.3% vs target</div>
                </div>
            </div>
            <div class="col-sm-6 col-xl-3">
                <div class="card-custom p-3 h-100">
                    <div class="d-flex justify-content-between align-items-center mb-2">
                        <span class="text-secondary text-uppercase small fw-semibold">Avg API Latency</span>
                        <i class="fa-solid fa-gauge-high text-primary"></i>
                    </div>
                    <div class="kpi-value" id="kpi-latency">{{ metrics.avg_latency }} ms</div>
                    <div class="kpi-delta-up"><i class="fa-solid fa-arrow-trend-down"></i> -6.4 ms faster</div>
                </div>
            </div>
        </div>

        <!-- Charts Row -->
        <div class="row g-4 mb-4">
            <div class="col-lg-8">
                <div class="card-custom p-4 h-100">
                    <div class="d-flex justify-content-between align-items-center mb-3">
                        <h5 class="fw-bold text-light mb-0">Throughput & Processed Records</h5>
                        <span class="badge bg-dark border border-secondary text-info">Requests / Day</span>
                    </div>
                    <div class="chart-container">
                        <canvas id="trafficChart"></canvas>
                    </div>
                </div>
            </div>
            <div class="col-lg-4">
                <div class="card-custom p-4 h-100">
                    <div class="d-flex justify-content-between align-items-center mb-3">
                        <h5 class="fw-bold text-light mb-0">Traffic by Channel</h5>
                        <span class="badge bg-dark border border-secondary text-success">Share %</span>
                    </div>
                    <div class="chart-container">
                        <canvas id="channelChart"></canvas>
                    </div>
                </div>
            </div>
        </div>

        <!-- Pipeline Dataset Breakdown & Runtime Info -->
        <div class="row g-4">
            <div class="col-lg-8">
                <div class="card-custom p-4 h-100">
                    <h5 class="fw-bold text-light mb-3">Top Analytics Pipelines</h5>
                    <div class="table-responsive">
                        <table class="table table-dark-custom table-hover align-middle mb-0">
                            <thead>
                                <tr class="text-secondary small text-uppercase">
                                    <th>Dataset / Stream</th>
                                    <th>Records</th>
                                    <th>Success Rate</th>
                                    <th>Avg Latency</th>
                                    <th>Status</th>
                                </tr>
                            </thead>
                            <tbody>
                                {% for row in pipelines %}
                                <tr>
                                    <td class="fw-semibold text-light">{{ row.name }}</td>
                                    <td>{{ row.records }}</td>
                                    <td>{{ row.success }}</td>
                                    <td>{{ row.latency }}</td>
                                    <td><span class="badge bg-success bg-opacity-25 text-success border border-success">{{ row.status }}</span></td>
                                </tr>
                                {% endfor %}
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
            <div class="col-lg-4">
                <div class="card-custom p-4 h-100">
                    <h5 class="fw-bold text-light mb-3">Cluster Node Telemetry</h5>
                    <ul class="list-unstyled mb-0">
                        <li class="d-flex justify-content-between py-2 border-bottom border-secondary border-opacity-25">
                            <span class="text-secondary">OS Kernel</span>
                            <span class="text-light fw-semibold">{{ info.os }}</span>
                        </li>
                        <li class="d-flex justify-content-between py-2 border-bottom border-secondary border-opacity-25">
                            <span class="text-secondary">Pod Hostname</span>
                            <span class="text-light fw-semibold">{{ info.hostname }}</span>
                        </li>
                        <li class="d-flex justify-content-between py-2 border-bottom border-secondary border-opacity-25">
                            <span class="text-secondary">Pod Network IP</span>
                            <span class="text-light fw-semibold">{{ info.ip }}</span>
                        </li>
                        <li class="d-flex justify-content-between pt-2">
                            <span class="text-secondary">API Endpoint</span>
                            <a href="/api/metrics" class="text-info text-decoration-none fw-semibold">/api/metrics</a>
                        </li>
                    </ul>
                </div>
            </div>
        </div>
    </div>

    <script>
        const datasetsByRange = {
            '7d': {
                labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
                requests: [18400, 21200, 19800, 24900, 27600, 23100, 29400],
                conversions: [1420, 1680, 1590, 2010, 2290, 1890, 2480]
            },
            '30d': {
                labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4'],
                requests: [132000, 148500, 161200, 179400],
                conversions: [10400, 11900, 13200, 14850]
            },
            '90d': {
                labels: ['Month 1', 'Month 2', 'Month 3'],
                requests: [490000, 565000, 642000],
                conversions: [38200, 44900, 52100]
            }
        };

        const trafficCtx = document.getElementById('trafficChart').getContext('2d');
        const trafficChart = new Chart(trafficCtx, {
            type: 'line',
            data: {
                labels: datasetsByRange['7d'].labels,
                datasets: [
                    {
                        label: 'Total Events',
                        data: datasetsByRange['7d'].requests,
                        borderColor: '#38bdf8',
                        backgroundColor: 'rgba(56, 189, 248, 0.15)',
                        fill: true,
                        tension: 0.35
                    },
                    {
                        label: 'Conversions',
                        data: datasetsByRange['7d'].conversions,
                        borderColor: '#4ade80',
                        backgroundColor: 'rgba(74, 222, 128, 0.15)',
                        fill: true,
                        tension: 0.35
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { labels: { color: '#c9d1d9' } } },
                scales: {
                    x: { ticks: { color: '#8b949e' }, grid: { color: '#21262d' } },
                    y: { ticks: { color: '#8b949e' }, grid: { color: '#21262d' } }
                }
            }
        });

        const channelCtx = document.getElementById('channelChart').getContext('2d');
        new Chart(channelCtx, {
            type: 'doughnut',
            data: {
                labels: ['REST API', 'Web Portal', 'Webhooks', 'Batch ETL'],
                datasets: [{
                    data: [44, 28, 18, 10],
                    backgroundColor: ['#38bdf8', '#4ade80', '#a78bfa', '#facc15'],
                    borderColor: '#161b22',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { position: 'bottom', labels: { color: '#c9d1d9' } } }
            }
        });

        function updateRange(range, btn) {
            document.querySelectorAll('.btn-filter').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            trafficChart.data.labels = datasetsByRange[range].labels;
            trafficChart.data.datasets[0].data = datasetsByRange[range].requests;
            trafficChart.data.datasets[1].data = datasetsByRange[range].conversions;
            trafficChart.update();
        }

        async function refreshMetrics() {
            const res = await fetch('/api/metrics');
            const data = await res.json();
            document.getElementById('kpi-events').textContent = data.total_events;
            document.getElementById('kpi-users').textContent = data.active_users;
            document.getElementById('kpi-conversion').textContent = data.conversion_rate + '%';
            document.getElementById('kpi-latency').textContent = data.avg_latency + ' ms';
        }
    </script>
</body>
</html>
"""

def get_dashboard_metrics():
    return {
        'total_events': f"{random.randint(162, 168)},{random.randint(100, 999)}",
        'active_users': f"{random.randint(12, 14)},{random.randint(100, 999)}",
        'conversion_rate': round(random.uniform(7.8, 8.6), 2),
        'avg_latency': random.randint(36, 48)
    }

@app.route('/')
def analytics_dashboard():
    sys_info = {
        'os': f"{platform.system()} {platform.release()}",
        'hostname': socket.gethostname(),
        'ip': socket.gethostbyname(socket.gethostname()),
        'time': datetime.datetime.now(datetime.timezone.utc).strftime("%H:%M:%S")
    }
    pipelines = [
        {'name': 'user-clickstream-events', 'records': '84,320', 'success': '99.94%', 'latency': '34 ms', 'status': 'Healthy'},
        {'name': 'checkout-conversion-stream', 'records': '31,410', 'success': '99.89%', 'latency': '41 ms', 'status': 'Healthy'},
        {'name': 'kubernetes-pod-telemetry', 'records': '48,670', 'success': '99.98%', 'latency': '29 ms', 'status': 'Healthy'}
    ]
    return render_template_string(
        HTML_TEMPLATE,
        info=sys_info,
        metrics=get_dashboard_metrics(),
        pipelines=pipelines
    )

@app.route('/api/metrics')
def api_metrics():
    return jsonify(get_dashboard_metrics())

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
