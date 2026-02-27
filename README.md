# NJUPT-SAST-Python-WoC-2025

这是 NJUPT SAST 2025 年 Python 方向 WoC 仓库。

点击 [这里](https://njupt-sast.feishu.cn/wiki/GS5Vw6IDNiieVIkcf9MczzHInVf) 查看题目详情和提交要求。

## 分支说明

- `爬虫一号`：原 `dev` 分支（对应 `woc` 方案）。
- `爬虫2号`：当前 `woc2` 方案分支。

`爬虫2号` 相比 `爬虫一号` 的主要差异如下：

1. 豆瓣 Task1 重新实现为移动端 JSON 接口抓取。  
   原因是近期复测时发现旧方案更容易触发风控（大量 403），因此改为 `m.douban.com` 接口并调整请求头、超时与解析逻辑。
2. Task1 保留基线版（`requests`）与优化版（`aiohttp + asyncio`）两条路线，统一输出字段并更新实测结果。
3. Task2 在原有三种实现基础上新增 `scrapy + selenium` 方案，并完善了并发抓取、浏览器等待与数据落盘流程。
4. Task2 四种方案（`requests`、`aiohttp`、`selenium`、`scrapy+selenium`）均可稳定抓取当当榜单目标数据。
5. 报告内容已按当前实现与实测结果重写，明确记录各方案脚本、输出文件和耗时对比。

## 提交指引

首先 fork 本仓库，在分支中进行开发，完成后提交 PR 到本仓库的对应分支即可。

> 由于题目较难，可以开发中途提交 PR，并且可以进行询问，标明“进行中”即可，评审时会酌情考虑。
