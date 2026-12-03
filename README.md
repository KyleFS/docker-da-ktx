# docker-da-ktx

Watches a folder of Dungeon Alchemist batch exports and converts them for Foundry VTT.

- Images are converted to `.ktx2` with `toktx`, after being scaled down to fit `MAX_RESOLUTION` if it's set.
- Each map's floor `.json` files are combined into one multi-level Foundry scene.

Source files are never modified. Output mirrors the input folder structure.

## Usage

```sh
docker run -d \
  -v /path/to/exports:/mnt/input \
  -v /path/to/foundry/assets/maps:/mnt/output \
  -e FOUNDRY_ASSET_DIR=assets/maps \
  ghcr.io/kylefs/docker-da-ktx:latest
```

## Environment

| Variable | Default | Description |
| --- | --- | --- |
| `INPUT_DIR` | `/mnt/input` | Folder to watch |
| `OUTPUT_DIR` | `/mnt/output` | Folder to write to |
| `WORKERS` | `2` | Images converted at once |
| `STABILITY_SECONDS` | `2` | Seconds a file must be unchanged before converting |
| `USE_POLLING` | `false` | Poll instead of using filesystem events |
| `LOG_LEVEL` | `INFO` | Log level |
| `SOURCE_EXTENSIONS` | `png,jpg,jpeg` | Image types to convert |
| `MAX_RESOLUTION` | | Largest width or height of an image in pixels, e.g. `8192`. Larger maps are scaled down evenly to fit, with both sides a multiple of 4 and a whole number of pixels to a grid square, and their scenes' dimensions, grid and coordinates scaled to match. Already converted files aren't redone when it changes |
| `TOKTX_ARGS` | `--encode uastc --uastc_quality 2 --uastc_rdo_l 1.0 --zcmp 19 --genmipmap --target_type RGB` | Options passed to `toktx` |
| `FOUNDRY_ASSET_DIR` | | Path Foundry uses for the output folder, used for level backgrounds |
| `BACKGROUND_COLOR` | | Level background color, e.g. `#000000` |
| `GRID_COLOR` | | Grid color, e.g. `#000000` |
| `GRID_ALPHA` | | Grid alpha, e.g. `0.2` |
| `LEVEL_HEIGHT` | `10` | Height of each level |
| `VARIANT_PATTERN` | `_(Morning\|Noon\|Evening\|Night\|Snow)(_\d+)?$` | Regex for variant `.json` files to skip |
