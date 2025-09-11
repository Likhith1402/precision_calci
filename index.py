# scicalc.py
# Single-file arbitrary-precision scientific calculator + unit converter (Flask)
# UI: single hovering card, all CSS/JS inline, served at http://127.0.0.1:4280

from decimal import Decimal, getcontext, localcontext
from flask import Flask, request, jsonify, Response
import re

app = Flask(__name__)

INDEX_HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>∞ Precision Scientific Calculator</title>
  <style>
    :root {
      --bg: #0b1020;
      --card: #0f1630;
      --accent: #6ee7ff;
      --accent-soft: rgba(110,231,255,.16);
      --violet-soft: rgba(139,92,246,.14);
      --text: #e6eefc;
      --muted: #9cb2d9;
      --danger: #ff6b6b;
      --good: #7CFCBD;
      --shadow: 0 24px 90px rgba(0,0,0,.55);
      --radius: 22px;
      --radius-sm: 14px;
      --key-bg: rgba(255,255,255,.035);
      --key-bg-hover: rgba(255,255,255,.06);
      --key-border: rgba(255,255,255,.08);
      --border-soft: rgba(255,255,255,.06);
      --pill-bg: rgba(255,255,255,.05);
    }
    /* Light theme variables (overridden when body.light) */
    body.light {
      --bg: #f6f7fb;
      --card: #ffffff;
      --accent: #0ea5e9;
      --accent-soft: rgba(14,165,233,.18);
      --violet-soft: rgba(124,58,237,.12);
      --text: #0f172a;
      --muted: #475569;
      --danger: #ef4444;
      --good: #10b981;
      --shadow: 0 20px 60px rgba(2,6,23,.1);
      --key-bg: #f3f6fb;
      --key-bg-hover: #eaf0f9;
      --key-border: #e5eaf3;
      --border-soft: #e8edf6;
      --pill-bg: #f4f7fc;
    }

    * { box-sizing: border-box; }
    html, body {
      height: 100%; margin: 0;
      background:
        radial-gradient(1100px 800px at 75% 5%, #18234a 0%, var(--bg) 60%) fixed,
        radial-gradient(900px 700px at -10% 100%, #121a38 0%, transparent 60%) fixed;
      color: var(--text);
      -webkit-font-smoothing: antialiased;
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, "Helvetica Neue", Arial, "Noto Sans";
      transition: background-color .35s ease, color .35s ease;
    }
    body.light {
      background: radial-gradient(1200px 900px at 80% -10%, #e9f4ff 0%, #f6f7fb 55%);
    }

    .wrap { min-height: 100%; display: grid; place-items: center; padding: 38px 24px; }
    .card {
      width: min(640px, 96vw);
      background: linear-gradient(180deg, rgba(255,255,255,.05), rgba(255,255,255,.015)), var(--card);
      border-radius: var(--radius);
      border: 1px solid var(--border-soft);
      box-shadow: var(--shadow);
      position: relative; overflow: hidden; backdrop-filter: blur(8px);
      transition: transform .28s ease, box-shadow .28s ease, border-color .25s ease;
    }
    body.light .card { background: var(--card); }
    .card:hover { transform: translateY(-4px); border-color: rgba(110,231,255,.25); box-shadow: 0 34px 120px rgba(0,0,0,.18); }
    .glow {
      position: absolute; inset: -40%;
      background:
        radial-gradient(420px 260px at 85% -10%, var(--accent-soft), transparent 65%),
        radial-gradient(420px 260px at 0% 100%, var(--violet-soft), transparent 70%);
      filter: blur(40px); z-index: 0; pointer-events: none;
    }
    header { position: relative; z-index: 2; padding: 18px 22px 10px; display: flex; align-items: center; justify-content: space-between; }
    .title { display: flex; gap: 10px; align-items: baseline; }
    .title h1 { margin: 0; font-size: 18px; font-weight: 700; letter-spacing: .35px; }
    .badge { font-size: 11px; padding: 2px 8px; border-radius: 999px; background: rgba(110,231,255,.12); border: 1px solid rgba(110,231,255,.35); color: var(--accent); }
    .controls { display:flex; flex-wrap: wrap; align-items:center; gap:10px; }
    .toggle { background: var(--pill-bg); border: 1px solid var(--border-soft); border-radius: 999px; padding: 3px; display: inline-flex; gap: 4px; }
    .toggle button {
      border: 0; background: transparent; color: var(--muted); font-size: 12px; padding: 6px 10px; border-radius: 999px; cursor: pointer;
      transition: background .2s ease, color .2s ease;
    }
    .toggle button.active { background: var(--accent-soft); color: var(--text); }

    .pill {
      border: 1px solid var(--border-soft); border-radius: 999px;
      padding: 6px 10px; background: var(--pill-bg); color: var(--muted);
      font-size: 12px; cursor: pointer; transition: filter .2s ease, background .2s ease;
    }
    .pill:hover { filter: brightness(1.05); }

    .display {
      position: relative; z-index: 2; padding: 8px 22px 6px; text-align: right;
      border-top: 1px solid var(--border-soft); border-bottom: 1px solid var(--border-soft);
      background: linear-gradient(180deg, rgba(255,255,255,.02), rgba(255,255,255,.01));
    }
    .expr { min-height: 28px; color: var(--muted); font-size: 14px; letter-spacing: .45px; word-wrap: break-word; word-break: break-all; }
    .result { min-height: 58px; font-size: clamp(22px, 4.3vw, 38px); font-weight: 700; line-height: 1.25; margin: 4px 0 10px; word-wrap: break-word; word-break: break-all; }

    .keys { position: relative; z-index: 2; padding: 12px; display: grid; grid-template-columns: repeat(6, 1fr); gap: 10px; }
    .key {
      border: 1px solid var(--key-border); background: var(--key-bg); color: var(--text);
      padding: 12px 10px; text-align: center; border-radius: var(--radius-sm); cursor: pointer; user-select: none;
      font-weight: 600; letter-spacing: .3px; transition: transform .07s ease, background .15s ease, border-color .15s ease;
      box-shadow: inset 0 -1px 0 rgba(255,255,255,.03);
    }
    .key:hover { background: var(--key-bg-hover); border-color: rgba(110,231,255,.25); }
    .key:active { transform: translateY(1px) scale(.995); }
    .key.wide { grid-column: span 2; }
    .key.equal { background: rgba(110,231,255,.2); border-color: rgba(110,231,255,.5); }
    .key.danger { color: var(--danger); border-color: rgba(255,107,107,.3); }
    .key.good { color: var(--good); border-color: rgba(124,252,189,.28); }

    .history { position: relative; z-index: 2; padding: 10px 12px 14px; border-top: 1px solid var(--border-soft); display: none; }
    .history.visible { display: block; }
    .history-item { display: flex; justify-content: space-between; gap: 10px; align-items: baseline; padding: 6px 8px; border-radius: 10px; background: var(--key-bg); border: 1px solid var(--border-soft); margin-bottom: 8px; font-size: 13px; color: var(--muted); }
    .history-item .h-res { color: var(--text); font-weight: 600; }
    .history-empty { color: var(--muted); font-size: 12px; text-align: center; padding: 6px; }

    /* Converter */
    .converter { position: relative; z-index: 2; padding: 12px 14px 16px; border-top: 1px solid var(--border-soft); display: none; }
    .converter.visible { display: block; }
    .conv-row { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 8px; }
    .conv-grid { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; }
    .conv-field, .conv-select {
      background: var(--pill-bg); color: var(--text); border: 1px solid var(--border-soft); border-radius: 10px;
      padding: 10px 12px; font-size: 14px; width: 100%;
    }
    body.light .conv-field, body.light .conv-select { color: var(--text); }
    .conv-note { color: var(--muted); font-size: 12px; text-align: right; }

    footer { z-index: 2; position: relative; padding: 8px 16px 16px; display: flex; justify-content: space-between; align-items: center; color: var(--muted); font-size: 12px; }
    .tiny { opacity: .85; }
    a, a:visited { color: var(--accent); text-decoration: none; }
    a:hover { text-decoration: underline; }
    .card:focus-within { outline: 2px solid rgba(110,231,255,.35); outline-offset: 4px; }
  </style>
</head>
<body>
  <div class="wrap">
    <div class="card" tabindex="0" aria-label="Scientific calculator card">
      <div class="glow"></div>
      <header>
        <div class="title">
          <h1>∞ Precision Calc</h1>
          <span class="badge">Scientific</span>
        </div>
        <div class="controls">
          <div class="toggle" role="tablist" aria-label="Angle mode">
            <button id="btnRad" class="active" aria-selected="true">Rad</button>
            <button id="btnDeg" aria-selected="false">Deg</button>
          </div>
          <button id="btnHistory" class="pill" title="Show/Hide history">History</button>
          <button id="btnConverter" class="pill" title="Show/Hide unit converter">Convert</button>
          <button id="btnClearHistory" class="pill" title="Clear history">Clear</button>
          <div class="toggle" role="tablist" aria-label="Theme">
            <button id="btnDark" class="active" aria-selected="true">Dark</button>
            <button id="btnLight" aria-selected="false">Light</button>
          </div>
        </div>
      </header>

      <section class="display">
        <div id="expr" class="expr"></div>
        <div id="result" class="result">0</div>
      </section>

      <section class="keys">
        <!-- Top Ops -->
        <div class="key danger" data-action="clear" title="All Clear">AC</div>
        <div class="key" data-action="backspace" title="Delete">⌫</div>
        <div class="key" data-key="(">(</div>
        <div class="key" data-key=")">)</div>
        <div class="key" data-key=",">,</div>
        <div class="key" data-key="^">^</div>

        <!-- Circular Trig -->
        <div class="key" data-fn="sin">sin</div>
        <div class="key" data-fn="cos">cos</div>
        <div class="key" data-fn="tan">tan</div>
        <div class="key" data-fn="asin">asin</div>
        <div class="key" data-fn="acos">acos</div>
        <div class="key" data-fn="atan">atan</div>

        <!-- Hyperbolic -->
        <div class="key" data-fn="sinh">sinh</div>
        <div class="key" data-fn="cosh">cosh</div>
        <div class="key" data-fn="tanh">tanh</div>
        <div class="key" data-fn="log">log</div>
        <div class="key" data-fn="ln">ln</div>
        <div class="key" data-fn="sqrt">√</div>

        <!-- Exp / Factorial & Const -->
        <div class="key" data-fn="exp">exp</div>
        <div class="key" data-fn="pow10">10^x</div>
        <div class="key" data-key="!">x!</div>
        <div class="key" data-key="π">π</div>
        <div class="key" data-key="e">e</div>
        <div class="key good" data-mem="MC">MC</div>

        <!-- Memory -->
        <div class="key good" data-mem="MR">MR</div>
        <div class="key good" data-mem="M+">M+</div>
        <div class="key good" data-mem="M-">M−</div>
        <div class="key" data-key="÷">÷</div>
        <div class="key" data-key="%">%</div>
        <div class="key" data-action="ans">ANS</div>

        <!-- Digits / Ops -->
        <div class="key" data-key="7">7</div>
        <div class="key" data-key="8">8</div>
        <div class="key" data-key="9">9</div>
        <div class="key" data-key="×">×</div>
        <div class="key" data-key="-">−</div>
        <div class="key" data-key="+">+</div>

        <div class="key wide" data-key="0">0</div>
        <div class="key" data-key=".">.</div>
        <div class="key wide" data-action="negate">±</div>
        <div class="key equal" data-action="equals">=</div>
      </section>

      <!-- Unit Converter -->
      <section id="converter" class="converter" aria-live="polite">
        <div class="conv-row">
          <input id="convAmount" class="conv-field" type="text" placeholder="Enter amount (e.g., 12.5)" />
          <select id="convCategory" class="conv-select" title="Category">
            <option value="length">Length</option>
            <option value="mass">Mass</option>
            <option value="volume">Volume</option>
            <option value="temperature">Temperature</option>
          </select>
        </div>
        <div class="conv-grid">
          <select id="convFrom" class="conv-select"></select>
          <span style="display:flex;align-items:center;justify-content:center;color:var(--muted)">→</span>
          <select id="convTo" class="conv-select"></select>
        </div>
        <div class="conv-row" style="margin-top:10px;">
          <input id="convResult" class="conv-field" type="text" placeholder="Result" readonly />
          <button id="convDo" class="pill" style="width:100%;">Convert</button>
        </div>
        <div class="conv-note">High-precision Decimal conversions (temp uses exact affine transforms).</div>
      </section>

      <section id="history" class="history" aria-live="polite">
        <div class="history-empty">No history yet. Do a calculation to populate this list.</div>
      </section>

      <footer>
        <span class="tiny">Arbitrary precision; % is postfix (e.g., 200×15% → 30).</span>
        <span class="tiny"><kbd>Enter</kbd>=equals, <kbd>Backspace</kbd>=delete</span>
      </footer>
    </div>
  </div>

  <script>
    // ---------- Client-side logic ----------
    const exprEl = document.getElementById('expr');
    const resultEl = document.getElementById('result');
    const btnRad = document.getElementById('btnRad');
    const btnDeg = document.getElementById('btnDeg');
    const btnHistory = document.getElementById('btnHistory');
    const btnConverter = document.getElementById('btnConverter');
    const btnClearHistory = document.getElementById('btnClearHistory');
    const historyEl = document.getElementById('history');
    const converterEl = document.getElementById('converter');

    const btnDark = document.getElementById('btnDark');
    const btnLight = document.getElementById('btnLight');

    // Converter elements
    const convAmount = document.getElementById('convAmount');
    const convCategory = document.getElementById('convCategory');
    const convFrom = document.getElementById('convFrom');
    const convTo = document.getElementById('convTo');
    const convDo = document.getElementById('convDo');
    const convResult = document.getElementById('convResult');

    let angleMode = localStorage.getItem('angleMode') || 'rad';
    let theme = localStorage.getItem('theme') || (window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark');
    let expr = '';
    let lastAns = '0';
    let memory = localStorage.getItem('memory') || '0';
    let history = JSON.parse(localStorage.getItem('history') || '[]');

    const unitOptions = {
      length: ['m','km','cm','mm','in','ft','yd','mi'],
      mass: ['kg','g','mg','lb','oz'],
      volume: ['L','mL','gal','fl_oz'],
      temperature: ['C','F','K'],
    };

    const update = () => { exprEl.textContent = expr; };
    const refreshAngleButtons = () => {
      btnRad.classList.toggle('active', angleMode === 'rad');
      btnDeg.classList.toggle('active', angleMode === 'deg');
      btnRad.setAttribute('aria-selected', angleMode === 'rad');
      btnDeg.setAttribute('aria-selected', angleMode === 'deg');
    };
    const refreshThemeButtons = () => {
      btnDark.classList.toggle('active', theme === 'dark');
      btnLight.classList.toggle('active', theme === 'light');
      btnDark.setAttribute('aria-selected', theme === 'dark');
      btnLight.setAttribute('aria-selected', theme === 'light');
      document.body.classList.toggle('light', theme === 'light');
    };
    const saveMemory = () => localStorage.setItem('memory', memory);
    const saveHistory = () => localStorage.setItem('history', JSON.stringify(history));

    const renderHistory = () => {
      historyEl.innerHTML = '';
      if (!history.length) {
        const d = document.createElement('div');
        d.className = 'history-empty';
        d.textContent = 'No history yet. Do a calculation to populate this list.';
        historyEl.appendChild(d);
        return;
      }
      history.slice().reverse().forEach(item => {
        const row = document.createElement('div');
        row.className = 'history-item';
        const l = document.createElement('div'); l.textContent = item.expr;
        const r = document.createElement('div'); r.className = 'h-res';  r.textContent = item.res;
        row.appendChild(l); row.appendChild(r);
        row.addEventListener('click', () => { expr = item.res; update(); });
        historyEl.appendChild(row);
      });
    };

    const setAngle = (mode) => { angleMode = mode; localStorage.setItem('angleMode', mode); refreshAngleButtons(); };
    btnRad.addEventListener('click', () => setAngle('rad'));
    btnDeg.addEventListener('click', () => setAngle('deg'));
    refreshAngleButtons();

    // Theme toggle
    const setTheme = (t) => { theme = t; localStorage.setItem('theme', t); refreshThemeButtons(); };
    btnDark.addEventListener('click', () => setTheme('dark'));
    btnLight.addEventListener('click', () => setTheme('light'));
    refreshThemeButtons();

    // History & Converter toggles
    btnHistory.addEventListener('click', () => {
      historyEl.classList.toggle('visible');
      if (historyEl.classList.contains('visible')) renderHistory();
    });
    btnClearHistory.addEventListener('click', () => { history = []; saveHistory(); renderHistory(); });
    btnConverter.addEventListener('click', () => {
      converterEl.classList.toggle('visible');
      if (converterEl.classList.contains('visible')) { populateUnits(); }
    });

    // Populate converter unit selects
    function populateUnits() {
      const cat = convCategory.value;
      const opts = unitOptions[cat] || [];
      convFrom.innerHTML = ''; convTo.innerHTML = '';
      for (const u of opts) {
        const o1 = document.createElement('option'); o1.value = u; o1.textContent = u;
        const o2 = document.createElement('option'); o2.value = u; o2.textContent = u;
        convFrom.appendChild(o1); convTo.appendChild(o2);
      }
      if (opts.length >= 2) { convFrom.value = opts[0]; convTo.value = opts[1]; }
    }
    convCategory.addEventListener('change', populateUnits);
    populateUnits();

    // Converter action
    convDo.addEventListener('click', async () => {
      const amount = convAmount.value.trim();
      if (!amount) { convResult.value = ''; return; }
      const payload = { amount, category: convCategory.value, from_unit: convFrom.value, to_unit: convTo.value };
      try {
        const res = await fetch('/convert', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload) });
        const data = await res.json();
        if (data.ok) convResult.value = data.result; else convResult.value = data.error || 'Error';
      } catch (e) {
        convResult.value = 'Network error';
      }
    });

    document.querySelectorAll('.key').forEach(k => {
      k.addEventListener('click', async () => {
        const key = k.dataset.key;
        const action = k.dataset.action;
        const fn = k.dataset.fn;
        const mem = k.dataset.mem;

        if (mem) {
          if (mem === 'MC') { memory = '0'; saveMemory(); k.textContent='MC✓'; setTimeout(()=>k.textContent='MC',800);}
          if (mem === 'MR') { expr += memory; update(); }
          if (mem === 'M+') { memory = (await computeBinary(memory, '+', resultEl.textContent)); saveMemory(); flash(k); }
          if (mem === 'M-') { memory = (await computeBinary(memory, '-', resultEl.textContent)); saveMemory(); flash(k); }
          return;
        }

        if (key) { expr += key; update(); return; }

        if (fn) {
          if (fn === 'pow10') { expr += '10^'; update(); return; }
          if (fn === 'exp')   { expr += 'exp('; update(); return; }
          const map = {
            sin:'sin(', cos:'cos(', tan:'tan(',
            asin:'asin(', acos:'acos(', atan:'atan(',
            sinh:'sinh(', cosh:'cosh(', tanh:'tanh(',
            log:'log(', ln:'ln(', sqrt:'sqrt('
          };
          expr += map[fn] || ''; update(); return;
        }

        if (action === 'clear') { expr = ''; resultEl.textContent = '0'; update(); return; }
        if (action === 'backspace') { expr = expr.slice(0,-1); update(); return; }
        if (action === 'ans') { expr += lastAns; update(); return; }
        if (action === 'negate') { expr = `-(${expr || '0'})`; update(); return; }

        if (action === 'equals') {
          if (!expr.trim()) return;
          const payload = { expr, angle_mode: angleMode };
          try {
            const res = await fetch('/evaluate', {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify(payload)
            });
            const data = await res.json();
            if (data.ok) {
              resultEl.textContent = data.result;
              lastAns = data.result;
              history.push({ expr, res: data.result }); if (history.length > 50) history.shift();
              saveHistory();
              if (historyEl.classList.contains('visible')) renderHistory();
            } else {
              resultEl.textContent = data.error || 'Error';
            }
          } catch (e) {
            resultEl.textContent = 'Network error';
          }
          return;
        }
      });
    });

    // Keyboard support
    window.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') { document.querySelector('[data-action="equals"]').click(); e.preventDefault(); }
      else if (e.key === 'Backspace') { document.querySelector('[data-action="backspace"]').click(); }
      else if (e.key.length === 1) { let t = e.key; if (t === '*') t = '×'; if (t === '/') t = '÷'; expr += t; update(); }
    });

    function flash(el){ el.textContent = el.textContent.replace('M','M✓'); setTimeout(()=>el.textContent = el.textContent.replace('✓',''), 700); }
    async function computeBinary(a, op, b){
      const payload = { expr: `${a}${op}${b}`, angle_mode: angleMode };
      const res = await fetch('/evaluate', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload) });
      const data = await res.json();
      return data.ok ? data.result : '0';
    }

    update();
  </script>
