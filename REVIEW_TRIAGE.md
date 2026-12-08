# v0.2.1 竞赛加固复核

基准为 v0.2.0 `fc4dd2bf15dbbe3122d43b9efeddabdf84b15229`。原始材料为 Gemini 的 `MindDebugger-review/code_review_report.md`，SHA-256 为 `0e9a764a9e3375fc2de4d14df7b17e67b1351d78a765f0bdacd0e22979399bda`。下列结果均指修复前行为。源码位置以该提交为准。

API 复现使用进程内 FastAPI TestClient、一次性 SQLite、Mock Provider 及题库 stdout 夹具。AL01 的有效 Python 程序另用真实 CPython 执行。浏览器复现将该提交的 TSX 转译后在 Edge Chromium 158 的全新上下文运行，拦截所有请求。数据复核逐行读取已提交的 27,500 条记录。Windows 复核环境为 Python 3.12.14、SQLite 3.53.1、FastAPI 0.162.5、Pydantic 2.14.2。独立运行了六个 SQLite 账本测试和三个核心确定性测试，九个通过。PostgreSQL 用例因缺少专用测试实例跳过。

### F-01 · 模型求值导致整个建会话请求失败

- **判定和证据**　确认。`backend/engine.py:28` 先取 worker stdout，再对所有模型调用 `predict`。`backend/provider.py:216` 的候选异常处理遗漏 `AttributeError`。`backend/api.py:133` 的建会话回退也接不住它。
- **最小复现**　以 seed 1 构造 `v2/assignment_aliasing/nested/alias/rebind_b/inner_a/a`。CPython 输出 `[[1, 2]]`，AL01 的联动重绑定使第一个元素成为整数，`predict` 抛出 `AttributeError`。用 Mock 返回此提案，`POST /api/session` 得到 500，记录到 `understand` 和 `compose_v2` 两次调用。真实费用未测。
- **处置和风险**　Phase 1 与 F-09 合修，先校验作用域内所有模型的操作前置条件，逐候选拒绝并继续。测试坏候选夹在好候选之间及全批拒绝后使用固定题库。基础题库或系统隔离本身故障时仍须失败关闭。

### F-02 · 匿名访客公平性与付费前准入

- **判定和证据**　确认。`backend/api.py:71,93,133` 允许空白描述，`STARTS` 按进程共享，容量检查排在解释和生成之后。`backend/public_budget.py:120` 已按会话和全站速率检查、按余额和累计预留封顶，缺少跨会话的访客维度。
- **最小复现**　空白输入触达 Mock 解释器。临时库预置 500 条未过期记录，再发一条有效申请，返回 429，两个 Provider mock 各被调用一次。一次通过媒体类型检查但字段无效的申请留下一个全局计数。未对公网发流量，报告给出的耗尽时间依赖请求尺寸及剩余额度。
- **处置和风险**　Phase 1 在付费前校验并原子占位，失败释放。限制访客和网络桶，保留全局兜底；只使用服务端可验证的标识，可信代理边界以部署为准。独立测试共享 NAT 的多访客、轮换会话和并发最后一个名额。资金、token、请求数、停止状态和旧历史都须延续。

### F-03 · Pages 唤醒与进行中会话的 429

