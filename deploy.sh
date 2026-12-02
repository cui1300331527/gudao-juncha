#!/usr/bin/env bash
# 一键把当前目录静态页推送到 GitHub 并开启 GitHub Pages。
# 用法：GH_USER=你的用户名 GH_TOKEN=你的PAT ./deploy.sh [仓库名]
# 说明：token 只通过环境变量传入，不会写入 .git/config；推送时用 http.extraheader 临时鉴权。
set -euo pipefail

GH_USER="${GH_USER:?请设置 GH_USER}"
GH_TOKEN="${GH_TOKEN:?请设置 GH_TOKEN}"
REPO="${1:-gudao-juncha}"
API="https://api.github.com"
AUTH_HEADER="Authorization: Bearer ${GH_TOKEN}"

echo "== 1/5 检查仓库 ${GH_USER}/${REPO} 是否存在 =="
if curl -s -o /dev/null -w '%{http_code}' -H "${AUTH_HEADER}" "${API}/repos/${GH_USER}/${REPO}" | grep -q '^200$'; then
  echo "   仓库已存在，直接复用"
else
  echo "   不存在，创建公开仓库"
  curl -sS -X POST -H "${AUTH_HEADER}" -H 'Accept: application/vnd.github+json' \
    "${API}/user/repos" \
    -d "{\"name\":\"${REPO}\",\"description\":\"古道骏茶 · 茶马古道文创 DIY 迷你普洱茶砖\",\"private\":false,\"has_issues\":true,\"has_wiki\":false}" \
    | grep -o '"full_name": *"[^"]*"' || true
fi

echo "== 2/5 初始化本地 git 仓库并提交 =="
git init -b main >/dev/null 2>&1 || true
git add -A
if git rev-parse --verify HEAD >/dev/null 2>&1; then
  git -c user.name="${GH_USER}" -c user.email="${GH_USER}@users.noreply.github.com" commit -m "update site" || true
else
  git -c user.name="${GH_USER}" -c user.email="${GH_USER}@users.noreply.github.com" commit -m "feat: add 古道骏茶 DIY page"
fi

echo "== 3/5 推送到 GitHub =="
git remote remove origin >/dev/null 2>&1 || true
git remote add origin "https://github.com/${GH_USER}/${REPO}.git"
BASIC=$(printf 'x-access-token:%s' "${GH_TOKEN}" | base64 | tr -d '\n')
# 说明：不加 --force，避免误覆盖远程已有历史；若远程有内容再走 fetch+rebase 分支。
git -c http.extraheader="Authorization: Basic ${BASIC}" push -u origin main

echo "== 4/5 开启 GitHub Pages（main 分支根目录）=="
CODE=$(curl -s -o /tmp/pages_resp.json -w '%{http_code}' -X POST -H "${AUTH_HEADER}" -H 'Accept: application/vnd.github+json' \
  "${API}/repos/${GH_USER}/${REPO}/pages" \
  -d '{"source":{"branch":"main","path":"/"}}')
if [ "${CODE}" != "201" ] && [ "${CODE}" != "409" ]; then
  echo "   Pages 创建返回 ${CODE}："; cat /tmp/pages_resp.json; echo
fi
echo "   触发一次构建"
curl -s -o /dev/null -X POST -H "${AUTH_HEADER}" -H 'Accept: application/vnd.github+json' \
  "${API}/repos/${GH_USER}/${REPO}/pages/builds" || true

echo "== 5/5 等待 Pages 上线 =="
URL="https://${GH_USER}.github.io/${REPO}/"
for i in $(seq 1 20); do
  STATUS=$(curl -s -o /dev/null -w '%{http_code}' "${URL}" || true)
  echo "   第 ${i} 次探测：HTTP ${STATUS}"
  [ "${STATUS}" = "200" ] && break
  sleep 6
done

echo
echo "页面地址：${URL}"
echo "（首次部署通常 1~3 分钟生效；若 404 请等一会儿再刷新）"
