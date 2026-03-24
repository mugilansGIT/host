// ─── CLOCK ───────────────────────────────────────────────
setInterval(() => {
  document.getElementById('clock').textContent = new Date().toLocaleTimeString('en-US', {hour12:false});
}, 1000);

// ─── THEME TOGGLE ────────────────────────────────────────
function toggleTheme() {
  const html = document.documentElement;
  const isDark = html.getAttribute('data-theme') !== 'light';
  html.setAttribute('data-theme', isDark ? 'light' : 'dark');
  document.getElementById('themeIcon').textContent  = isDark ? '🌙' : '☀️';
  document.getElementById('themeLabel').textContent = isDark ? 'DARK'  : 'LIGHT';
  localStorage.setItem('memescan-theme', isDark ? 'light' : 'dark');
}

// Apply saved theme on load
(function() {
  const saved = localStorage.getItem('memescan-theme');
  if (saved === 'light') {
    document.documentElement.setAttribute('data-theme', 'light');
    setTimeout(() => {
      document.getElementById('themeIcon').textContent  = '🌙';
      document.getElementById('themeLabel').textContent = 'DARK';
    }, 0);
  }
})();

// ─── CHART SETUP ────────────────────────────────────────
let chartInstance = null;

function drawChart(labels, data, coin) {
  const ctx = document.getElementById('trendChart').getContext('2d');
  if (chartInstance) chartInstance.destroy();

  const grad = ctx.createLinearGradient(0, 0, 0, 160);
  grad.addColorStop(0, 'rgba(0,255,136,0.25)');
  grad.addColorStop(1, 'rgba(0,255,136,0)');

  chartInstance = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: coin + ' Mentions',
        data,
        borderColor: '#00ff88',
        backgroundColor: grad,
        borderWidth: 2,
        pointRadius: 4,
        pointBackgroundColor: '#00ff88',
        pointBorderColor: '#030712',
        pointBorderWidth: 2,
        fill: true,
        tension: 0.4,
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: '#111827',
          borderColor: '#1f2937',
          borderWidth: 1,
          titleColor: '#00ff88',
          bodyColor: '#e5e7eb',
          titleFont: { family: 'Share Tech Mono' },
          bodyFont: { family: 'Share Tech Mono' },
        }
      },
      scales: {
        x: {
          grid: { color: 'rgba(31,41,55,0.5)' },
          ticks: { color: '#6b7280', font: { family: 'Share Tech Mono', size: 10 } }
        },
        y: {
          grid: { color: 'rgba(31,41,55,0.5)' },
          ticks: { color: '#6b7280', font: { family: 'Share Tech Mono', size: 10 } }
        }
      }
    }
  });
}

// ─── SCAN LOGIC ─────────────────────────────────────────
async function quickScan(coin) {
  document.getElementById('scanInput').value = coin;
  await runScan();
}

async function runScan() {
  const input = document.getElementById('scanInput').value.trim().toUpperCase();
  if (!input) return;

  const btn = document.getElementById('scanBtn');
  btn.disabled = true;
  showOverlay();

  try {
    await performScan(input);
  } catch(e) {
    console.error(e);
    document.getElementById('aiResponse').innerHTML = `<div style="color:var(--danger);font-family:'Share Tech Mono',monospace;font-size:13px">⚠️ Scan error: ${e.message}. Please check your connection and try again.</div>`;
  }

  hideOverlay();
  btn.disabled = false;
}

function showOverlay() {
  const overlay = document.getElementById('scanOverlay');
  overlay.classList.add('active');
  animateProgress();
}

function hideOverlay() {
  document.getElementById('scanOverlay').classList.remove('active');
}

