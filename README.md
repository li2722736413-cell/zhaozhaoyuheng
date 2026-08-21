# 昭昭予蘅｜私人数字花园

第一阶段个人品牌网站原型。以“私人书房 / 独立文学杂志 / 数字花园”为视觉方向，承载文字、故事、观念、档案与未来书架入口。

## 运行方式

这是纯 HTML/CSS/JavaScript 项目，无需安装依赖。推荐在本目录执行：

```bash
python3 -m http.server 5173
```

然后在浏览器访问 [http://localhost:5173](http://localhost:5173)。也可以直接双击 `index.html` 打开。

## 文件说明

- `index.html`：完整首页原型。
- `pages/`：内容栏目与详情页的结构化入口。
- `writing/`：文章内容库与沉浸式文章详情页。
- `stories/`：小说作品页、创作手记与小说详情页。
- `ideas/`：作者思想笔记与观念地图。
- `archive/`：阅读笔记、灵感、创作与生活观察档案。
- `assets/css/site.css`：全站视觉系统、响应式布局与组件样式。
- `assets/js/site.js`：移动端导航、渐入动画与前端订阅表单反馈。
- `assets/images/`：未来真实摄影、作品封面与插画资源目录。
- `content/`：未来接入 CMS 前的内容规划目录。

## 内容替换

首页使用 CSS 绘制的抽象视觉作为本地占位，未来可直接替换为 `assets/images/` 中的真实图片。订阅表单当前仅展示前端成功反馈，尚未连接邮件服务。

## 免费上线：GitHub Pages

项目已包含自动部署工作流。将此目录推送到 GitHub 的 `main` 分支后：

1. 在仓库 **Settings → Pages** 中，将发布来源选为 **GitHub Actions**。
2. 推送到 `main`，等待 Actions 中的 `Deploy to GitHub Pages` 完成。
3. 在 Pages 设置或 Actions 部署详情中打开生成的网站地址，通常为 `https://<GitHub 用户名>.github.io/<仓库名>/`。

每次更新 Markdown 内容后，先执行 `ruby tools/build.rb`，再提交并推送；工作流也会在云端再次构建。
