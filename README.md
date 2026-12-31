# 老站导航

![老站导航网站截图](docs/laozhan.png)

一些运营 4 年以上的老牌机场。极简静态导航站：居中卡片轮播选择机场，下方查看介绍、套餐（人民币价与每 GB 价）、最新公告与联系方式。

## 收录机场（29 家，更新于 2026-12-29）

| # | 机场 | 创立 | 起步价 | 官网 |
|---|---|---|---|---|
| 1 | GLaDOS | 2017 | ¥26 起 | [glados.rocks](https://glados.rocks) |
| 2 | TAG | 2018 | ¥114 起 | [tagss.pro](https://tagss.pro) |
| 3 | oixCloud | 2018（前身 DlerCloud） | ¥20 起 | [oixcloud.com](https://oixcloud.com) |
| 4 | CMYNetwork | 2019 | ¥40.13 起 | [www.cmynetwork.com](https://www.cmynetwork.com) |
| 5 | Just My Socks | 2019 | ¥39.4 起 | [justmysocks.net](https://justmysocks.net) |
| 6 | 大机场 | 2020 | ¥4.99 起 | [大机场.com](https://xn--mesr8b36x.com) |
| 7 | EasyInternet | 2021 | ¥84 起 | [int52.com](https://int52.com) |
| 8 | Godetia | 2021 | ¥25 起 | [ssltd.xyz](https://ssltd.xyz/) |
| 9 | WgetCloud | 2021 | ¥297 起 | [wgetcloud.ltd](https://wgetcloud.ltd) |
| 10 | Miaona! | 2020 | ¥18 起 | [miaona.app](https://miaona.app) |
| 11 | rancho（牧场物语） | 2021 | ¥68 起 | [mccloud.gay](https://mccloud.gay) |
| 12 | 魔戒 MoJie | 2020-11-13 | ¥1 起 | [mojie.me](https://mojie.me) |
| 13 | 狗狗加速 Doggygo | 2021-05-23 | ¥16.9 起 | [狗狗加速.com](https://狗狗加速.com) |
| 14 | MESL | 2022-07-31 | ¥35 起 | [mesl.cloud](https://mesl.cloud) |
| 15 | EdNovas云 | 2020 | ¥18 起 | [www.ednovas.org](https://www.ednovas.org) |
| 16 | 薯条 CNIX | 2018 | ¥30 起 | [nozomi.wtf](https://nozomi.wtf) |
| 17 | Bitz Net | 2021 | ¥69.99 起 | [www.webitz.net](https://www.webitz.net) |
| 18 | 白月光 | 2021 | ¥99 起 | [www.bygcloud.com](https://www.bygcloud.com) |
| 19 | CitrusLab | 2021 | ¥12.9 起 | [cotota.app](https://cotota.app) |
| 20 | FTQ | 2022-10-03 | ¥29.99 起 | [wwa.ftquser.com](https://wwa.ftquser.com/) |
| 21 | Cherry Link | 2022-04-28 | ¥15 起 | [chyvpn.com](https://chyvpn.com) |
| 22 | Mielink 羊圈 | 2020-03-02 | ¥40.13 起 | [mielink.com](https://mielink.com) |
| 23 | 科技熊 | 2022-08-31 | ¥34.99 起 | [kjx.club](https://kjx.club) |
| 24 | 一枝红杏 | 2015-05-28 | ¥99 起 | [yizhihongxing.com](https://yizhihongxing.com) |
| 25 | 魅影极速 Maying | 2017 | ¥180 起 | [www.maying.co](https://www.maying.co) |
| 26 | AgentNEO | 2018-03-11 | ¥18 起 | [agentneo.tech](https://agentneo.tech) |
| 27 | Nexitally 奶昔 | 2019-03-31 | ¥74.55 起 | [nxonearth.com](https://nxonearth.com) |
| 28 | AmyTelecom按摩院 | 2020-02-01 | ¥57.75 起 | [www.amytele.co](https://www.amytele.co) |
| 29 | FlowerCloud 花云 | 2020-08-30 | ¥39 起 | [flowercloud.net](https://flowercloud.net) |

## 收录规则

- 名单来源：[kanpianer/jk.bxkp.org](https://github.com/kanpianer/jk.bxkp.org) 的 `links-map.json`（`noble` 老站 + `airport` 机场分类），及站长手工收录（论坛多信源核实）。
- 仅收录经多信源核实运营超过 4 年的机场；未达标的在 `data/pending.json`，保留上次核实的运营时间信息，到该机场运营满 4 年之日（`recheckAt`）再复核。
- 改名/换手按新主体计年限（oixCloud 为站长例外，标注前身 DlerCloud）。
- 访问与购买链接走 `https://jiakuan.link/<slug>`；套餐价统一人民币，外币按央行中间价折算并标注。

## 自动化

- GitHub Action 每周拉取 jk 名单同步（`.github/workflows/sync-source.yml`），无新添加/变化则忽略。
- AI 每 4 周核实套餐信息、每 2 天核实最新公告（以公告时间为标记，相同时间不更新；官网无公告的到官方 Telegram 频道/讨论群核实），更新后自动推送。

## 开发

```bash
python3 scripts/validate_data.py          # 校验 data/details.json
python3 scripts/sync_source.py            # 生成 data/sites.json、pending.json 并注入 index.html
python3 scripts/sync_source.py --check    # 校验生成数据一致性
python3 -m unittest discover -s tests     # 测试
```

数据维护只改 `data/details.json`；`data/sites.json`、`data/pending.json` 与 `index.html` 内嵌数据为生成文件，勿手改。`sw.js` 为霞鹜文楷字体持久化缓存。

## 许可

MIT