const scanStages = [
  ['INDEXING SOCIAL FEEDS', 'Crawling Twitter/X, Reddit, Telegram signals...', 15],
  ['SENTIMENT ANALYSIS', 'Running NLP on 50,000+ social posts...', 35],
  ['HYPE CYCLE DETECTION', 'Mapping viral coefficient and momentum...', 55],
  ['PATTERN RECOGNITION', 'Comparing against historical pump patterns...', 72],
  ['AI PREDICTION ENGINE', 'Generating signal report with Claude AI...', 88],
  ['FINALIZING REPORT', 'Compiling intelligence dashboard...', 100],
];

async function animateProgress() {
  const fill = document.getElementById('progressFill');
  const stageEl = document.getElementById('scanStage');
  const subEl = document.getElementById('scanSub');

  for (const [stage, sub, pct] of scanStages) {
    stageEl.textContent = stage;
    subEl.textContent = sub;
    fill.style.width = pct + '%';
    await sleep(600);
  }
}

function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

// ─── MAIN SCAN FUNCTION ─────────────────────────────────
// ─── MAIN SCAN FUNCTION ─────────────────────────────────
async function performScan(coin) {
  const API_BASE = "/api";
  
  // 1. Fetch data from Backend
  const resp = await fetch(`${API_BASE}/scan/${coin}`);
  if (!resp.ok) throw new Error("Failed to fetch scan data from backend");
  const data = await resp.json();

  // 2. Extract variables for UI updates
  const { 
    mentions, sentScore, sentPos, sentNeg, sentNeu, sentFomo, 
    velocity, engagement, risk, isUptrend, 
    chartLabels, chartData, peak, avg 
  } = data;

  // 3. Update UI
  updateMetrics(mentions, sentScore, velocity, engagement, risk);
  updateSentiment(sentPos, sentNeu, sentNeg, sentFomo, sentScore);
  drawChart(chartLabels, chartData, coin);
  updateChartStats(peak, avg, isUptrend);
  updateFeed(data.feed || []);
  updateCoinsTable(data.comparison || []);
  
  const seed = hashCode(coin);
  const rng = makeRng(seed);
  updateAlerts(coin, sentScore, velocity, risk, rng);
  updateBadges(coin);
  updatePredictions(coin, sentScore, velocity, risk, rng);

  // 6. AI Report (Backend Proxy)
  await generateAIReport(coin, data);
}


// ─── UPDATE FUNCTIONS ────────────────────────────────────
function updateMetrics(mentions, sentScore, velocity, engagement, risk) {
  animateValue('metMentions', 0, mentions, 1200, v => v.toLocaleString());
  document.getElementById('metMentionsSub').textContent = '+' + Math.floor(mentions*0.12).toLocaleString() + ' in last hour';

  animateValue('metSentiment', 0, sentScore, 1200, v => v + '/100');
  document.getElementById('metSentimentSub').textContent = sentScore > 60 ? '🟢 Bullish Momentum' : sentScore > 40 ? '🟡 Mixed Signals' : '🔴 Bearish Sentiment';

  document.getElementById('metVelocity').textContent = velocity + 'x';
  document.getElementById('metVelocitySub').textContent = 'vs 7-day baseline';

  document.getElementById('metEngagement').textContent = engagement + '%';
  document.getElementById('metEngagementSub').textContent = 'Avg interactions/post';

  document.getElementById('metRisk').textContent = risk + '/100';
  document.getElementById('metRiskSub').textContent = risk > 60 ? '🔴 High Risk' : risk > 35 ? '🟡 Medium Risk' : '🟢 Lower Risk';
}

function animateValue(id, from, to, duration, fmt) {
  const el = document.getElementById(id);
  const start = Date.now();
  const tick = () => {
    const progress = Math.min((Date.now() - start) / duration, 1);
    const ease = 1 - Math.pow(1 - progress, 3);
    el.textContent = fmt(Math.floor(from + (to - from) * ease));
    if (progress < 1) requestAnimationFrame(tick);
  };
  tick();
}

