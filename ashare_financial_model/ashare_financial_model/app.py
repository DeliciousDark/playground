from __future__ import annotations

import json
import socket
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer

from .engine import build_market_overview, evaluate_company, search_company


def get_html() -> str:
    return r"""<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>A股财务模型评估</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;600;700&family=DM+Mono:wght@400;500&family=Cormorant+Garamond:wght@600&display=swap');
:root{--bg:#080d12;--bg2:#101822;--bg3:#152231;--bg4:#1d2e41;--line:rgba(255,255,255,.08);--line2:rgba(255,255,255,.14);--text:#ebf2f6;--text2:#97a9b7;--text3:#5f7688;--gold:#d6b26e;--gold2:#f0d39c;--green:#5fc08d;--red:#e27a74;--blue:#6ea8ff;--cyan:#79d2cf;--chip:rgba(214,178,110,.10);}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Noto Serif SC',serif;background:
radial-gradient(circle at top left, rgba(110,168,255,.12), transparent 24%),
radial-gradient(circle at top right, rgba(214,178,110,.10), transparent 28%),
linear-gradient(180deg,#060a0e 0%,#0a121a 100%);
color:var(--text);min-height:100vh}
header{position:sticky;top:0;z-index:30;background:rgba(8,13,18,.9);backdrop-filter:blur(20px);border-bottom:1px solid var(--line)}
.header-inner{max-width:1460px;margin:0 auto;padding:18px 28px;display:flex;align-items:center;gap:18px}
.brand{font-family:'Cormorant Garamond',serif;color:var(--gold);font-size:34px;line-height:1}
.brand small{display:block;font-family:'DM Mono',monospace;font-size:11px;letter-spacing:.2em;color:var(--text3);margin-top:2px}
.clock{font-family:'DM Mono',monospace;font-size:12px;color:var(--text3)}
.spacer{flex:1}
.header-actions{display:flex;gap:10px;align-items:center}
.pill{border:1px solid var(--line2);background:rgba(255,255,255,.02);color:var(--text2);padding:9px 14px;border-radius:999px;font-family:'DM Mono',monospace;font-size:12px}
.pill strong{color:var(--gold);font-weight:500}
.layout{max-width:1460px;margin:0 auto;padding:24px 28px 36px;display:grid;grid-template-columns:320px 1fr 360px;gap:20px}
@media(max-width:1280px){.layout{grid-template-columns:1fr}.rightbar,.leftbar{order:2}}
.panel{border:1px solid var(--line);background:linear-gradient(180deg,rgba(20,31,43,.86),rgba(12,19,27,.9));border-radius:18px;box-shadow:0 18px 60px rgba(0,0,0,.25)}
.leftbar,.rightbar{display:flex;flex-direction:column;gap:18px}
.section{padding:18px 18px 16px}
.section-title{font-family:'DM Mono',monospace;font-size:11px;text-transform:uppercase;letter-spacing:.18em;color:var(--text3);margin-bottom:14px}
.hero{padding:24px 24px 20px}
.hero h1{font-size:28px;line-height:1.25;margin-bottom:12px}
.hero p{color:var(--text2);line-height:1.75;font-size:14px}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:20px}
.stat{padding:14px;border:1px solid var(--line);border-radius:14px;background:rgba(255,255,255,.02)}
.stat .k{font-family:'DM Mono',monospace;font-size:11px;color:var(--text3);margin-bottom:10px}
.stat .v{font-size:28px;color:var(--gold)}
.stat .s{font-size:12px;color:var(--text2);margin-top:6px}
.chat-shell{padding:0 24px 24px}
.chat-box{border:1px solid var(--line);border-radius:18px;background:rgba(5,10,16,.45);overflow:hidden}
.chat-head{padding:14px 16px;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between}
.chat-head .title{font-family:'DM Mono',monospace;font-size:12px;color:var(--text2)}
.chat-head .badge{font-family:'DM Mono',monospace;font-size:11px;color:var(--gold);padding:6px 10px;border-radius:999px;background:var(--chip);border:1px solid rgba(214,178,110,.18)}
.messages{padding:18px;display:flex;flex-direction:column;gap:14px;min-height:520px;max-height:520px;overflow:auto}
.msg{display:flex;gap:12px}
.avatar{width:34px;height:34px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-family:'DM Mono',monospace;font-size:12px;flex-shrink:0}
.avatar.user{background:rgba(110,168,255,.14);color:var(--blue);border:1px solid rgba(110,168,255,.2)}
.avatar.ai{background:rgba(214,178,110,.14);color:var(--gold);border:1px solid rgba(214,178,110,.2)}
.bubble{flex:1;padding:14px 16px;border-radius:16px;border:1px solid var(--line);background:rgba(255,255,255,.02)}
.bubble.user{background:rgba(110,168,255,.06)}
.bubble p{line-height:1.75;color:var(--text2);font-size:14px}
.bubble h3{font-size:18px;margin-bottom:8px}
.inline-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin-top:12px}
.score-card{padding:12px 14px;border-radius:14px;background:rgba(255,255,255,.02);border:1px solid var(--line)}
.score-card .n{font-family:'DM Mono',monospace;font-size:11px;color:var(--text3);margin-bottom:8px}
.score-card .v{font-size:26px;color:var(--gold)}
.dims{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin-top:14px}
.dim{padding:12px;border:1px solid var(--line);border-radius:14px;background:rgba(255,255,255,.018)}
.dim .label{font-size:13px;color:var(--text2);margin-bottom:8px}
.bar{height:7px;background:rgba(255,255,255,.06);border-radius:999px;overflow:hidden}
.fill{height:100%;background:linear-gradient(90deg,var(--gold),var(--gold2))}
.dim .num{font-family:'DM Mono',monospace;font-size:12px;color:var(--gold);margin-top:8px}
.tag-row{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.tag{font-family:'DM Mono',monospace;font-size:11px;color:var(--gold);border:1px solid rgba(214,178,110,.18);background:var(--chip);padding:6px 10px;border-radius:999px}
.input-wrap{padding:14px 16px;border-top:1px solid var(--line);display:flex;gap:12px}
.input{flex:1;background:rgba(255,255,255,.03);border:1px solid var(--line2);color:var(--text);padding:14px 16px;border-radius:14px;font-size:14px;outline:none}
.input:focus{border-color:rgba(214,178,110,.45)}
.btn{border:none;border-radius:14px;padding:0 18px;background:linear-gradient(135deg,var(--gold),#b9904a);color:#0b1016;font-family:'DM Mono',monospace;font-size:12px;cursor:pointer;min-width:108px}
.btn:hover{filter:brightness(1.05)}
.list{display:flex;flex-direction:column;gap:10px}
.list-item{padding:12px 14px;border-radius:14px;border:1px solid var(--line);background:rgba(255,255,255,.02)}
.list-item h4{font-size:15px;margin-bottom:6px}
.list-item p{font-size:13px;color:var(--text2);line-height:1.7}
.mono{font-family:'DM Mono',monospace}
.leader-item{padding:12px 14px;border:1px solid var(--line);border-radius:14px;background:rgba(255,255,255,.02);display:flex;justify-content:space-between;gap:10px}
.leader-item strong{font-size:14px}
.leader-item span{font-size:12px;color:var(--text2)}
.small{font-size:12px;color:var(--text2);line-height:1.7}
.empty{padding:28px 0;text-align:center;color:var(--text3);font-size:13px}
.notice{font-size:12px;color:var(--text3);line-height:1.75}
</style>
</head>
<body>
<header>
  <div class="header-inner">
    <div class="brand">A股财务模型<small>CHINA GAAP SCORING TERMINAL</small></div>
    <div class="clock" id="clock">--:--</div>
    <div class="spacer"></div>
    <div class="header-actions">
      <div class="pill">评分上限 <strong>100</strong></div>
      <div class="pill">输入方式 <strong>代码 / 名称</strong></div>
    </div>
  </div>
</header>

<div class="layout">
  <aside class="leftbar">
    <section class="panel section">
      <div class="section-title">模型原则</div>
      <div class="list" id="logicList"></div>
    </section>
    <section class="panel section">
      <div class="section-title">行业龙头样本</div>
      <div class="list" id="leaderList"></div>
    </section>
  </aside>

  <main class="panel">
    <section class="hero">
      <h1>用对话方式查看 A 股财报质量评分</h1>
      <p>输入上市公司代码或股票名称，系统将基于盈利能力、成长质量、偿债能力、现金流、运营效率和会计稳健性做出 100 分制打分，并给出亮点、风险点、行业龙头对照和评估逻辑。</p>
      <div class="stats">
        <div class="stat">
          <div class="k">内置覆盖</div>
          <div class="v" id="coverage">0</div>
          <div class="s">代表性 A 股样本</div>
        </div>
        <div class="stat">
          <div class="k">行业数</div>
          <div class="v" id="industries">0</div>
          <div class="s">支持横向比较</div>
        </div>
        <div class="stat">
          <div class="k">样本平均 ROE</div>
          <div class="v" id="avgRoe">0</div>
          <div class="s">用于框架参考</div>
        </div>
      </div>
    </section>
    <section class="chat-shell">
      <div class="chat-box">
        <div class="chat-head">
          <div class="title">财报评估对话窗口</div>
          <div class="badge" id="statusBadge">等待输入</div>
        </div>
        <div class="messages" id="messages"></div>
        <div class="input-wrap">
          <input id="queryInput" class="input" placeholder="输入公司代码或名称，例如：600519、贵州茅台、宁德时代" />
          <button class="btn" onclick="submitQuery()">开始评估</button>
        </div>
      </div>
    </section>
  </main>

  <aside class="rightbar">
    <section class="panel section">
      <div class="section-title">评分说明</div>
      <div class="small">
        本模型强调中国财务准则下的报表阅读逻辑，优先检查利润质量、现金回流、杠杆安全和非经常性项目依赖度。它更接近“财务体检”而不是“股价预测”。
      </div>
    </section>
    <section class="panel section">
      <div class="section-title">本次评估摘要</div>
      <div id="summaryBox" class="empty">输入公司后，这里会显示评级摘要和行业对照。</div>
    </section>
    <section class="panel section">
      <div class="section-title">报表提醒</div>
      <div class="notice">
        该网页当前内置的是示范性 A 股样本库与评分引擎，适合先验证交互和分析框架。若要扩展到全部 A 股和最新财报，我们可以继续把数据源接入 AkShare、Tushare 或你自己的数据库。
      </div>
    </section>
  </aside>
</div>

<script>
const API = 'http://localhost:8877';

function tick() {
  const now = new Date();
  const cn = now.toLocaleString('zh-CN', {timeZone: 'Asia/Shanghai', hour12:false});
  document.getElementById('clock').textContent = cn;
}
setInterval(tick, 1000);
tick();

function esc(s) {
  return (s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function appendUserMessage(text) {
  const box = document.getElementById('messages');
  box.insertAdjacentHTML('beforeend', `
    <div class="msg">
      <div class="avatar user">YOU</div>
      <div class="bubble user"><p>${esc(text)}</p></div>
    </div>
  `);
  box.scrollTop = box.scrollHeight;
}

function appendAssistantMessage(payload) {
  const dims = Object.entries(payload.dimensions).map(([name, value]) => `
    <div class="dim">
      <div class="label">${esc(name)}</div>
      <div class="bar"><div class="fill" style="width:${Math.min(100, value / 15 * 100)}%"></div></div>
      <div class="num">${value} / ${name === '盈利能力' ? '18' : name === '成长质量' ? '15' : name === '偿债能力' ? '15' : name === '现金流' ? '15' : name === '运营效率' ? '15' : '16'}</div>
    </div>
  `).join('');

  const logic = payload.logic.map(item => `<div class="list-item"><p>${esc(item)}</p></div>`).join('');
  document.getElementById('logicList').innerHTML = logic;

  const html = `
    <div class="msg">
      <div class="avatar ai">AI</div>
      <div class="bubble">
        <h3>${esc(payload.company.name)} <span class="mono">${payload.company.exchange}${payload.company.code}</span></h3>
        <p>${esc(payload.verdict)}</p>
        <div class="inline-grid">
          <div class="score-card">
            <div class="n">总分</div>
            <div class="v">${payload.score}</div>
          </div>
          <div class="score-card">
            <div class="n">评级</div>
            <div class="v">${esc(payload.rating)}</div>
          </div>
        </div>
        <div class="tag-row">
          <span class="tag">${esc(payload.company.industry)}</span>
          <span class="tag">行业龙头对照</span>
          <span class="tag">中国财务准则导向</span>
        </div>
        <div class="dims">${dims}</div>
        <div class="list" style="margin-top:14px">
          <div class="list-item">
            <h4>核心亮点</h4>
            <p>${payload.highlights.map(esc).join('<br>')}</p>
          </div>
          <div class="list-item">
            <h4>核心风险</h4>
            <p>${payload.risks.map(esc).join('<br>')}</p>
          </div>
          <div class="list-item">
            <h4>行业龙头对照</h4>
            <p>${esc(payload.comparison.summary)}<br><br>
            龙头：${esc(payload.comparison.leader_name)} (${esc(payload.comparison.leader_code)})<br>
            龙头得分：${payload.comparison.leader_score}，当前公司与龙头分差：${payload.comparison.gap_score}<br>
            ROE 差异：${payload.comparison.deltas['ROE']}；净利率差异：${payload.comparison.deltas['净利率']}；收入增速差异：${payload.comparison.deltas['收入增速']}；经营现金含量差异：${payload.comparison.deltas['经营现金含量']}</p>
          </div>
        </div>
      </div>
    </div>
  `;

  const box = document.getElementById('messages');
  box.insertAdjacentHTML('beforeend', html);
  box.scrollTop = box.scrollHeight;

  document.getElementById('summaryBox').innerHTML = `
    <div class="list">
      <div class="list-item">
        <h4>${esc(payload.company.name)} · ${payload.score} 分 · ${esc(payload.rating)}</h4>
        <p>${esc(payload.verdict)}</p>
      </div>
      <div class="list-item">
        <h4>对照龙头</h4>
        <p>${esc(payload.comparison.leader_name)}（${esc(payload.comparison.leader_code)}），分差 ${payload.comparison.gap_score}。</p>
      </div>
    </div>
  `;
}

function appendErrorMessage(text) {
  const box = document.getElementById('messages');
  box.insertAdjacentHTML('beforeend', `
    <div class="msg">
      <div class="avatar ai">AI</div>
      <div class="bubble"><p>${esc(text)}</p></div>
    </div>
  `);
  box.scrollTop = box.scrollHeight;
}

async function loadOverview() {
  const res = await fetch(`${API}/api/overview`);
  const data = await res.json();
  document.getElementById('coverage').textContent = data.coverage;
  document.getElementById('industries').textContent = data.industries;
  document.getElementById('avgRoe').textContent = `${data.market_stats.avg_roe}%`;
  document.getElementById('logicList').innerHTML = `
    <div class="list-item"><p>盈利、成长、偿债、现金流、运营效率、会计稳健性共六大维度，总分 100 分。</p></div>
    <div class="list-item"><p>重点惩罚现金流弱于利润、应收偏高、杠杆过重和其他收益占比过高等报表质量风险。</p></div>
    <div class="list-item"><p>对比同业龙头，帮助判断公司是“行业均值以上”还是“接近头部水准”。</p></div>
  `;
  document.getElementById('leaderList').innerHTML = data.leaders.map(item => `
    <div class="leader-item">
      <div>
        <strong>${esc(item.name)}</strong><br>
        <span>${esc(item.industry)}</span>
      </div>
      <span class="mono">${esc(item.code)}</span>
    </div>
  `).join('');
}

async function submitQuery() {
  const input = document.getElementById('queryInput');
  const query = input.value.trim();
  if (!query) return;
  appendUserMessage(query);
  document.getElementById('statusBadge').textContent = '分析中';
  input.value = '';

  try {
    const res = await fetch(`${API}/api/evaluate`, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({query})
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || '评估失败');
    appendAssistantMessage(data);
    document.getElementById('statusBadge').textContent = '已完成';
  } catch (err) {
    appendErrorMessage(err.message || '评估失败');
    document.getElementById('statusBadge').textContent = '未命中';
  }
}

document.getElementById('queryInput').addEventListener('keydown', (event) => {
  if (event.key === 'Enter') submitQuery();
});

document.getElementById('messages').innerHTML = `
  <div class="msg">
    <div class="avatar ai">AI</div>
    <div class="bubble">
      <p>请输入 A 股上市公司代码或名称。我会输出财务总分、评级、评估意见、评分逻辑、核心亮点、风险点，以及同业龙头对照。</p>
      <div class="tag-row">
        <span class="tag">示例：600519</span>
        <span class="tag">示例：宁德时代</span>
        <span class="tag">示例：招商银行</span>
      </div>
    </div>
  </div>
`;

loadOverview();
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args) -> None:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {fmt % args}")

    def send_json(self, data: dict, status: int = 200) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def send_html(self, html: str) -> None:
        body = html.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self) -> None:
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self) -> None:
        if self.path in {"/", "/index.html"}:
            self.send_html(get_html())
            return
        if self.path == "/health":
            self.send_json({"status": "ok"})
            return
        if self.path == "/api/overview":
            self.send_json(build_market_overview())
            return
        self.send_json({"error": "Not found"}, 404)

    def do_POST(self) -> None:
        if self.path != "/api/evaluate":
            self.send_json({"error": "Not found"}, 404)
            return

        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length else b"{}"
        try:
            body = json.loads(raw)
        except json.JSONDecodeError:
            self.send_json({"error": "请求体不是合法 JSON"}, 400)
            return

        query = (body.get("query") or "").strip()
        if not query:
            self.send_json({"error": "请输入公司代码或名称"}, 400)
            return

        lookup = search_company(query)
        if not lookup:
            self.send_json(
                {
                    "error": "当前样本库中未找到该公司。你可以先试试：贵州茅台、宁德时代、招商银行、迈瑞医疗、万华化学。",
                },
                404,
            )
            return

        payload = evaluate_company(lookup.company, lookup.leader)
        self.send_json(payload)


class ReusableHTTPServer(HTTPServer):
    allow_reuse_address = True


def main() -> None:
    port = 8877
    print("=" * 56)
    print("  A股财务模型评估网页")
    print("=" * 56)
    print(f"本地地址: http://localhost:{port}")
    print("输入公司代码或名称即可查看财务评分。")
    print("-" * 56)
    server = ReusableHTTPServer(("localhost", port), Handler)
    try:
        server.serve_forever()
    except OSError as exc:
        if isinstance(exc, socket.error):
            print(f"启动失败: {exc}")
        else:
            raise
    except KeyboardInterrupt:
        print("\n服务器已停止。")
    finally:
        server.server_close()
