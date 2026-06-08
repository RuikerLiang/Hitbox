# Submodule Strategy

结论：**只把直接参与制作且需要固定版本的外部源码/硬件文件作为 submodule**。其余组件优先用 release 下载脚本、文档链接或本仓库内的 manifest 记录。

## 本项目采用

| 组件 | 当前处理方式 | 原因 |
| --- | --- | --- |
| `jfedor2/flatbox` | submodule: `external/flatbox` | rev5 PCB Gerber、STL、键帽、说明都是直接制作输入，需要固定 commit。 |
| GP2040-CE | release 下载脚本 | 当前只刷官方 UF2，不编译源码；下载发布产物更轻、更少维护。 |
| OpenStickCommunity/Hardware | 暂不加入 | 只是备选路线参考，仓库范围较大；等切换 passthrough/Open_Core0/大按钮方案时再固定具体依赖。 |
| 供应商网页、文档 | 记录链接 | BOM 采购信息会变，放链接和本地备注比 vendoring 更合适。 |

## 什么时候应该用 submodule

- 外部仓库里的文件会直接被下单、打印、加工或编译。
- 需要可复现地固定到某个 commit。
- 你愿意接受 clone 后需要 `git submodule update --init --recursive` 的额外步骤。
- 外部项目本身会继续更新，而本项目不希望每次自动跟着变化。

## 什么时候不应该用 submodule

- 只需要下载 release artifact，例如 `.uf2` 固件。
- 只是阅读文档或比较方案。
- 只需要一个小文件，但上游仓库很大。
- 未来会大量修改这份外部代码，且希望它自然融入主仓库历史。这时更适合 fork 或 git subtree。

## 可替代方法

| 方法 | 适合场景 | 代价 |
| --- | --- | --- |
| Release 下载脚本 | 固件、预编译二进制、一次性 zip | 依赖网络和上游 release 命名。 |
| Git subtree | 想把外部项目变成本仓库普通文件 | 仓库变大，更新上游需要额外命令。 |
| Fork | 要长期改外部项目 | 需要维护 fork 和上游同步。 |
| Vendor copy | 上游不稳定或文件很小 | 容易忘记来源和许可证。 |
| Manifest-only | 只是记录采购/参考链接 | 不能离线复现外部文件。 |

## 当前 submodule 版本

Flatbox submodule 当前固定在：

```text
external/flatbox @ afed5d4e3e4645bebb0ac3e7b8891fd3f8ea8fd8
```

