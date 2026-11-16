# HSE 隐患上报与闭环（Demo）

本机演示系统：现场人员发现安全、健康或环境（HSE）隐患后提交上报，安全管理人员审核并分派责任人，责任人提交整改措施与结果，审核人员验收确认后关闭隐患，形成完整业务闭环。

业务闭环：**上报隐患 → 审核/分派 → 责任人整改 → 验收确认 → 关闭隐患**

## 技术栈

| 分层 | 选型 |
|---|---|
| 前端 | Vue 3 + Vite + Element Plus（图表 ECharts） |
| 后端 | FastAPI（REST API + 自动接口文档） |
| 数据库 | SQLite（单文件 `backend/demo.db`，首次启动自动建表并写入 15 条演示种子数据） |
| 接口风格 | JSON REST API（`/api/*`，开发态经 Vite 代理转发） |

## 环境要求

- Python ≥ 3.10（本机验证环境：3.12）
- Node.js ≥ 18（本机验证环境：20.18，npm 10.8）
- 无需单独安装数据库服务

## 目录结构

```
├── frontend/                 # Vue 3 + Vite + Element Plus
│   └── src/
│       ├── api/              # 调用后端接口
│       ├── views/            # 业务页面（台账/详情/看板）
│       ├── components/       # 公共组件（上报弹窗）
│       └── router/           # 页面路由
├── backend/                  # FastAPI
│   └── app/
│       ├── main.py           # 应用入口
│       ├── models/           # 数据模型（SQLAlchemy）
│       ├── schemas/          # 请求/响应模型（Pydantic）
│       ├── routers/          # API 路由
│       ├── services/         # 业务逻辑
│       └── repositories/     # 数据访问
└── README.md
```

## 安装与启动

### 后端（backend/ 目录执行）

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 前端（frontend/ 目录执行）

```bash
npm install
npm run dev
```

## 访问地址（本机默认端口）

- 前端页面：**http://localhost:5173**
- 后端接口文档：**http://localhost:8000/docs**

> 端口可按实际环境调整：后端改 `uvicorn ... --port <端口>`；前端改 `npm run dev -- --port <端口>`，
> 并设置环境变量 `VITE_API_TARGET=http://localhost:<后端端口>` 使代理指向新后端端口。

## 演示路径（对应验收演示四步）

1. **上报隐患**：台账页点击「+ 新增上报」，填写「消防安全 / 一般 / 3号厂房东侧消防通道堆放杂物」等信息并提交 → 生成「待审核」隐患（编号自动生成，如 YH-20261113-002）。
2. **审核/分派**：顶栏切换角色为「安全管理人员」，进入新记录详情 → 填写责任人（如 李强）与整改期限，提交分派 → 状态变「整改中」。
3. **责任人整改**：切换角色为「责任人」，进入同一条详情 → 填写整改措施与结果（如「已清理并设置禁放标识」），提交整改 → 状态变「待验收」。
4. **验收关闭**：切换角色为「安全管理人员」，选择「验收通过」提交 → 状态变「已关闭」；进入「统计看板」可见已关闭数 +1、状态计数与趋势图同步变化。

> 演示初始数据含 15 条模拟隐患（待审核 1 / 整改中 4 / 待验收 3 / 已关闭 7，含 2 条超期）；全部为虚拟模拟数据。
> 顶栏「当前角色」为演示模拟机制（无登录），用于展示不同角色的操作资格。

## 数据重置

删除 `backend/demo.db` 后重启后端，系统自动重建表结构与 15 条种子数据（幂等初始化）。

## AIWork 生成说明

- **AIWork 生成/辅助生成**：前后端全部工程脚手架与源码、种子数据、README、系统分析文档（`docs/changes/`）与 PRD（`.agents/`）。
- **人工调整**：本次演示未做人工代码调整；如需修改请遵循系分设计（状态机 4 条合法迁移、接口契约 W01–W07）。