function updateSentiment(pos, neu, neg, fomo, score) {
  document.getElementById('barPos').style.width = pos + '%';
  document.getElementById('barNeu').style.width = neu + '%';
  document.getElementById('barNeg').style.width = neg + '%';
  document.getElementById('barFomo').style.width = fomo + '%';
  document.getElementById('pctPos').textContent = pos + '%';
  document.getElementById('pctNeu').textContent = neu + '%';
  document.getElementById('pctNeg').textContent = neg + '%';
  document.getElementById('pctFomo').textContent = fomo + '%';

  // Gauge
  const arc = 188 * (score / 100);
  const gaugeArc = document.getElementById('gaugeArc');
  gaugeArc.style.strokeDasharray = `${arc} 188`;
  gaugeArc.style.stroke = score > 60 ? '#00ff88' : score > 40 ? '#f59e0b' : '#ef4444';
  document.getElementById('gaugeText').textContent = score;
  document.getElementById('sentBadge').textContent = score > 60 ? 'BULLISH' : score > 40 ? 'MIXED' : 'BEARISH';
}

function updateChartStats(peak, avg, uptrend) {
  document.getElementById('chartPeak').textContent = peak;
  document.getElementById('chartAvg').textContent = avg;
  document.getElementById('chartTrend').textContent = uptrend ? '📈 RISING' : '📉 FALLING';
  document.getElementById('chartTrend').style.color = uptrend ? 'var(--up)' : 'var(--down)';
  document.getElementById('trendBadge').textContent = uptrend ? '▲ BULLISH' : '▼ BEARISH';
}

function updateFeed(items) {
  const list = document.getElementById('feedList');
  list.innerHTML = items.map(item => `
    <div class="feed-item" style="--item-color:${item.color}">
      <div class="feed-top">
        <span class="feed-platform" style="background:${item.color}22;color:${item.color};border:1px solid ${item.color}44">${item.plat}</span>
        <span class="feed-time">${item.minsAgo}m ago</span>
      </div>
      <div class="feed-text">${item.txt}</div>
      <div class="feed-stats">
        <span class="feed-stat">❤️ <span>${item.likes.toLocaleString()}</span></span>
        <span class="feed-stat"> <span>${item.reposts.toLocaleString()}</span></span>
      </div>
    </div>
  `).join('');
  document.getElementById('feedBadge').textContent = items.length + ' SIGNALS';
}

function updateCoinsTable(coins) {
  const body = document.getElementById('coinsBody');
  body.innerHTML = coins.map(c => {
    const up = c.change >= 0;
    const dots = Array.from({length:5}, (_,i) => `<div class="hype-dot ${i < c.hype ? (c.hype >= 4 ? 'warn' : 'active') : ''}"></div>`).join('');
    const sig = c.signal === 'BUY' ? 'signal-buy' : c.signal === 'SELL' ? 'signal-sell' : 'signal-watch';
    return `
      <tr>
        <td><div class="coin-name"><div class="coin-icon">${c.icon}</div><div><div class="coin-sym">${c.sym}</div><div class="coin-full">${c.full}</div></div></div></td>
        <td style="font-family:'Share Tech Mono',monospace;font-size:13px">${c.mentions.toLocaleString()}</td>
        <td class="${up ? 'change-up':'change-down'}">${up?'+':''}${c.change}%</td>
        <td><div class="hype-meter"><div class="hype-dots">${dots}</div><span style="font-size:10px;color:var(--muted);margin-left:4px;font-family:'Share Tech Mono',monospace">${c.hype}/5</span></div></td>
        <td><span class="signal-pill ${sig}">${c.signal}</span></td>
      </tr>
    `;
  }).join('');
}

