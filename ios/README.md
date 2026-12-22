# Quantumult X 与 Shadowrocket 分流资源

**2026.12.22.3** · 增加笔记本接口，新增可独立停用的社交、网站两份列表。已有资源的媒体策略未变。详见[测试记录](./VERIFICATION.md)。

只添加分流，保留已有节点订阅、广告规则、重写、DNS 和兜底。不需要安装证书或脚本。两端的规则范围相同，格式不同。

## 出现连接错误时，先恢复原分流

1. 在 QX「分流 → 引用」里取消勾选本目录的所有资源，保留原配置。在原来的规则模式下重连，使用同一网络、同一节点、Safari 无痕窗口复测。只需停用，不必删除策略或证书。
2. 如果两站恢复，先让它们沿用旧配置。需要补笔记本时只添加下表第一行，需要分开调整 X 和 Telegram 的共同出口时再加第二行。第三行留到找到两个站点都可用的具体节点时再试。每次只加一条，保存后重连。不要同时启用标准版、合并版或媒体整包。
3. 如果仍然出现 TLS 协议错误，记录「网络活动」里失败主机的命中规则、实际节点和错误。长按风车临时切到「全部代理」，用同一具体节点复测，测完恢复规则模式。若仍失败，比较 SR 的同一条线路，核对协议和重写记录。不要跳过证书校验。

| 独立订阅 | QX | SR | 验收条件 |
| --- | --- | --- | --- |
| Google AI 兼容版 · 114 条 | [ai.list](https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/qx/ai.list) | [ai.list](https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/sr/ai.list) | 登录、Gemini、笔记本实际走同一节点。包含 20 个其他 Google 服务也会用到的主机 |
| 只接管 X 和 Telegram · 48 条 | [social.list](https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/qx/social.list) | [social.list](https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/sr/social.list) | X、Telegram 的图像和视频可加载 |
| 仅两站及其媒体主机 · 4 条 | [sites.list](https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/qx/sites.list) | [sites.list](https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/sr/sites.list) | 先测两站主页，再测图片和视频。停用此项即可撤销这四条 |

**QX** 在「分流 → 引用」点击链条加号，粘贴单条 QX 地址。关闭解析器和插入资源，开启策略偏好，指定对应的手选组。放在原 Google Voice 之后、原 Ai-In-One 之前。**SR** 以 RULE-SET 引用对应的 SR 地址，分别指定策略，位置见下文。

**手选方法** 在 QX 首页点 Σ+ 建立 Static 组，切到手动引用。在「更多」中点一条具体服务器旁的绿色加号，点右上角勾保存，再在首页展开这个组，选中刚才加入的服务器。不要只把节点加进备选列表。给 AI 和媒体指定不同的组可以独立切换。内置 PROXY 跟随首页选择，DIRECT 直连，REJECT 拒绝请求。选择美国节点等地区组会继续跟随该组的选择。

## 标准版安装 · 已确认线路可用时使用

### Quantumult X · 墨鱼默认配置

