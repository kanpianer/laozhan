# 老站导航 (laozhan)

> 一些运营 4 年以上的老牌机场。极简静态网站，无框架、无构建依赖。

## 数据从哪来

- **站点名单**：[`kanpianer/jk.bxkp.org`](https://github.com/kanpianer/jk.bxkp.org) 根目录
  `links-map.json` 中 `category` 为 `noble`（老站）与 `airport`（机场）的条目，不含锚点条目。
  访问官网与官网链接统一使用家宽导航短链 `https://jiakuan.link/<slug>`。
- **套餐 / 公告 / 联系方式 / 创立年份**：`data/details.json`，由 AI 每周逐站核实维护，
  每条带 `foundedEvidence`、`sources` 与核实日期。查不到的标空，不编数。
- **只收录运营 4 年以上的**：`yearsVerified` 为真且创立时间距今超过 4 年的站点才发布到
  页面；未满或未证实的列在 `data/pending.json`，不上页面；半年内检测过且未满 4 年的标注 `recheckAt`（检测日 + 6 个月），到期前每周核实跳过、到期后再核实。改名换手的默认按新主体计年限；站长明确收录的例外（如 oixCloud）
  须在卡片与详情标注前身（DlerCloud）与接手年份。

## 自动更新

1. **GitHub Action 每 4 天同步名单**（`.github/workflows/sync-source.yml`）：
   每天触发、用 epoch 天数取模做闸门，严格每 4 天执行一次
   `scripts/sync_source.py`，把数据源的老站分类与 `data/details.json` 合并，
   生成 `data/sites.json`、`data/pending.json` 并注入 `index.html`，有变化才提交。
   也可手动 `workflow_dispatch` 立即同步。
2. **AI 每周核实**（Muse 定时任务 `laozhan-weekly-verify`，每周一 04:30 Asia/Tokyo）：
   逐站打开官网核实套餐（同套餐多周期合并到一个套餐卡）、最新公告、联系方式
   （Telegram 频道/讨论群、邮箱、备用网址、客服）与运营年限；外币价格按当日
   央行中间价换算人民币并标注汇率与日期；更新 `data/details.json` 后跑
   `validate_data.py` + 同步脚本 + 测试，推送仓库并同步预览 Space，汇报变化。
   官网登录墙内看不到的，如实标注，不用第三方价格冒充官网价。

## 页面结构

- 顶部：网站名称「老站导航」+ 副标题「一些运营4年以上的老牌机场」。
- 网站卡片选项区：中央为选中卡，左右两侧逐渐模糊；点击两侧卡片或左右滑动切换，
  也支持方向键与圆点。卡片显示创立年份/运营年数与最低周期起价，起价标注
  月付起 / 季付起 / 年付起等。
- 选中网站介绍：简介、创立年份、官网；其下套餐卡（虚线框，与网站卡区分），
  卡上只显示套餐名称、价格、周期、流量与每 GB 价格；同一套餐的月/季/半年/年
  等周期在同一张卡内用周期切换按钮切换；点击套餐卡瞬间放大并挤压其他元素，
  显示与官网一致的完整信息，点击外部区域收缩复原。
- 每 GB 价格自动计算：月流量套餐为 `周期价 ÷ (每月流量 × 周期月数)`，
  总流量套餐为 `周期价 ÷ 总流量`；价格统一以人民币计价，外币标注原价。
- 套餐下方是最新公告，再下方是联系方式。
- 主题切换与回到顶部按钮的样式和功能与 <https://bang.of.to/> 一致：
  磨砂玻璃圆钮，初始隐藏、滑动时出现、停滑 2 秒淡出；主题共 8 种
  （默认跟随系统深浅色 + 7 种风格），打开时随机、不存本机；
  回到顶部按钮的边框环带即阅读进度。

## 本地运行

```bash
python3 scripts/validate_data.py                 # 校验 details.json
python3 scripts/sync_source.py                   # 从 GitHub 数据源同步并注入 index.html
python3 scripts/sync_source.py --source-file links-map.json   # 离线同步
python3 -m unittest discover -s tests -v         # 测试
python3 -m http.server 8000                      # 本地预览 http://localhost:8000
```

`index.html` 是自包含单文件（数据注入在 `LAOZHAN_DATA` 区块，勿手改该区块），
可直接部署到 GitHub Pages / Cloudflare Pages，也可作为 Space 预览。

## 代码规范

- Python：`ruff check scripts tests`；提交前跑校验与单测（CI 同样执行）。
- 前端：原生 HTML/CSS/JS，无依赖；所有外部数据渲染前转义，链接只允许 http(s)。
- 数据改动只改 `data/details.json`，生成文件（`data/sites.json`、`data/pending.json`、
  `index.html` 数据区块）由同步脚本产生，不手改。

## 预览

Muse Space「老站导航预览」（`lao-zhan-dao-hang-yu-lan`）与仓库 `index.html` 保持一致，
每周核实推送后同步。