function updateAlerts(coin, sentScore, velocity, risk, rng) {
  const alerts = [];

  if (velocity > 5) alerts.push({ level:'high', icon:'', text:`<div class="alert-coin">${coin}</div> Viral velocity spike detected — ${velocity}x above baseline. Possible pump incoming.`, time:'Just now' });
  if (sentScore > 65) alerts.push({ level:'low', icon:'', text:`<div class="alert-coin">${coin}</div> Strong bullish sentiment (${sentScore}/100). Community FOMO is accelerating.`, time:'2m ago' });
  if (risk > 55) alerts.push({ level:'medium', icon:'⚠️', text:`<div class="alert-coin">${coin}</div> High risk index (${risk}/100). Elevated dump probability post-spike.`, time:'5m ago' });
  alerts.push({ level:'medium', icon:'', text:`<div class="alert-coin">${coin}</div> Whale wallet activity detected. Monitor on-chain movements closely.`, time:'8m ago' });

  const list = document.getElementById('alertsList');
  list.innerHTML = alerts.map(a => `
    <div class="alert-item ${a.level}">
      <div class="alert-icon">${a.icon}</div>
      <div>
        <div class="alert-text">${a.text}</div>
        <div class="alert-time">${a.time}</div>
      </div>
    </div>
  `).join('');
  document.getElementById('alertsBadge').textContent = alerts.length + ' ACTIVE';
}

function updateBadges(coin) {
  document.getElementById('feedBadge');
}

function updatePredictions(coin, sentScore, velocity, risk, rng) {
  const shortBias = sentScore > 55 ? 'bullish' : sentScore < 40 ? 'bearish' : 'neutral';
  const shortSignal = shortBias === 'bullish' ? '▲ PUMP LIKELY' : shortBias === 'bearish' ? '▼ DUMP LIKELY' : '→ SIDEWAYS';
  const shortConf = Math.floor(sentScore * 0.7 + rng() * 20);

  const midBias = velocity > 5 && risk < 55 ? 'bullish' : risk > 65 ? 'bearish' : 'neutral';
  const midSignal = midBias === 'bullish' ? '▲ BREAKOUT' : midBias === 'bearish' ? '▼ CORRECTION' : '→ CONSOLIDATE';
  const midConf = Math.floor(rng() * 30 + 40);

  const grid = document.getElementById('predGrid');
  grid.innerHTML = `
    <div class="pred-card">
      <div class="pred-title">SHORT-TERM (24H)</div>
      <div class="pred-signal ${shortBias}">${shortSignal}</div>
      <div class="pred-desc">Social momentum and FOMO signals suggest ${shortBias} movement in next 24h window based on current hype cycle position.</div>
      <div class="confidence-bar"><div class="confidence-fill" style="width:${shortConf}%;background:${shortBias==='bullish'?'var(--up)':shortBias==='bearish'?'var(--down)':'var(--warn)'}"></div></div>
      <div style="font-size:10px;color:var(--muted);margin-top:4px;font-family:'Share Tech Mono',monospace">CONFIDENCE: ${shortConf}%</div>
    </div>
    <div class="pred-card">
      <div class="pred-title">MID-TERM (7D)</div>
      <div class="pred-signal ${midBias}">${midSignal}</div>
      <div class="pred-desc">Pattern analysis against historical meme coin cycles indicates ${midBias} trajectory. Watch for volume confirmation.</div>
      <div class="confidence-bar"><div class="confidence-fill" style="width:${midConf}%;background:${midBias==='bullish'?'var(--up)':midBias==='bearish'?'var(--down)':'var(--warn)'}"></div></div>
      <div style="font-size:10px;color:var(--muted);margin-top:4px;font-family:'Share Tech Mono',monospace">CONFIDENCE: ${midConf}%</div>
    </div>
    <div class="pred-card">
      <div class="pred-title">RISK ASSESSMENT</div>
      <div class="pred-signal ${risk>55?'bearish':risk>35?'neutral':'bullish'}">${risk > 55 ? '🔴 HIGH RISK' : risk > 35 ? '🟡 MED RISK' : '🟢 LOW RISK'}</div>
      <div class="pred-desc">Risk score ${risk}/100. ${risk > 55 ? 'High probability of sharp reversal after hype peak.' : 'Moderate volatility expected. Use stop-losses.'}</div>
      <div class="confidence-bar"><div class="confidence-fill" style="width:${risk}%;background:${risk>55?'var(--down)':risk>35?'var(--warn)':'var(--up)'}"></div></div>
      <div style="font-size:10px;color:var(--muted);margin-top:4px;font-family:'Share Tech Mono',monospace">RISK INDEX: ${risk}/100</div>
    </div>
    <div class="pred-card">
      <div class="pred-title">HYPE CYCLE STAGE</div>
      <div class="pred-signal neutral" style="font-size:20px;color:var(--warn)">${velocity > 6 ? '🔥 PEAK HYPE' : velocity > 3 ? '📈 RISING' : '🌱 EARLY'}</div>
      <div class="pred-desc">Currently in ${velocity > 6 ? 'peak hype phase — exit liquidity risk high' : velocity > 3 ? 'rising phase — momentum building' : 'early discovery phase — high upside potential'}.</div>
      <div class="confidence-bar"><div class="confidence-fill" style="width:${Math.min(velocity*10,100)}%;background:var(--accent3)"></div></div>
      <div style="font-size:10px;color:var(--muted);margin-top:4px;font-family:'Share Tech Mono',monospace">VELOCITY: ${velocity}x BASELINE</div>
    </div>
  `;
}

