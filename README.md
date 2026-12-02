# 古道骏茶 · 茶马古道文创 DIY 迷你普洱茶砖

单文件静态介绍页，部署在 GitHub Pages 上，扫码即可访问。

## 内容

- `index.html` —— 页面本体（自包含，图片以 base64 内联；Tailwind CDN + lucide 图标 CDN）
- `.nojekyll` —— 关闭 Jekyll，保证静态文件原样发布
- `make_qr.py` —— 根据线上地址生成高容错二维码 PNG
- `deploy.sh` —— 以 `GH_USER` / `GH_TOKEN` 环境变量一键建库、推送、开 Pages

## 本地预览

```bash
python3 -m http.server 8080
# 浏览器打开 http://localhost:8080/index.html
```

## 生成二维码

```bash
# 纯二维码 PNG
python3 make_qr.py "https://cui1300331527.github.io/gudao-juncha/"

# 额外输出带中文标题的分享卡片 qr_card.png
python3 make_qr.py "https://cui1300331527.github.io/gudao-juncha/" . --card
```

## 线上地址

https://cui1300331527.github.io/gudao-juncha/

## 重新部署

```bash
GH_USER=<用户名> GH_TOKEN=<PAT> ./deploy.sh gudao-juncha
```
