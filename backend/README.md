# 知行 · MindStep 后端

Python FastAPI + MariaDB + SQLAlchemy + JWT

## 快速启动

```powershell
cd backend

# 1. 安装依赖
pip install -r requirements.txt

# 2. 复制并修改环境变量
copy .env.example .env

# 3. 确保 MariaDB 已启动（端口 3307），并执行 database/migrations/001_init.sql

# 4. 播种演示数据
python -m app.seed

# 5. 启动服务
uvicorn app.main:app --reload --port 8000
```

访问 `http://localhost:8000/docs` 查看 Swagger 文档。

## 演示账号

统一密码：`123456`

| 账号 | 角色 | 班级 |
|------|------|------|
| super_admin | 系统超级管理员 | - |
| admin | 平台管理员 | - |
| teacher_wang | 教师 | 计算机2201班 |
| teacher_li | 教师 | 软件工程2202班 |
| zhangsan | 学生 | 计算机2201班 |
| lisi | 学生 | 计算机2201班 |
| wangwu | 学生 | 计算机2201班 |
| zhaoliu | 学生 | 软件工程2202班 |

## 运行测试

```powershell
pytest
```

## 接口前缀

所有接口前缀为 `/api`，JSON 字段使用 `snake_case`。

### 公开接口

- `POST /api/login`
- `POST /api/register`

### 认证接口

- `GET /api/me`

### 学生端

- `GET /api/tasks`
- `GET /api/tasks/{task_id}`
- `POST /api/checkins`
- `GET /api/checkins`

### 教师端

- `GET /api/teacher/tasks`
- `POST /api/teacher/tasks`
- `GET /api/teacher/checkins`
- `POST /api/teacher/review/{checkin_id}`

### 管理员端

- `GET /api/admin/dashboard`
- `GET /api/admin/users`
- `POST /api/admin/users`
- `PATCH /api/admin/users/{user_id}`
- `POST /api/admin/users/{user_id}/status`
- `POST /api/admin/users/{user_id}/reset-password`
- `GET /api/admin/admins`
- `POST /api/admin/admins`
- `GET /api/admin/checkins`

## 项目结构

```
backend/
├── app/
│   ├── main.py              # 应用入口
│   ├── config.py            # 配置
│   ├── database.py          # 数据库连接
│   ├── logging_config.py    # 日志配置
│   ├── seed.py              # 演示数据种子
│   ├── models/              # SQLAlchemy 模型
│   ├── schemas/             # Pydantic v2 Schema
│   ├── repositories/        # 数据访问层
│   ├── services/            # 业务逻辑层
│   ├── routers/             # 路由层
│   │   ├── auth.py          # 认证路由
│   │   ├── student.py       # 学生端路由
│   │   ├── teacher.py       # 教师端路由
│   │   └── admin.py         # 管理员端路由
│   └── middleware/          # 中间件
│       ├── auth.py          # JWT 认证
│       └── request_logger.py # 请求日志
├── tests/                   # pytest 测试
├── logs/                    # 日志文件
├── requirements.txt
├── .env.example
└── README.md
```
