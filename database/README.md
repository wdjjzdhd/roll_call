# MindStep 数据库

## 表结构

| 表 | 用途 |
|---|---|
| `users` | 学生、教师、管理员和超级管理员账号 |
| `classes` | 班级基础信息 |
| `class_members` | 用户与班级的关系，支持教师管理多个班级 |
| `checkin_tasks` | 教师发布的班级打卡任务 |
| `checkins` | 学生针对任务提交的打卡内容 |
| `checkin_reviews` | 教师审核流水，保留历史操作记录 |

角色、任务类型和状态使用 `VARCHAR`，由后端枚举与校验控制，避免数据库 ENUM 阻碍以后新增角色、打卡类型或状态。

## 启动 MariaDB

首次使用时复制环境变量文件并修改密码：

```powershell
Copy-Item .env.example .env
docker compose -f compose.yaml up -d
```

建表脚本只会在数据库数据卷第一次创建时自动执行。已有数据库应由后端迁移工具执行 `migrations/001_init.sql`，不要通过删除数据卷来重复初始化。

默认连接信息：

```text
host: 127.0.0.1
port: 3307
database: mindstep
username: mindstep
charset: utf8mb4
timezone: UTC
```

SQLAlchemy 连接字符串示例：

```text
mysql+pymysql://mindstep:密码@127.0.0.1:3307/mindstep?charset=utf8mb4
```

## 关键业务约束

- 应用首次启动时从环境变量创建内置 `super_admin`，不要在 SQL 中硬编码管理员密码。
- 学生或教师注册时，在一个事务内写入 `users` 与 `class_members`。
- 教师发布任务前，校验其在目标班级存在有效的 `teacher` 成员关系。
- 学生提交前，校验班级归属、任务状态及开放时间。
- `uk_checkins_task_user` 保证每名学生对同一任务只能提交一次。
- 审核时在一个事务内更新 `checkins.status` 并插入 `checkin_reviews`。
- 所有时间以 UTC 写入数据库，接口输出 ISO 8601，前端按 `Asia/Shanghai` 展示。

## API 字段映射

- `task_id` → `checkins.task_id`
- `task_title`、`checkin_type` → 查询时关联 `checkin_tasks`
- `class_name` → 关联 `classes.name`
- `review_comment`、`reviewer_name` → 关联最新一条 `checkin_reviews` 与 `users`

前端接口不需要因为数据规范化而改变响应字段。
