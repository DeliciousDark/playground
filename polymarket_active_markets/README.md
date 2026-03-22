# Polymarket Active Markets

一个更完整的 Python 项目，用来从 Polymarket 获取所有活跃预测市场，保存为 CSV，并通过 Streamlit 网页展示和分析。

## 功能

- 获取活跃市场名称
- 提取各结果概率
- 提取成交量
- 保存为 CSV
- 使用 Streamlit 展示和筛选
- 显示成交量排行、分类分布、结束时间趋势
- 支持定时自动刷新 CSV
- 提供更规范的 Python 包结构

## 技术栈

- Python
- requests
- pandas
- streamlit

## 安装

```bash
cd /Users/yuesenxiaobaihe/Documents/Playground/polymarket_active_markets
export HTTP_PROXY=http://127.0.0.1:15236
export HTTPS_PROXY=http://127.0.0.1:15236
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

如果你访问 Polymarket 需要代理，先执行：

```bash
export HTTP_PROXY=http://127.0.0.1:15236
export HTTPS_PROXY=http://127.0.0.1:15236
```

## 生成 CSV

```bash
export HTTP_PROXY=http://127.0.0.1:15236
export HTTPS_PROXY=http://127.0.0.1:15236
python3 fetch_markets.py
```

或安装后使用命令行入口：

```bash
polymarket-fetch
```

默认会生成：

- `data/active_markets.csv`

## 自动定时刷新

```bash
export HTTP_PROXY=http://127.0.0.1:15236
export HTTPS_PROXY=http://127.0.0.1:15236
python3 run_scheduler.py --interval 15
```

表示每 15 分钟刷新一次数据。

如果已经通过 `pip install -e .` 安装项目，也可以直接运行：

```bash
polymarket-scheduler --interval 15
```

## 启动网页

```bash
export HTTP_PROXY=http://127.0.0.1:15236
export HTTPS_PROXY=http://127.0.0.1:15236
streamlit run app.py
```

页面支持：

- 搜索市场名称
- 按分类筛选
- 设置最小成交量
- 查看成交量 Top 10
- 查看分类成交量分布
- 查看市场结束时间趋势

## 可编辑安装

```bash
pip install -e .
```

## 说明

- 数据来自 Polymarket Gamma API。
- 脚本会自动分页，尽量抓取所有 `active=true` 且 `closed=false` 的市场。
- `probability` 字段会将市场中各 outcome 的概率拼接成易读文本，例如 `Yes: 62.5% | No: 37.5%`。
- 若网络不稳定，抓取逻辑会自动重试；网页在抓取失败时也会保留已有 CSV 数据。
