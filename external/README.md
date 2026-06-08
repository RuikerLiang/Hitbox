# External Dependencies

本目录只放需要固定版本的外部项目。

## Submodules

| 路径 | 仓库 | 用途 |
| --- | --- | --- |
| `external/flatbox` | https://github.com/jfedor2/flatbox | Flatbox rev5 PCB、3D 外壳、键帽和上游说明。 |

同步命令：

```powershell
git submodule update --init --recursive
```

更新 Flatbox 到上游新版本时，先在临时分支验证 Gerber/STL/README 是否仍是 rev5 目标，再提交 submodule 指针变更。

