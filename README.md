# 糖心官网艺人信息爬虫

爬取 [tangxinweb.com/artists](https://tangxinweb.com/artists) 所有艺人介绍，输出为 Excel 文件。

## 环境要求

- Python 3.8+
- 虚拟环境依赖见 `requirements.txt`
- Playwright 需要额外安装浏览器内核

## 快速开始

**1. 创建并激活虚拟环境**

```bash
python -m venv venv
# Windows
venv\Scripts\activate
```

**2. 安装依赖**

```bash
pip install -r requirements.txt
```

**3. 安装 Playwright 浏览器**

```bash
playwright install chromium
```

**4. 运行爬虫**

```bash
python scraper.py
```

运行完成后，当前目录会生成 `artists.xlsx`。

## 输出字段

| 字段 | 说明 |
|------|------|
| 姓名 | 艺人名称 |
| 简介 | 个人介绍文字 |
| 身高 | 身高数据 |
| 三围 | 三围数据 |
| 粉丝数 | 糖心平台粉丝数 |
| 作品数 | 发布作品数量 |
| 全球粉丝 | 全平台粉丝总数 |
| 合作品牌 | 合作品牌信息 |
| 链接 | 艺人详情页 URL |

## 说明

- 使用 Playwright 驱动 Chromium 渲染 JS 动态页面
- 列表页自动滚动加载全部艺人
- 每个详情页请求间隔 0.5 秒，避免频繁请求
