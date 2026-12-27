# 外国建筑史 2 · 复习网站（部署包）

纯静态网站，**不需要 Node、PHP、数据库，也没有任何外部 CDN/字体依赖**。解压后即可离线使用，也可以把整个文件夹原样上传到任意静态托管。

- 站点入口：`index.html`
- 全部资源（图片 / CSS / JS / PDF）都在本文件夹内，保持目录结构即可
- 建筑名直达详解：`外建史2_两天冲刺复习.html` 与 `外建史2_按题型复习清单.html` 正文、卡片、表格里的**建筑名称带虚线下划线**，点击即跳到 `PPT逐页双语讲解/` 对应讲次的对应页（`#p页码`，落地页有红色高亮）

---

## 一、换电脑后怎么用（三种方式，任选其一）

### 方式 A：直接打开（最快，无需任何环境）

解压后双击根目录的 **`index.html`**，用 Chrome / Edge / Safari 打开即可。

- 所有页面、题库、1767 页 PPT 配图都在本地，断网也能用
- 答题记录存在浏览器 `localStorage`（按域名隔离）
- 小提示：用 `file://` 直接打开时个别浏览器对本地 PDF 预览较保守，点 PDF 若只是下载而不预览，改用方式 B 即可

### 方式 B：本地起一个静态服务器（推荐）

**Windows**：双击 `start-windows.bat`（需要已装 Python；没有则退回方式 A）
**macOS**：双击 `start-mac.command`（首次可能需在「系统设置 → 隐私与安全性」里允许）
**任何系统（命令行）**：

```bash
cd 外建史2_复习网站
python3 -m http.server 8000
# 然后浏览器打开 http://localhost:8000/
```

停止服务：终端按 `Ctrl + C`。

### 方式 C：部署到服务器 / 静态托管

整个文件夹就是站点根目录，入口 `index.html`，**不要只传 HTML 而漏掉 `assets/`、`mock_assets/`、`PPT逐页双语讲解/assets/`**。

**Nginx**（放到 `/var/www/review/`）：

```nginx
server {
    listen 80;
    server_name your.domain.com;
    root /var/www/review;
    index index.html;
    charset utf-8;

    # 静态资源长缓存（可选）
    location ~* \.(jpg|jpeg|png|svg|css|js|pdf)$ {
        expires 30d;
        add_header Cache-Control "public";
    }
}
```

**对象存储静态网站**（腾讯云 COS / 阿里云 OSS）：新建存储桶 → 开启「静态网站」→ 默认首页填 `index.html` → 把本文件夹内所有内容上传到桶根目录。

**GitHub Pages / Vercel / Netlify**：把本文件夹作为仓库根目录推送（或直接拖拽上传），无需构建命令，发布目录填 `.` 或 `/`。

> 说明：文件名和目录名含中文（UTF-8），主流的 Nginx、COS/OSS、GitHub Pages、Vercel、Netlify 都能正常处理。若部署到老旧 Windows IIS 且出现 404，请开启 URL 编码 / 将站点目录名改为英文后再试。

---

## 二、包里有什么

```
外建史2_复习网站/
├── index.html                      ← 站点首页（门户导航，部署入口）
├── favicon.svg
├── 水印预览.html                   「庞然大物」水印规范与预览（可现场调参、下载 PNG）
├── README.md                       ← 本文件
├── start-windows.bat / start-mac.command
│
├── 外建史2_互动题库.html           182 题互动题库（图片已内嵌，单文件可独立打开；已按上学期原卷与官方答案校准 Q1–Q10；答错时除正确答案解析外，另给出「你的选项为什么错」＋其余错误选项的逐条中英解析；Q8–Q9 含 12 道识图选择版 + 12 道五栏填空版 + 原卷 Q8/Q9 三道栏真题）
├── 外建史2_两天冲刺复习.html        两天冲刺复习手册（网页版，含页内搜索：按 / 或点右下角「搜索」）
├── 外建史2_按题型复习清单.html      按原卷 Q1–Q10 题型重排的清单
├── 外建史2_模拟试卷三套.html        三套模拟卷（空白卷 + 答案卷共 6 份）
├── 外建史2_题库.json               182 题结构化题库（含选项逐条解析 optEx、识图填空 blanks 与答案别名，可导入 Anki / 二次加工）
│
├── assets/                        冲刺手册与题型清单用的 72 张配图 + 水印文件 watermark-*
├── tools/build_watermark.py       水印矢量稿生成脚本（换字 / 换字体 / 换印色后重跑）
├── mock_assets/                   模拟卷与首页用的 27 张干净配图
│
├── PPT逐页双语讲解/               20 讲 · 1767 页逐页双语讲解
│   ├── index.html                 逐页讲解总目录
│   ├── 01_导论_什么是建筑的现代性.html … 19_战后勒柯布西耶.html
│   ├── 识图专项.html               133 例平 / 立 / 剖面识图自测（按 12 讲分组）
│   └── assets/                    lesson.css / lesson.js / pages（各讲页面图）
│
└── PDF打印版/
    ├── 外建史2_两天冲刺复习.pdf          37 页
    ├── 外建史2_按题型复习清单.pdf        11 页
    ├── 外建史2_模拟试卷_空白卷.pdf       12 页（A p1–4 / B p5–8 / C p9–12）
    └── 外建史2_模拟试卷_答案卷.pdf       15 页（A p1–5 / B p6–10 / C p11–15）
```