1. 确认已存在「美国节点」。在首页展开策略组，点最右侧的 **Σ+**，新建名为 **媒体手选** 的 `Static` 手动选择组。点右上角 `<>` 切到手动引用，选择一条已验证播放流畅的具体线路并保存。确认组内确实选中了有效节点。不要修改原有 PROXY 的选择。墨鱼公开模板中的「美国节点」是自动测速组，若需固定 AI 出口，使用下方分开订阅方案。
2. 用 iPhone [一键追加标准版到 Quantumult X](https://quantumult.app/x/open-app/add-resource?remote-resource=%7B%22filter_remote%22%3A%5B%22https%3A%2F%2Fraw.githubusercontent.com%2Fhanglife%2Fswitch-host-note%2Fmain%2Fios%2Fqx%2Fstandard.list%2C%20tag%3DAI-Media%2C%20update-interval%3D86400%2C%20opt-parser%3Dfalse%2C%20enabled%3Dtrue%22%5D%7D)。这条[官方导入链接](https://github.com/crossutility/Quantumult-X/blob/master/url-scheme.md)仅追加一个分流资源，不会替换整份配置。若浏览器没有唤起 QX，回到「分流 → 引用」，点右上角链条加号，粘贴下方地址。两种方式选一种。
3. 标准版中 **94** 条 Google AI 规则使用「美国节点」，**52** 条媒体规则使用「媒体手选」。关闭 **策略偏好** 以保留两种策略，关闭 **资源解析器** 以免转换原生规则，关闭 **插入资源** 以保留本地优先级。更新周期 24 小时。
4. 长按新条目，拖动右侧手柄，把它放在「Google Voice」之后、「Ai-In-One」之前。保留上方规则修正、广告终结者和微信直连。保持「规则模式」，更新后重新连接，重新打开要测试的 App。

```text
https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/qx/standard.list
```

### Shadowrocket · 标准版

远程托管配置建议先复制一份作为本地配置，在副本中添加规则，避免原订阅下次更新时覆盖修改。保持「全局路由 → 配置」，点「配置 → 当前配置旁的 ⓘ → 规则 → ＋」，类型选 `RULE-SET`，策略选 `PROXY`，粘贴下面的地址。把这条规则放在必要的本地、广告拦截规则之后，常规 Google、代理、GEOIP 和 FINAL 之前。首页选一条两类服务均可用的线路。若 AI 和视频需要不同出口，使用下方的分开订阅方式。

保存后点「使用配置」或「编译配置」。在规则集条目上左滑选「预览」，确认已载入。在「配置 → 测试规则」中分别输入下方样例，检查实际策略。不要用重新下载整份远程配置代替刷新规则集。

```text
https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/sr/standard.list
```

**已经订阅了精简版和媒体列表的用户只需刷新原资源。** 不要与标准版或合并版叠加。若有问题可停用新增资源、重新连接，原有配置继续工作。

## Google 登录和附件补充 · 可选

如果 Google 登录、上传小图、下载生成图片、音视频仍失败，先检查连接记录。若下列主机分到了不同线路，在标准版之后、旧 AI 和通用代理之前加这一条。无需替换标准版，也无需改媒体组。

| 客户端 | 额外 20 个精确主机 | 设置 |
| --- | --- | --- |
| QX | [qx/google-shared.list](https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/qx/google-shared.list) | 内置「美国节点」。关闭策略偏好、解析器、插入资源。若使用自建 AI 组则开启策略偏好并选择该组 |
| SR | [sr/google-shared.list](https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/sr/google-shared.list) | 新增 RULE-SET，指定与 AI 一致的策略 |

补充版包括 `accounts.google.com`、`www.google.com`、`lh3.googleusercontent.com` 等 17 个共用主机和3 个上传与下载主机。分流按主机生效，其他应用访问这些主机时也会改道。停用补充版即可恢复原有路径。标准版默认不覆盖这 20 个主机。若已使用 `ai.list` 或 `all.list`，刷新原资源即可，不要再叠加补充版。

## 其他资源与分开订阅

| 资源 | Quantumult X | Shadowrocket | 用途 |
| --- | --- | --- | --- |
| Google AI 精简版 · 94 条 | [qx/ai-core.list](https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/qx/ai-core.list) | [sr/ai-core.list](https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/sr/ai-core.list) | 单独控制 AI。Gemini、AI Studio、Antigravity、NotebookLM 等，保留 Google 搜索和通用登录的原路径 |
| 媒体 · 52 条 | [qx/media.list](https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/qx/media.list) | [sr/media.list](https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/sr/media.list) | 单独控制媒体。含 Telegram 官方 14 个 IP 段及额外 3 个单独 IP |
| Google AI 兼容版 · 114 条 | [qx/ai.list](https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/qx/ai.list) | [sr/ai.list](https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/sr/ai.list) | 分开订阅时可替换精简版。使用标准版时只需按上文追加补充版 |
| 合并版 · 166 条 | [qx/all.list](https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/qx/all.list) | [sr/all.list](https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/sr/all.list) | 兼容版与媒体合并。不要再加上面三条 |
| 其他视频 CDN · 3 条 | [qx/extra-cdn.list](https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/qx/extra-cdn.list) | [sr/extra-cdn.list](https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/sr/extra-cdn.list) | 默认不用。仅在记录显示相应请求走错策略时启用，策略同媒体 |

### QX 分开订阅 · 与标准版二选一

1. 保持「规则模式」。在「分流 → 引用」点右上角链条加号。分别添加精简版和媒体这两个链接，每次只填一个链接。
2. 两条都关闭「资源解析器」和「插入资源」，开启「策略偏好」，更新间隔可选 24 小时。AI 选稳定的美国线路，媒体用已验证流畅的具体节点。单独的列表内置策略均为 `proxy`，没有指定策略偏好时会共用内置 PROXY 的选中节点。
3. 长按条目，拖动右侧排序手柄。墨鱼配置下，推荐顺序为 **规则修正 → 广告终结者 → 微信直连 → Google Voice → 新 AI → 新媒体 → 原 Ai-In-One → 其余原有资源**。原先的 AI 资源继续处理其他服务。不要把新媒体移到广告规则上方。
4. 更新两条资源，核对规则数。断开并重连一次隧道，完全退出再打开目标应用，让长连接重新选路。

#### 给两类流量分别锁定具体节点

已有合适的手选策略组可以直接复用。要独立选节点，在策略中添加两个「手动选择 / Static」组，节点筛选填 `.+`，各选一个节点，再将两条资源的策略偏好分别指定到对应的组。若使用配置编辑器，可将下面两行加进**现有**的 `[policy]` 段，不要重复段名。

```ini
static=AI手选, server-tag-regex=.+
static=媒体手选, server-tag-regex=.+
```

先用原来的「美国节点」和内置「PROXY」试用也可以，但自动测速组会切换节点，改变 PROXY 也会影响其他引用它的流量。**策略名相同不代表选中的线路相同**。测速延迟最低的节点未必有足够的视频吞吐量。

下面是上述两组已建立后的文本导入示例，放到现有 `[filter_remote]` 中对应位置。通过界面添加过就不要重复粘贴。

```ini
https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/qx/ai-core.list, tag=Google AI, force-policy=AI手选, update-interval=86400, opt-parser=false, enabled=true
https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/qx/media.list, tag=媒体, force-policy=媒体手选, update-interval=86400, opt-parser=false, enabled=true
```

**兼容合并版（all.list，166 条）**也可单独使用。它和标准版的策略不同。需要已经存在名为「美国节点」的策略组，AI 走该组，媒体走内置 PROXY。关闭「策略偏好」「资源解析器」「插入资源」，否则可能把两类流量强制改到同一组。

### SR 分开订阅 · 与标准版二选一

首页「全局路由」设为「配置」。在「配置 → 当前配置旁的 ⓘ → 规则 → ＋」选择 `RULE-SET`，每条只粘贴 SR 列的链接，分别绑定可用节点或策略组。放在需要保留的局域网和精确广告规则之后、通用 AI、Google、代理、GEOIP 和 FINAL 之前。已有高优先级模块或预匹配拦截时，需查看实际记录。

在文本编辑器中可按下面示例加入现有 `[Rule]`，以下两行都使用首页选中的代理。若需要不同线路，在规则界面分别改选。若同一节点可以兼顾两者，也可只订阅 SR 合并版，策略选 PROXY。

```ini
RULE-SET,https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/sr/ai-core.list,PROXY
RULE-SET,https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/sr/media.list,PROXY
```

## 如何判断是否生效

打开 QX「网络活动」或 SR 的连接记录，点进有实际流量的请求，核对**目标、命中规则、最终节点**。别只看首页或消息列表。下表是检查样例，不要求每次都出现所有域名。

| 功能 | 复测动作 | 重点查看 |
| --- | --- | --- |
| Gemini、AI Studio | 手机发起新对话，网页刷新模型列表 | `webchannel-robinfrontend-pa.googleapis.com`、`geminiweb-pa.clients6.google.com`、`alkalimakersuite-pa.clients6.google.com` |
| Gemini 笔记本 | 在 App 与网页版用同一账号打开同一笔记本，核对 Gemini Notebook 关联状态 | `notebook.googleapis.com`、`notebooklm-pa.googleapis.com` 及实际日志里的请求 |
| Antigravity | 登录、加载模型、建立远程会话 | `daily-cloudcode-pa.googleapis.com`、`aicode.googleapis.com`、`aicode-webchannel.googleapis.com`、`jetski-webchannel.googleapis.com`。配对电脑自身的连接需在电脑上另行核对 |
| X | 打开未缓存的视频，拖动到中间，查看图片 | `video.twimg.com`、`pbs.twimg.com` |
| Telegram | 打开未缓存的视频或大图 | 原生客户端常直接连接数据中心 IP，本次快照中带媒体标记的示例有 `149.154.167.151`、`149.154.167.43`、`2001:67c:4e8:f002::b`，不要求固定出现 |
| Hanime1 | 检查封面、播放及拖动进度 | `hanime1.me`、`vdownload.hembed.com`、`1497203185.rsc.cdn77.org` |
| nhentai | 检查不同页的缩略图和原图 | `i2.nhentai.net`、`t1.nhentai.net` 等分片子域 |
| Google 兼容补充 | 上传小图、下载生成的原图和音视频 | `content-push.googleapis.com`、`push.clients6.google.com`、`work.fife.usercontent.google.com`、`contribution.usercontent.google.com` |

- **仍走旧规则或 DIRECT**。先核对远程资源更新结果和顺序，再查本地规则。QX 开启「分流匹配优化」时，精确主机规则可能先于后缀命中。优先针对已确认的主机新增精确规则，不要先全局改匹配设置。
- **Telegram 直接连 IP**。墨鱼 V274 模板的本地规则包含 `geoip, cn, direct`。仅当记录明确显示目标误走本地直连时，才针对该目标建立本地精确例外。模板的 `no-ipv6` 会让 AAAA 查询失败。列表里的 IPv6 规则只管已经出现的 IPv6 目标，不会改变 DNS 设置。
- **只有反重力 iOS 远程控制一直显示 Connecting**。若同一手机同一网络能用 Safari 访问 `antigravity.google.com`，先用网页版。已有[远程控制连接超时记录](https://github.com/google-antigravity/antigravity-cli/issues/2772)，不要据此默认关闭 UDP。
- **出现 REJECT**。只检查失败的必要请求。广告、统计请求被拦截本身不代表播放故障。不要关闭整个广告库或给共享 CDN 整段放行。重写、DNS 屏蔽和 Safari 内容拦截也可能独立生效。
- **已经走预期节点仍慢**。同一网络下，先让 QX 的 PROXY 选中同一节点，长按风车临时切「全部代理」，用另一段未缓存媒体再试，测后切回「规则模式」。仅全部代理快时检查其他连接和漏掉的主机。两种模式都慢而 SR 同节点快时，核对同一服务器的协议、传输参数、UDP 支持及重写。一次只改一项。不默认关闭 IPv6、UDP 或 QUIC。
- **回退**。停用新增资源，恢复曾改过的选中节点和模式，重新连接。若额外创建了手选组，可在解除引用后删除。原分流和订阅无需重新导入。

## 范围与依据

- [Google Notebook API](https://developers.google.com/notebook/reference/rest) 已公开 `notebook.googleapis.com`。另按 [pereval](https://github.com/amak-tech/pereval/blob/HEAD/services.yaml)、[GeoHideDNS](https://github.com/Internet-Helper/GeoHideDNS/blob/HEAD/lists/domains-google.txt)、[martincz](https://github.com/martincz/clash-configuration-generator/blob/HEAD/rules/martincz/AI/AI.yaml) 和 [splify2](https://github.com/splify2/splify2-lists/blob/HEAD/lists/google_ai.lst) 的社区记录补充 5 个精确主机。无法由此推断每个版本的 iOS 应用都会访问这些主机。另见 [Gemini 笔记本关联说明](https://support.google.com/gemini/answer/16972047?hl=zh-Hans&co=GENIE.Platform%3DiOS)。

- Google 附件主机参考 [Forcepoint 的 iOS Gemini 主机记录](https://help.forcepoint.com/fpdsc/mobile-endpoint-agent/ios/online-help/guid-c62f1d81-cbaf-4e0f-ad06-652466fd8677.html)、[上传与媒体下载记录](https://github.com/etrnkz/gemini-unofficial-api/blob/main/docs/protocol.md)及[Pro 图片下载链](https://github.com/Mag1cFall/Gemini-Web2API/blob/main/docs/protocol.md)。这说明它们参与文件传输，无法单凭域名断定地区提示的原因。
- [Telegram 社区接入点快照](https://ruleset.skk.moe/Internal/mtproto-dc-config.json)与[生成程序](https://github.com/SukkaW/Surge/blob/master/Build/build-telegram.ts)。2026-12-22 20:44（北京时间）的样本包含 21 个不同地址，其中 3 个不在官方静态网段内。仅追加 `95.161.76.100/32`、`95.161.76.101/32`、`194.221.250.50/32`。样本会更新，不能保证以后所有地址都不变。三者只作为补充接入点，未证明为视频专用线路。
- [Google 官方网络端点](https://antigravity.google/docs/business/networking/)、[Gemini 防火墙说明](https://knowledge.workspace.google.com/admin/generative-ai/gemini-app/gemini-app-firewall-settings?hl=zh-cn)、[Antigravity 移动端发布](https://antigravity.google/blog/antigravity-mobile/)。兼容版增加 20 个精确共享主机，包括 Google 搜索、登录、API、图片和静态资源，同一主机上其他应用的请求也会改道。精简版不包括这 20 个主机。两者均不接管整个 Google、YouTube 或 Google Cloud Storage，也不覆盖所有企业区域端点。
- [Gemini iOS 案例](https://github.com/MetaCubeX/meta-rules-dat/issues/170)、[AI Studio 接口案例](https://blog.lsai.uk/posts/google-ai-studio-region-clients6/)、[远程会话记录](https://github.com/google-antigravity/antigravity-cli/issues/1134)、[12 月 21 日 SR 社区更新](https://github.com/weirdowaoo/QuantumultX/commit/e3893bf7f35b12689b737ca89ada5f24b901b781)、[QX 社区更新](https://github.com/Loner1024/QxRewrite/commit/d151e53d7b3087abbf26fcddea1ecad152d8bdb1)、[12 月 22 日认证规则](https://github.com/Anc9/ios-clash-rules/commit/e73c41d0839db9149972f2ab14f0dcb221cb1020)。社区提交可用于发现漏项，无法证明服务端统一变更或账号权限故障。
- [Telegram 官方 IP](https://core.telegram.org/resources/cidr.txt)、[数据中心文档](https://core.telegram.org/api/datacenter)、[v2fly 域名数据](https://github.com/v2fly/domain-list-community/tree/master/data)、[墨鱼模板](https://ddgksf2013.top/Profile/QuantumultX.conf)、[全球加速上游](https://github.com/ConnersHua/RuleGo/blob/master/Surge/Ruleset/Proxy.list)、[广告列表快照](https://github.com/Cats-Team/AdRules/blob/59f082c127d94a7d4fb6413533531b3b04030244/qx.conf)。全球加速已含 X 和 Telegram 的主要规则，单独选择出口是新增资源的主要作用。
- 站点媒体参考开源客户端的[主机常量](https://github.com/misaka10032w/Han1meViewer/blob/main/app/src/main/java/com/yenaly/han1meviewer/constant/Constants.kt)、[网络配置](https://github.com/1wc10086/Han1mePlus/blob/main/lib/src/core/network/network_policy.dart)、[iOS 客户端媒体地址测试](https://github.com/pgs666/Han1meViewer-iOS/commit/7904156fd0265eb2a211c1f8923d2828db0f1e48)和[图片分片记录](https://github.com/mikf/gallery-dl/issues/6620)。仅匹配实际发起的请求，不会切换站点或替换视频源。只有[社区列表](https://gist.github.com/iOSleep/a0edef9a791845b1bd1a3df237b9753a)提及的三个共享后缀放在可选列表中，分别是 `sb-cd.com`、`sacdnssedge.com`、`growcdnssedge.com`。
- [QX 官方示例](https://github.com/crossutility/Quantumult-X/blob/master/sample.conf)、[QX 分流说明](https://doc.repcz.link/quantumultx/filter/)、[SR 社区手册](https://github.com/bmyz/shadowrocket)、[SR 双栈规则样例](https://github.com/blackmatrix7/ios_rule_script/blob/master/rule/Shadowrocket/Telegram/Telegram.list)。SR 外部列表不含策略列，两种 IP 均用 `IP-CIDR` 加 `no-resolve`。QX 使用 `ip-cidr` 与 `ip6-cidr` 并带策略列。

## 维护

在本目录运行 `python3 build.py` 生成列表，`python3 build.py --check` 核对生成结果，`python3 test_rules.py` 离线测试格式、范围、边界和双端一致性。iOS 只需引用列表。订阅刷新会获取仓库当前版本，上游规则不会自动合入。测试不测真实线路速度，也不替代手机导入验证。
