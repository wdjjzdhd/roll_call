# 知行 · MindStep

当前仓库包含一个后端和两个独立前端：

- `backend/`：FastAPI + MariaDB 正式后端。
- `frontend/`：Vue 3 平台管理端，供超级管理员和普通管理员使用。
- `miniprogram/`：uni-app 微信小程序，供学生和教师使用。
- `database/`：MariaDB 建表迁移与本地 Compose 配置。
- `docs/backend-logging/`：后端日志格式参考。

两个项目在开发环境默认启用 Mock，无需后端即可分别体验业务流程。生成 FastAPI 后，将对应 `.env` 中的 `VITE_USE_MOCK` 改为 `false` 并配置 API 地址即可联调。

## 后端

```powershell
cd backend
pip install -r requirements.txt
python -m app.seed
uvicorn app.main:app --reload --port 8000
```

启动前确保本地 MariaDB 正在监听 `3307`，详细说明见 [`backend/README.md`](backend/README.md)。

## 平台管理端

```powershell
cd frontend
npm install
npm run dev
```

浏览器访问 `http://localhost:5173`。

演示账号：

- 超级管理员：`super_admin / 123456`
- 普通管理员：`admin / 123456`

超级管理员可创建普通管理员；两类管理员均可查看统计、用户和全量打卡记录。具体打卡任务由教师在小程序发布。

## 微信小程序

```powershell
cd miniprogram
npm install
npm run build:mp-weixin
```

使用微信开发者工具导入 `miniprogram/dist/build/mp-weixin`。正式开发前，请把 `src/manifest.json` 中的测试 AppID 换成真实 AppID，并在微信公众平台配置后端请求域名。

演示账号：

- 学生：`zhangsan / 123456`
- 教师：`teacher_wang / 123456`

教师可为自己的班级发布打卡任务并设置开始、截止时间；学生只会看到本班任务，并按任务提交心得。

开发调试可运行 `npm run dev:mp-weixin`，再导入 `miniprogram/dist/dev/mp-weixin`。

## 校验命令

```powershell
cd frontend
npm run typecheck
npm test
npm run build

cd ..\miniprogram
npm run typecheck
npm run build:mp-weixin
```

## 数据库

数据库结构与启动方式见 [`database/README.md`](database/README.md)。核心模型为：班级 → 教师任务 → 学生打卡 → 教师审核。