</body>
</html>
"""

# ---------- Arbitrary-precision evaluator ----------

TOKEN_SPEC = [
    ('NUMBER',  r'\d+(\.\d+)?'),
    ('CONST',   r'\b(pi|π|e)\b'),
    ('FUNC',    r'\b(sin|cos|tan|asin|acos|atan|sinh|cosh|tanh|ln|log|sqrt|exp)\b'),
    ('COMMA',   r','),
    ('OP',      r'[\+\-\*×/÷\^%!]|UNARY_NEG'),
    ('LPAREN',  r'\('),
    ('RPAREN',  r'\)'),
    ('WS',      r'\s+'),
]
token_regex = re.compile('|'.join('(?P<%s>%s)' % pair for pair in TOKEN_SPEC))

def tokenize(s: str):
    for m in token_regex.finditer(s):
        kind = m.lastgroup
        value = m.group()
        if kind == 'WS':
            continue
        yield (kind, value)

precedence = {
    '!': (5, 'right'),   # factorial (postfix)
    '%': (5, 'right'),   # percent as postfix unary (x% -> x/100)
    '^': (4, 'right'),
    '*': (3, 'left'), '×': (3, 'left'),
    '/': (3, 'left'), '÷': (3, 'left'),
    '+': (2, 'left'), '-': (2, 'left'),
}
UNARY_NEG = 'UNARY_NEG'

def to_rpn(tokens):
    output = []
    stack = []
    prev = None
    for kind, val in tokens:
        if kind in ('NUMBER', 'CONST'):
            output.append((kind, val)); prev = kind
        elif kind == 'FUNC':
            stack.append((kind, val)); prev = kind
        elif kind == 'COMMA':
            while stack and stack[-1][0] != 'LPAREN':
                output.append(stack.pop())
            prev = kind
        elif kind == 'OP':
            op = val
            if op == '×': op = '*'
            if op == '÷': op = '/'
            if op == '-' and (prev is None or prev in ('OP', 'LPAREN', 'COMMA', 'FUNC')):
                op = UNARY_NEG; prec, assoc = 5, 'right'
            else:
                prec, assoc = precedence[op]
            while stack:
                top = stack[-1]
                if top[0] == 'OP':
                    t_op = top[1]
                    t_prec, t_assoc = (5,'right') if t_op == UNARY_NEG else precedence.get(t_op, (0,'left'))
                    if (assoc == 'left' and prec <= t_prec) or (assoc == 'right' and prec < t_prec):
                        output.append(stack.pop())
                    else:
                        break
                elif top[0] in ('FUNC',):
                    output.append(stack.pop())
                else:
                    break
            stack.append(('OP', op)); prev = 'OP'
        elif kind == 'LPAREN':
            stack.append((kind, val)); prev = kind
        elif kind == 'RPAREN':
            while stack and stack[-1][0] != 'LPAREN':
                output.append(stack.pop())
            if not stack: raise ValueError("Mismatched parentheses")
            stack.pop()
            if stack and stack[-1][0] == 'FUNC':
                output.append(stack.pop())
            prev = kind
        else:
            raise ValueError(f"Unexpected token: {kind}")
    while stack:
        t = stack.pop()
        if t[0] in ('LPAREN','RPAREN'):
            raise ValueError("Mismatched parentheses")
        output.append(t)
    return output

def set_dynamic_precision(expr: str):
    nums = re.findall(r'\d+(?:\.(\d+))?', expr)
    fractional_lengths = [len(x) for x in nums if x]
    ints = re.findall(r'(?<![a-zA-Z_])\d+', expr)
    max_digits = max([len(s) for s in ints], default=0)
    frac = max(fractional_lengths, default=0)
    prec = max(60, (max_digits + frac) * 4 + 60)
    getcontext().prec = prec
    return prec

# High-precision constants
TAU = Decimal('6.283185307179586476925286766559005768394338798750211641949')
PI  = TAU / Decimal(2)
E   = Decimal('2.718281828459045235360287471352662497757247093699959574966')

def dec_factorial(n: int) -> Decimal:
    if n < 0: raise ValueError("Factorial not defined for negative numbers")
    res = Decimal(1)
    for i in range(2, n+1): res *= i
    return res

def reduce_angle(x: Decimal) -> Decimal:
    two_pi = PI * 2
    k = (x / two_pi).to_integral_value(rounding=getcontext().rounding)
    r = x - k * two_pi
    if r > PI: r -= two_pi
    if r < -PI: r += two_pi
    return r

def sin_series(x: Decimal) -> Decimal:
    x = reduce_angle(x)
    term = x; s = term; n = 1
    eps = Decimal(1) / (Decimal(10) ** (getcontext().prec - 5))
    while True:
      term *= -(x*x) / Decimal((2*n)*(2*n+1))
      s_next = s + term
      if abs(term) < eps: return s_next
      s = s_next; n += 1

def cos_series(x: Decimal) -> Decimal:
    x = reduce_angle(x)
    term = Decimal(1); s = term; n = 1
    eps = Decimal(1) / (Decimal(10) ** (getcontext().prec - 5))
    while True:
      term *= -(x*x) / Decimal((2*n-1)*(2*n))
      s_next = s + term
      if abs(term) < eps: return s_next
      s = s_next; n += 1

def atan_series(x: Decimal) -> Decimal:
    if x == 0: return Decimal(0)
    if abs(x) > 1:
        return (PI/2 if x > 0 else -PI/2) - atan_series(Decimal(1)/x)
    term = x; s = term; n = 1
    eps = Decimal(1) / (Decimal(10) ** (getcontext().prec - 5))
    x2 = x*x
    while True:
        term *= -x2
        add = term / Decimal(2*n+1)
        s_next = s + add
        if abs(add) < eps: return s_next
        s = s_next; n += 1

def asin_dec(y: Decimal) -> Decimal:
    if y < -1 or y > 1: raise ValueError("asin undefined for |x|>1")
    if y == 1: return PI/2
    if y == -1: return -PI/2
    denom = (Decimal(1) - y*y)
    if denom == 0: return PI/2 if y > 0 else -PI/2
    return atan_series(y / denom.sqrt())

def acos_dec(y: Decimal) -> Decimal:
    if y < -1 or y > 1: raise ValueError("acos undefined for |x|>1")
    return PI/2 - asin_dec(y)

def sinh_dec(x: Decimal) -> Decimal:
    return (x.exp() - (-x).exp()) / Decimal(2)

def cosh_dec(x: Decimal) -> Decimal:
    return (x.exp() + (-x).exp()) / Decimal(2)

def tanh_dec(x: Decimal) -> Decimal:
    c = cosh_dec(x)
    if c == 0: raise ZeroDivisionError("tanh undefined (cosh=0)")
    return sinh_dec(x) / c

def eval_rpn(rpn, angle_mode='rad') -> Decimal:
    stack = []
    for kind, val in rpn:
        if kind == 'NUMBER':
            stack.append(Decimal(val))
        elif kind == 'CONST':
            if val in ('pi','π'): stack.append(PI)
            elif val == 'e': stack.append(E)
            else: raise ValueError(f"Unknown constant {val}")
        elif kind == 'FUNC':
            if not stack: raise ValueError("Missing argument for function")
            a = stack.pop()
            if val == 'sin':
                x = a * PI / Decimal(180) if angle_mode == 'deg' else a
                stack.append(sin_series(x))
            elif val == 'cos':
                x = a * PI / Decimal(180) if angle_mode == 'deg' else a
                stack.append(cos_series(x))
            elif val == 'tan':
                x = a * PI / Decimal(180) if angle_mode == 'deg' else a
                s = sin_series(x); c = cos_series(x)
                if c == 0: raise ZeroDivisionError("tan undefined (cos=0)")
                stack.append(s / c)
            elif val == 'asin':
                ang = asin_dec(a)
                stack.append(ang if angle_mode == 'rad' else (ang * Decimal(180) / PI))
            elif val == 'acos':
                ang = acos_dec(a)
                stack.append(ang if angle_mode == 'rad' else (ang * Decimal(180) / PI))
            elif val == 'atan':
                ang = atan_series(a)
                stack.append(ang if angleMode == 'rad' else (ang * Decimal(180) / PI))
            elif val == 'sinh':
                stack.append(sinh_dec(a))
            elif val == 'cosh':
                stack.append(cosh_dec(a))
            elif val == 'tanh':
                stack.append(tanh_dec(a))
            elif val == 'ln':
                if a <= 0: raise ValueError("ln undefined for non-positive numbers")
                stack.append(a.ln())
            elif val == 'log':
                if a <= 0: raise ValueError("log10 undefined for non-positive numbers")
                stack.append(a.log10())
            elif val == 'sqrt':
                if a < 0: raise ValueError("sqrt undefined for negative numbers")
                stack.append(a.sqrt())
            elif val == 'exp':
                stack.append(a.exp())
            else:
                raise ValueError(f"Unknown function {val}")
        elif kind == 'OP':
            op = val
            if op == UNARY_NEG:
                if not stack: raise ValueError("Missing operand")
                stack.append(-stack.pop()); continue
            if op == '!':
                if not stack: raise ValueError("Missing operand for factorial")
                a = stack.pop()
                if a != a.to_integral_value(): raise ValueError("Factorial defined for integers only")
                n = int(a); stack.append(dec_factorial(n)); continue
            if op == '%':
                if not stack: raise ValueError("Missing operand for percent")
                a = stack.pop()
                stack.append(a / Decimal(100)); continue
            if len(stack) < 2: raise ValueError("Missing operand")
            b = stack.pop(); a = stack.pop()
            if op == '^':
                if b == b.to_integral_value():
                    stack.append(a ** int(b))
                else:
                    if a <= 0: raise ValueError("a^b with non-integer b requires a>0")
                    stack.append((a.ln() * b).exp())
            elif op == '*':
                stack.append(a * b)
            elif op == '/':
                if b == 0: raise ZeroDivisionError("Division by zero")
                stack.append(a / b)
            elif op == '+':
                stack.append(a + b)
            elif op == '-':
                stack.append(a - b)
            else:
                raise ValueError(f"Unknown operator {op}")
        else:
            raise ValueError(f"Unexpected RPN item {kind}")
    if len(stack) != 1: raise ValueError("Invalid expression")
    return stack[0]

def evaluate_expression(expr: str, angle_mode='rad') -> str:
    s = expr.strip()
    if len(s) > 20000: raise ValueError("Expression too long")
    set_dynamic_precision(s)
    tokens = list(tokenize(s))
    rpn = to_rpn(tokens)
    with localcontext() as ctx:
        ctx.prec = getcontext().prec
        res = eval_rpn(rpn, angle_mode=angle_mode)
    sres = format(res, 'f')
    return sres.rstrip('0').rstrip('.') if '.' in sres else str(res)

# ---------- Unit Conversion Backend ----------

# Base units: length->meter, mass->kilogram, volume->liter. Temperature is affine.
LENGTH_FACTORS = {
    'm': Decimal('1'),
    'km': Decimal('1000'),
    'cm': Decimal('0.01'),
    'mm': Decimal('0.001'),
    'in': Decimal('0.0254'),
    'ft': Decimal('0.3048'),
    'yd': Decimal('0.9144'),
    'mi': Decimal('1609.344'),
}
MASS_FACTORS = {
    'kg': Decimal('1'),
    'g': Decimal('0.001'),
    'mg': Decimal('0.000001'),
    'lb': Decimal('0.45359237'),
    'oz': Decimal('0.028349523125'),
}
VOLUME_FACTORS = {
    'L': Decimal('1'),
    'mL': Decimal('0.001'),
    'gal': Decimal('3.785411784'),     # US liquid gallon
    'fl_oz': Decimal('0.0295735295625') # US fluid ounce
}

def convert_temperature(amount: Decimal, from_u: str, to_u: str) -> Decimal:
    # Convert input to Kelvin, then to target
    f = from_u.upper(); t = to_u.upper()
    if f == 'C': k = amount + Decimal('273.15')
    elif f == 'F': k = (amount - Decimal('32')) * Decimal('5')/Decimal('9') + Decimal('273.15')
    elif f == 'K': k = amount
    else: raise ValueError("Unsupported temperature unit")

    if t == 'C': return k - Decimal('273.15')
    elif t == 'F': return (k - Decimal('273.15')) * Decimal('9')/Decimal('5') + Decimal('32')
    elif t == 'K': return k
    else: raise ValueError("Unsupported temperature unit")

def convert_unit(category: str, amount: str, from_unit: str, to_unit: str) -> str:
    amt = Decimal(amount)
    getcontext().prec = max(getcontext().prec, 80)
    if category == 'length':
        base = amt * LENGTH_FACTORS[from_unit]
        out = base / LENGTH_FACTORS[to_unit]
    elif category == 'mass':
        base = amt * MASS_FACTORS[from_unit]
        out = base / MASS_FACTORS[to_unit]
    elif category == 'volume':
        base = amt * VOLUME_FACTORS[from_unit]
        out = base / VOLUME_FACTORS[to_unit]
    elif category == 'temperature':
        out = convert_temperature(amt, from_unit, to_unit)
    else:
        raise ValueError("Unsupported category")
    s = format(out, 'f')
    return s.rstrip('0').rstrip('.') if '.' in s else str(s)

# ----------- Routes -----------

@app.route('/')
def index():
    return Response(INDEX_HTML, mimetype='text/html')

@app.route('/evaluate', methods=['POST'])
def evaluate():
    data = request.get_json(silent=True) or {}
    expr = data.get('expr', '')
    angle_mode = data.get('angle_mode', 'rad')
    try:
        result = evaluate_expression(expr, angle_mode=angle_mode)
        return jsonify(ok=True, result=result)
    except Exception as e:
        return jsonify(ok=False, error=str(e))

@app.route('/convert', methods=['POST'])
def convert():
    data = request.get_json(silent=True) or {}
    try:
        amount = data['amount']
        category = data['category']
        from_u = data['from_unit']
        to_u = data['to_unit']
        result = convert_unit(category, amount, from_u, to_u)
        return jsonify(ok=True, result=result)
    except Exception as e:
        return jsonify(ok=False, error=str(e))

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=4280, debug=False)
