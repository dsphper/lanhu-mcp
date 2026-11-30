# Lanhu MCP v1.10.1

Bugfix release for Docker Playwright and imported-design 418s.

## Docker Playwright (#140)

Playwright's bundled Node needs `libatomic.so.1` before `install --with-deps` can run. The image now `apt-get install libatomic1` first, then installs Chromium with OS deps.

Rebuild the image from this tag. Restarting an old image is not enough.

## HTTP 418 on Sketch / imported projects (#116)

`/api/project/images` (plural) returns HTTP 418 on some non-native Lanhu projects. The single-image API still works.

If the URL contains `image_id` (detailDetach), `lanhu_get_designs` and `lanhu_get_design_slices` now fall back to that single-image API instead of failing the whole call.

Use a design URL with `image_id`, not only the project stage URL, for those projects.

## 中文摘要

- Docker 构建先装 `libatomic1`，再跑 Playwright，修复退出码 127。
- 导入/Sketch 项目列表接口 418 时，带 `image_id` 的链接会改走单图接口拿切图。
- 请下载 **v1.10.1**：[Releases](https://github.com/dsphper/lanhu-mcp/releases/latest)

## Upgrade

Download [v1.10.1](https://github.com/dsphper/lanhu-mcp/releases/tag/v1.10.1). Docker users must rebuild the image.
