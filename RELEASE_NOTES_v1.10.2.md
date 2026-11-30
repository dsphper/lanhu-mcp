# Lanhu MCP v1.10.2

Bugfix release for design identity and slice counting.

## Design identity

URL `image_id` is the stable board identity. A conflicting `design_name` is ignored (with a warning), not used to pick another board. Duplicate names return `ambiguous` plus candidates (`id` / `index`) instead of silently returning the first match.

## Slice count (#87)

`lanhu_get_design_slices` now defaults to `kind=exported_asset` (designer-marked exports). Sketch `ddsImage` fills are no longer added to `total_slices`. Pass `kind=all` to include fills and render fallbacks. Prefer `lanhu_export_design_assets` for verified downloads.

## Missing schema (#18)

Boards without `json_url` (common for some plugin uploads) return an explicit error instead of `KeyError: 'json_url'`.

## 中文

- 链接里的 `image_id` 优先于名称；同名画板不再静默返回第一个。
- 切图默认只计设计师导出，填充层不再算进数量。
- 没有 `json_url` 时给出明确错误。

请下载 **v1.10.2**：[Releases](https://github.com/dsphper/lanhu-mcp/releases/latest)