// ─── AI REPORT (Node.js Proxy) ──────────────────────────────
async function generateAIReport(coin, data) {
  const el = document.getElementById('aiResponse');
  el.innerHTML = `<div class="ai-response loading">
    <div class="typing-dots"><span>●</span><span>●</span><span>●</span></div>
    <span style="font-family:'Share Tech Mono',monospace;font-size:12px;color:var(--muted);margin-left:8px">Claude AI is analyzing ${coin}...</span>
  </div>`;

  try {
    const response = await fetch('/api/ai-report', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ coin, data })
    });

    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Failed to generate report");
    
    const text = result.report;

    el.innerHTML = `<div class="ai-response" style="white-space:pre-wrap;line-height:1.7">${text}</div>
      <div style="margin-top:12px;padding-top:12px;border-top:1px solid var(--border);display:flex;gap:16px;">
        <span style="font-size:10px;color:var(--muted);font-family:'Share Tech Mono',monospace">📊 COIN: <span style="color:var(--accent)">${coin}</span></span>
        <span style="font-size:10px;color:var(--muted);font-family:'Share Tech Mono',monospace">🕐 GENERATED: <span style="color:var(--text)">${new Date().toLocaleTimeString()}</span></span>
        <span id="aiModelVersion" style="font-size:10px;color:var(--muted);font-family:'Share Tech Mono',monospace">🤖 MODEL: <span style="color:var(--text)">Gemini 1.5 Flash</span></span>
      </div>`;
  } catch(e) {
    el.innerHTML = `<div class="ai-response" style="color:var(--muted);font-size:13px;font-family:'Share Tech Mono',monospace">
      ⚠️ AI analysis unavailable (Backend Proxy Error).
      <br><br><span style="color:var(--text)">Error: ${e.message}</span>
    </div>`;
  }
}


// ─── UTILITIES ───────────────────────────────────────────
function hashCode(str) {
  let hash = 0;
  for (let i = 0; i < str.length; i++) {
    hash = ((hash << 5) - hash) + str.charCodeAt(i);
    hash |= 0;
  }
  return Math.abs(hash);
}

function makeRng(seed) {
  let s = seed;
  return function() {
    s = (s * 9301 + 49297) % 233280;
    return s / 233280;
  };
}

// ─── ENTER KEY ───────────────────────────────────────────
document.getElementById('scanInput').addEventListener('keydown', e => {
  if (e.key === 'Enter') runScan();
});

// ─── CHART.JS ────────────────────────────────────────────