---

## 三、水印：庞然大物

全站 27 个页面都挂了一层「庞然大物」平铺水印（默认 9% 朱砂、−24° 倾角、420px 一砖），首页与预览页的页脚另盖一枚 2×2 朱文方印。字形已转曲，不依赖访客本机字体；纯 CSS 实现，离线与 `file://` 直接打开同样生效，打印时自动再淡三成。

- 规范与预览：打开 `水印预览.html`，可拖动滑杆现场调浓度 / 倾角 / 砖宽，并下载透明底 PNG
- 样式入口：每页 `<head>` 里的 `<link rel="stylesheet" href="assets/watermark.css">`（PPT 子目录页面为 `../assets/watermark.css`）
- 改全站：改 `assets/watermark.css` 里 `:root` 的变量即可

| 变量 / 开关 | 默认 | 作用 |
|---|---|---|
| `--prdw-opacity` | `.09` | 平铺层浓度，建议 0.07–0.11，超过 0.14 开始压正文 |
| `--prdw-angle` | `-24deg` | 平铺倾角，`0` 为水平 |
| `--prdw-tile` | `420px` | 单块砖宽度（≤720px 小屏自动降到 300px） |
| `--prdw-seal-size` | `54px` | `.prdw-seal` 印章边长 |
| `--prdw-lockup-w` | `320px` | `.prdw-lockup` 横版标版宽度 |
| `data-prdw="off"` | — | 加在某一页 `<html>` 上关闭该页平铺水印 |

- 单页关闭：给该页 `<html>` 加 `data-prdw="off"`，或删掉那一行 `<link>`
- 盖印章：`<i class="prdw-seal" style="--prdw-seal-size:42px"></i>`　放标版：`<span class="prdw-lockup" style="--prdw-lockup-w:360px"></span>`
- 文件：`assets/watermark-tile.svg / .png`（平铺砖）、`watermark-seal.svg / .png`（印章 800×800）、`watermark-lockup.svg / .png`（标版 1240×328），PNG 均为透明底
- 想换字 / 换字体 / 换印色：改 `tools/build_watermark.py` 顶部常量后重跑 `python tools/build_watermark.py`（并重新导出 PNG）

---

## 四、常见问题


| 问题 | 说明 |
|---|---|
| 打开首页后图片不显示 | 说明只拷贝了 HTML，漏了 `assets/`、`mock_assets/`、`PPT逐页双语讲解/assets/`；请整文件夹一起拷贝 |
| 题库答题记录丢了 / 想清空 | 记录存在当前浏览器的 `localStorage`（键 `wjjs2_quiz_v1`），换浏览器或清缓存会重置；题库页右下角有「清空记录」 |
| 换了主机名后记录不见了 | 正常现象：`localStorage` 按「协议+域名+端口」隔离，`file://`、`localhost:8000` 与线上域名各自独立 |
| 手机能用吗 | 能。页面已适配手机宽度，可把整个文件夹放到手机本地或部署到公网后用手机浏览器访问 |
| 文件有点大 | 主要是 `PPT逐页双语讲解/assets/pages` 里的 1767 张课件原页图（约 147 MB），用于点击放大看平面图，不建议删减 |
| 能打印吗 | 四份 PDF 就是 A4 打印版；网页版也可以用浏览器「打印 / 另存为 PDF」 |
| 水印能改或关掉吗 | 能。改 `assets/watermark.css` 的变量即可影响全站；单页关闭给 `<html>` 加 `data-prdw="off"` 或删掉那行 `<link>`；详见第三节与 `水印预览.html` |