- **判定和证据**　确认客户端行为。`frontend/src/main.tsx:204,275,438` 只探测一次，超时 4 秒，入口取决于三个健康标志。公共宿主的操作遇 429 会移除浏览器令牌，并跳转离线页。服务器端没有因此执行 DELETE。
- **最小复现**　Chromium 挂起健康响应并推进时钟 60 秒，观察到 1 次 GET、0 个 Live 链接，离线启动按钮可用；就绪夹具显示链接。已有会话的操作返回 429 后发生离线跳转，返回原站验证令牌已丢失。`tests/browser_fallback.py` 原有断言要求休眠时隐藏入口。
- **处置和风险**　Phase 1 常驻经校验的 HTTPS 手动入口，显示探测状态、有界重试，离线入口立即可用。429 保留当前工作区，不自动重放写请求。真实休眠唤醒仍需单独验收，旧记录是同提交手动重启。平台说明休眠作用于整个服务，唤醒约一分钟。[Render Free](https://render.com/docs/free#spinning-down-on-idle)

### F-04 · SQLite 读取争写锁

- **判定和证据**　确认。`backend/api.py:56,119,193` 在所有连接上执行过期 DELETE。`health` 与 `action` 可在事务期间运行 `admit`。原实现的写事务也保护了 revision 的读、比较、更新。
- **最小复现**　在临时库停止一个 guided 会话。线程 A 发起 restart，在 seed 2 的首次 admission 用事件屏障暂停；线程 B 读取同一会话。B 等待约 5.7 秒后抛 `sqlite3.OperationalError: database is locked`。释放屏障后 A 返回 200、revision 为 2。此实验控制了持锁时间，未测定 Render 故障频率。
- **处置和风险**　Phase 1 把初始化和清理移出读取路径，查询自行排除过期项。事务外计算，短事务内按旧版本条件提交。覆盖两个标签页同 revision 只有一次成功，以及删除、过期与迟到写回。

### F-05 · 硬消除基线漏问确认题

- **判定和证据**　确认评测缺陷。`benchmarks/run.py` 的 `play` 将唯一幸存者置为点质量，`backend/engine.py:101,118` 滤掉零增益题，又要求至少两个有效回答。仅消融分支有这个冲突。
- **最小复现**　`play('assignment_aliasing','AS02',0,144911,'elimination')` 第一题 `slice_chain` 后以 `INSUFFICIENT_EVIDENCE` 终止；MU01 同样只问一题。原始零噪声记录中 AS01、AS02、AL02、AL03、MU01、MU02 各 100/100 在一题后弃权。含两组 H00 在内，总计 400/1000 判对。
- **处置和风险**　Phase 2 仅在硬消除尚缺证据时从未问且能检验幸存者的题中确定性选择；坚持同一回答生成器、最少证据和八问上限。存档旧数据，逐记录比对另外四个策略，重跑聚合及有关文档。

### F-06 · 修复解释与实际见证不符

- **判定和证据**　确认额外解释错配。`backend/program.py` 的 `RULES` 已有八条按模型纠正原则，`session.view` 会展示；`backend/provider.py:44,281` 的三类强调语句和问题却可任意组合。历史 `composition-live.json` 中 MU01 忽略 `append` 返回 `None`，AS02 见证中的别名和外层共享被泛化为赋值语句。
- **最小复现**　对 MU01 的 `append_state` 和 AS02 的 `chain` 用 mock 选择合法枚举 `shallow_copy`，两份界面数据都出现了切片说明，见证均无切片。历史上三次调用中的一次用于解释，不能据此推算三分之一的实际费用。
- **处置和风险**　Phase 2 以模型对应原则和已观察的预测、实际输出为依据生成说明；无学习者观测时不归因。保持每份历史实录原貌，测试全部八模型和回退，不增加调用。

### F-07 · 识别范围之前计算题库

- **判定和证据**　确认。`backend/api.py:133` 先创建 assignment 会话。`backend/session.py:60` 遍历题库。`clarify`、`unsupported` 共用一条未提及变更操作的提示。
- **最小复现**　清空 admission 缓存，替换 worker 为计数夹具。返回 clarify/unsupported 时，各在识别前访问 10 个题；返回 list_mutation 时累计 16 个。热缓存不会为每次访问启动进程。原报告的额外秒数没有在目标主机独立测量。
- **处置和风险**　Phase 3 先建立轻量调用上下文，识别成功后只初始化目标题库，明确可支持的操作。保留同一个会话 ID、收据和失败清理。

### F-08 · 并发推进时丢失解释收据

- **判定和证据**　确认收据丢失。`backend/api.py:193` 在提交诊断后锁外解释；发现 revision 已变化便丢弃整个旧对象。该比较已经避免旧解释覆盖新状态。
- **最小复现**　让 AL01 的第二个回答进入 REPAIRING，暂停 mock explain。另一请求读取 revision 2 并 stop 成功。恢复 explain 后，最终状态为 COMPLETED / 3；mock 成功一次，`ai` 中只有 understand 和 compose_v2。
- **处置和风险**　Phase 3 将已发生的调用收据按唯一标识幂等保留。任何异步解释正文必须匹配当前尝试、见证及状态。若 F-06 去掉锁外调用，验证竞态消失以及其余已产生收据可见；删除后不得复活会话。

### F-09 · DSL 缺少逐步结构验证

- **判定和证据**　确认。`backend/program.py:124,164` 验证闭合词汇、作用域和绑定，但不跟踪首元素形状。`backend/engine.py:28` 把 worker 的非零退出统一归为执行器不可用。
- **最小复现**　`flat/alias/inner_b` 和 `nested/alias/rebind_a/inner_a` 都通过语法，H00 求值失败。枚举两域、全部一或两步变更及读取方式，seed 1 共 4,656 个通过 v0.2.0 语法的 family；688 个在 H00 失败，另有 8 个只在 AL01 失败，8 个只在 AS01/AS02 失败。举例，`flat/alias/replace_a/inner_a` 对全部赋值模型都合法，应保留。
- **处置和风险**　与 F-01 合修。区分无效提案和 worker 故障。避免只按初始 `flat`/`nested` 拒绝，或只运行 H00 判断准入，覆盖合法变形和已冻结的生成题。

### F-10 · 运行模式、范围文案与迁移重试

- **判定和证据**　确认三项。`frontend/src/main.tsx:345,478,685` 用 mode 和 provider 字符串判徽章，Guided 文案固定，重试直接提交组件内 `rule`。`backend/session.py:201` 接受从 COMPLETED 开始新一轮。
- **最小复现**　Chromium 选 native Guided / list_mutation，显示 Offline Demo Mode 及 assignment 文案。读取已结束、有保存重述且曾回退解释的 Live 工作区，徽章也显示离线；点击重试实际发出 `repair`，`value` 为空。
- **处置和风险**　Phase 3 区别宿主、会话模式、局部回退；重试先让学习者查看并编辑持久化重述，再开新题。保持旧作答记录、两次上限和离线 worker 协议。

### F-11 · JSON 请求的媒体类型和长度

- **判定和证据**　确认合法输入误拒。`backend/api.py:93` 直接比较媒体类型，依赖 Content-Length。
- **最小复现**　相同 `{}` 进程内请求，标准 JSON 进入 schema 校验得 422；`Application/JSON` 和 `application/json ; charset=utf-8` 得 415；合法 JSON 分块输入无长度头得 413。线上代理对畸形消息的处理未测试。
- **处置和风险**　Phase 3 规范化媒体类型，对实际接收字节执行 12,000 上限，有界处理分块输入。测试临界值、多块、后续 JSON 解析、无调用副作用。

### F-12 · 自动化覆盖缺口

- **判定和证据**　部分确认。`tests/test_provider.py` 仅直接测 understand 和 generate_slots。存在 DSL、拒绝文件/网络/建进程、非法模拟、旧问题、并发 revision、SQLite 预算及独立 PostgreSQL 预算测试；逐项审阅测试函数比宣称整库行覆盖为零更准确。
- **最小核验**　查看 `backend/tests/test_{composition,isolation,session}.py` 与 `tests/test_{api,provider,public_budget}.py`；旧 compose 测试接受错误分类，缺少新生成器逐项失败、解释与模型匹配、请求边界、满容量及慢事务等契约。旧 CI 在普通分支只跑 `backend/tests`。
- **处置和风险**　Phase 3 用本地 fixture 覆盖上述回归、不可信输入、非法阶段、资源上限及空 worker 环境；Phase 4 在独立 PG 和真实 Linux/Docker 上验收。模拟提供方与系统隔离的测试结果分别记录。

### F-13 · Blueprint、预留公式和离线链接

- **判定和证据**　部分确认。`render.yaml:6` 与 `docs/PUBLIC-LIVE.md` 均指向旧开发分支；在基准上该分支与 main 同 SHA，问题在后续发布来源。`public_budget.reserve` 实际对序列化输入加 2,048 token 帧开销；错误横幅的手动离线链接漏 `?offline=1`。历史轨迹是表格，最新信念另有进度条；Devpost 草稿没有承诺折线图。
- **最小核验**　比对 Blueprint、发布工作流分支过滤、operator guide 和 `frontend/src/main.tsx:377,734,811`。对照同一输入字节数计算 token 预留与输出上界。
- **处置和风险**　Phase 3 对齐仓内配置与指南，明确预留单位、补离线参数。禁止在本轮对宿主同步 Blueprint 或另建资源。历史曲线列入 F-16，避免扩大功能范围。

### F-14 · 正确认知误诊、噪声假设和公网容量

- **判定和证据**　确认合成局限。逐行筛选 `benchmarks/results/raw.jsonl.gz` 中 `policy=adaptive, rule=H00` 的 1,000 条记录，把具体错误模型与弃权分开。结果为 823 正确、96 误诊、81 弃权。两个作用域分别误诊 39/500 和 57/500。其余注册错误模型合计 189/4000 判为其他模型。
- **最小核验**　按噪声 0、5%、10%、20%、30% 再分组，每组 200 条，H00 误诊数依次为 0、10、15、30、41。`benchmarks/run.py` 在其余选项（含 Other）均匀抽错误答案，`engine.condition` 也作此假设，错误率参数只在 10% 档一致。冻结结果不能推断真人课堂效果。
- **处置和风险**　Phase 2 补分母、弃权及适用范围，保留冻结阈值。`docs/evidence/v0.2/render-restart.json` 是历史快照，27 次剩余调用按三次一组最多九组，还受钱和 token 约束。当前余额、实际访客人数及真实休眠事件均不能从快照得出。保留现有资金边界。

### F-15 · worker ABI、资源和对象图

- **判定和证据**　部分确认。`backend/worker.py:15,44` 未显式释放 seccomp 上下文；每个 worker 只执行一次。共享对象会重复遍历；当前 DSL 只追加标量、赋入新建列表等，无法表达自引用。`seccomp_rule_add` 声明了四个固定形参，调用时 `arg_cnt=0`，符合 ctypes 对可变参固定前缀的声明方式。尚无当前平台 ABI 故障证据。[ctypes](https://docs.python.org/3/library/ctypes.html#calling-variadic-functions) · [libseccomp 手册](https://man7.org/linux/man-pages/man3/seccomp_rule_add.3.html)
- **最小核验**　核对 C 原型及 `restrict` 调用参数；对照 `slice_inner` 轨迹中两个外层指向同一内层的对象 ID。Windows 环境不能验证 Linux 内核过滤行为。
- **处置和风险**　仅做签名/生命周期及图去重等小改；保留所有 syscall、内存和超时限制。真实容器中验证别名对象图、已允许操作及应拒绝操作后方可过门。

### F-16 · 八项工程建议

- **判定与最小核验**　逐项检查发现的实现特征成立程度如下。① `provider.enabled/call` 固定模型，与允许的模型及费率绑定。② 本地 `provider.reserve` 的连接上下文只管理事务。③ `engine.admit` 缓存 256 个可变结果，未发现现有调用者改坏缓存的实例。④ `api.py` 的 CORS 分割不去空白，缺少建议的浏览器头。⑤ 模拟指定 AL01，但 HTTP 和公开 demo 都限定赋值域。⑥ 镜像复用含开发依赖的锁文件，四种 mutation 迁移题各打包 12 个种子，离线入口用不到。⑦ 单文件前端和固定链接存在，报告已有信念历史表。⑧ `benchmarks/frozen_compositions.py` 的汇总按两臂聚合，逐案文件保留 scope，汇总没有分 scope 区间。
- **处置和风险**　按任务决定全部暂缓。更换模型会牵连费用假设，改缓存、拆依赖或拆前端会扩大验证范围。后续可按观察到的故障或测量值独立立项。F-01 至 F-15 所需的小修仍按其自身验收条件处理。
