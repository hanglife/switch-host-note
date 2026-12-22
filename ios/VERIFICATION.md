# 五个场景的安装前验证

2026-12-22 · 规则集 2026.12.22.3 · [安装说明](./README.md) · [基准提交 9567e44](https://github.com/hanglife/switch-host-note/commit/9567e44ce27099cc7656bec7f8b62c4a380a0b19)

**本次只验证规则匹配、策略分配与可独立撤销的范围。** 没有在 iPhone 上加载 VPN 配置、登录服务、播放媒体或测量节点性能。出现 TLS 错误或笔记本无法连接时，实机验收仍不通过，应先停用新增资源。

与上次发布对比，原有 AI 规则缺少 6 个笔记本相关精确主机。其中 `notebook.googleapis.com` 有 Google 官方文档，其余 5 个为社区样本，详见[依据](./README.md#范围与依据)。本次只向已有 AI 列表增加这 6 个精确目标，未改变现有媒体规则、策略或顺序。兼容版改为 114 条，标准版改为 146 条。

新增的 social.list 与 sites.list 分别包含 48、4 条规则。合并后与原 media.list 的规则集合相等。单独使用 ai.list 或同时使用 ai.list 与 social.list 时，两站的 4 条规则均不参与匹配，继续由原配置处理。

## 目标检查

每格数字表示对应列表命中的目标数与检查的目标数。SR 的最终出站由引用 RULE-SET 的策略指定。QX 标准版要求配置中有「美国节点」「媒体手选」，且未强制覆盖策略。

| 场景 | QX | SR | 覆盖与实机验收 |
| --- | --- | --- | --- |
| Google AI | 16/16 | 16/16 | Gemini、AI Studio、Antigravity API、实时连接和笔记本相关主机。实机需发消息、刷新模型列表，分别测试云端任务和远程控制 |
| X | 9/9 | 9/9 | 站点、API、图片、视频、直播。实机需测试未缓存视频起播和拖动 |
| Telegram | 24/24 | 24/24 | 3 个域名与 21 个不同接入地址。实机需测试频道大图、大文件和未缓存视频 |
| Hanime1 | 3/3 | 3/3 | 站点、媒体主机和独立备用主机。实机需分别验证封面与正片 |
| nhentai | 11/11 | 11/11 | 根域与 i、t 系列分片样例。实机需跨页检查缩略图和原图，样例不保证服务器仍在线 |
| **标准版合计** | **63/63** | **63/63** | 仅代表这组检查目标，无法据此推断实际成功率 |

### 上一版 Google 兼容性检查 · 2026.12.22.2

2026.12.22.1 的兼容列表漏掉 3 个有使用记录的主机。两端均已补齐，兼容版由 105 条变为 108 条，兼容合并版由 157 条变为 160 条。标准版保留普通 Google 服务的原分流。新增的可选 [QX 补充](https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/qx/google-shared.list) 和 [SR 补充](https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/sr/google-shared.list) 包含这 3 个主机和原有 17 个共享主机，无需切换媒体策略。20 个主机逐一检查通过，均只匹配精确域名。开启补充时，其他应用访问这些相同主机也会改道。

| 兼容版检查项 | 修改前 | 修改后 |
| --- | --- | --- |
| `content-push.googleapis.com`，上传 | 未命中 | 已命中 |
| `work.fife.usercontent.google.com`，生成图片中转 | 未命中 | 已命中 |
| `contribution.usercontent.google.com`，音视频下载 | 未命中 | 已命中 |

依据包括 [iOS 应用主机资料](https://help.forcepoint.com/fpdsc/mobile-endpoint-agent/ios/online-help/guid-c62f1d81-cbaf-4e0f-ad06-652466fd8677.html)、[附件上传记录](https://github.com/etrnkz/gemini-unofficial-api/blob/main/docs/protocol.md)和[图片中转与媒体下载记录](https://github.com/Mag1cFall/Gemini-Web2API/blob/main/docs/protocol.md)。这些记录没有证明账号地区异常与这三个主机存在因果关系。

## 与其他规则的相互影响

- 对照[全球加速上游](https://github.com/ConnersHua/RuleGo/blob/master/Surge/Ruleset/Proxy.list)的公开文本，52 条媒体规则中有 36 条与其目标范围相同。按顺序匹配的对照实验中，先放新资源时 47 个媒体目标全部命中新资源，反过来有 29 个先命中全球加速。把新资源放在原 Google Voice 之后、Ai-In-One 与全球加速之前。
- 对照 [AdRules 快照](https://github.com/Cats-Team/AdRules/blob/59f082c127d94a7d4fb6413533531b3b04030244/qx.conf) 的 229,771 条后缀规则。X 下有 11 个更具体的子域被拦截。保留广告在前，11 个拦截目标在顺序模拟中仍保持拦截。核心视频及图片样例未被该快照覆盖。嵌入式推文仍可能受原来对 `syndication.twitter.com` 的拦截影响。
- 核对了公开的规则修正、微信、Google Voice、国际媒体、哔哩哔哩、Spotify 和 Apple 域名规则。没有取得手机完整导出配置或旧版 Ai-In-One 的缓存内容。测试未模拟 GeoIP 数据库、ASN、本地 DNS、重写、代理节点失败、App 内代理、QX 内部优化或 SR 编译器。最终命中应以客户端记录为准。
- 对照 [Telegram 官方静态清单](https://core.telegram.org/resources/cidr.txt)、[iOS 生产启动地址](https://github.com/TelegramMessenger/Telegram-iOS/blob/master/submodules/TelegramCore/Sources/Network/Network.swift)和[社区接入点快照](https://ruleset.skk.moe/Internal/mtproto-dc-config.json)。官方 14 个前缀逐条相等，另保留 3 个独立 IPv4 地址。11 个启动地址和 20:44 北京时间快照内的 21 个地址均覆盖，两组有重叠。快照是历史样本，不是实时在线监测。

## 复测方法

在本目录执行以下命令，无需联网或安装额外依赖。

```sh
python3 build.py --check
python3 -W error test_rules.py -v
```

- 9 项离线测试均通过。包括 117 个隔离样例在 18 份列表中的校验、域名边界、地址段、两端一致性、五个场景的目标与策略、资源地址和一键追加参数。不同测试间含有相同目标，不能把数量相加当作独立请求数。
- 在三个临时副本中，分别将一个 Telegram 网段替换为文档示例网段、拼错 Google OAuth 域名、拼错 Gemini 上传域名。每次同时修改生成源和结果，使生成一致性检查通过。新测试分别检出三处错误。上述临时修改未进入发布版本。
- 上游完整列表的对照是本次额外核验。仓库只保留回归所需的目标和地址快照，不会在运行测试时重新下载实时第三方规则。

## 上机后怎样判断

先用同一网络、同一节点和未缓存内容，对比 QX 规则模式与全部代理。观察是否成功、首帧等待、拖动是否恢复、播放时是否频繁缓冲。只有规则模式失败时检查目标是否走错策略或被拦截。若两种 QX 模式都慢，再与 SR 同节点对比协议参数、UDP 支持和重写。只凭域名匹配无法保证实际下载带宽或服务端授权。
