# 日志配置最佳实践

## 概述

日志是调试和监控的重要工具。Rust 项目中使用 `tracing` 库进行结构化日志记录。

> MindStep 的 Python 对应实现位于 `backend/app/logging_config.py` 和
> `backend/app/middleware/request_logger.py`，输出结构必须与本文示例一致。

## 与 Java Spring Boot 对比

| 特性 | Java Spring Boot | Rust Axum |
|------|-----------------|-----------|
| AOP 方法日志 | `@Slf4j` + AOP 拦截器 | `#[tracing::instrument]` |
| 请求追踪 | Filter/Interceptor | Middleware + Span |
| 日志框架 | SLF4J + Logback | tracing + tracing-subscriber |
| 结构化日志 | MDC | Span 属性 |

**关键区别：** Java 使用 AOP 自动记录方法调用，Rust 使用函数属性 `#[tracing::instrument]` 实现类似效果。

## 日志配置

### 基本配置

```rust
use tracing_subscriber::{layer::SubscriberExt, util::SubscriberInitExt};
use tracing_appender::rolling::{RollingFileAppender, Rotation};

fn init_tracing() -> Option<String> {
    let log_dir = "logs";
    std::fs::create_dir_all(log_dir).ok();

    // 创建按日滚动的日志文件
    let file_appender = RollingFileAppender::new(Rotation::DAILY, log_dir, "xplan.log");

    // 同时输出到控制台和文件，都包含文件名和行号
    tracing_subscriber::registry()
        .with(
            tracing_subscriber::EnvFilter::try_from_default_env()
                .unwrap_or_else(|_| "xplan_api=debug,tower_http=debug,axum=debug".into()),
        )
        .with(
            tracing_subscriber::fmt::layer()
                .with_writer(std::io::stdout)
                .with_file(true)           // 启用文件名
                .with_line_number(true)    // 启用行号
        )
        .with(
            tracing_subscriber::fmt::layer()
                .with_writer(file_appender)
                .with_file(true)           // 启用文件名
                .with_line_number(true)    // 启用行号
        )
        .init();

    Some(log_dir.to_string())
}
```

## 日志格式

### 标准日志格式

```
[时间戳] [级别] [模块名] [文件名:行号] 日志内容
```

**示例输出：**
```
2026-03-27T04:51:10.418899Z INFO xplan_api: crates\api\src\main.rs:23 日志文件: E:\my-project\xplan\code\xplan-api\logs\xplan.log
2026-03-27T04:51:10.419674Z INFO xplan_api: crates\api\src\main.rs:30 加载配置: xplan-api (development)
```

**关键要素：**
1. **时间戳** - ISO 8601 格式，包含时区信息
2. **级别** - ERROR/WARN/INFO/DEBUG/TRACE
3. **模块名** - `xplan_api`
4. **文件名:行号** - `crates\api\src\main.rs:23`（可点击跳转）

### 日志级别使用指南

| 级别 | 用途 | 示例 |
|------|------|------|
| ERROR | 错误导致功能失败 | 数据库连接失败 |
| WARN | 警告但不影响运行 | 使用默认配置 |
| INFO | 重要信息 | 服务启动、路由注册 |
| DEBUG | 调试信息 | 请求详情、SQL 查询 |
| TRACE | 详细跟踪 | 函数调用链 |

## 环境变量配置

### 开发环境

```bash
# .env
RUST_LOG=xplan_api=debug,tower_http=debug,axum=debug
```

### 生产环境

```bash
# .env.production
RUST_LOG=xplan_api=info,tower_http=warn
```

## 启动时输出重要信息

### 输出公开路由列表

```rust
fn print_public_routes() {
    let routes = vec![
        // 健康检查
        "GET  /health",
        // 用户公开接口
        "POST /api/user/register",
        "POST /api/user/login",
        "POST /api/user/reset-password",
        // 短信公开接口
        "POST /api/sms/send-code",
        "POST /api/sms/verify-code",
    ];

    tracing::info!("=== 公开路由列表 (无需认证) ===");
    for route in routes {
        tracing::info!("  {}", route);
    }
    tracing::info!("================================");
}
```

**输出示例：**
```
=== 公开路由列表 (无需认证) ===
  GET  /health
  POST /api/user/register
  POST /api/user/login
  POST /api/user/reset-password
  POST /api/sms/send-code
  POST /api/sms/verify-code
================================
```

## 在日志中使用文件名和行号

### 配置要点

```rust
.with_file(true)           // 必须启用
.with_line_number(true)    // 必须启用
```

### 为什么需要文件名和行号？

1. **快速定位** - IDE 可以直接从终端点击跳转到代码位置
2. **调试效率** - 无需搜索即可找到日志来源
3. **问题追踪** - 清晰了解日志产生的具体位置

### IDE 集成

大多数现代 IDE（VS Code、CLion、RustRover）支持从终端点击文件名:行号跳转到代码：

```
crates\api\src\main.rs:23
```

点击后直接打开文件并定位到第 23 行。

## 请求日志中间件

### 中间件实现

```rust
use axum::{extract::Request, middleware::Next, response::Response};
use std::time::Instant;
use tracing::{info, span, Level, Instrument};

pub async fn request_logger_middleware(
    req: Request,
    next: Next,
) -> Response {
    let path = req.uri().path().to_string();
    let method = req.method().to_string();
    let query = req.uri().query().unwrap_or_default().to_string();

    let start = Instant::now();

    // 记录请求开始
    info!(
        method = %method,
        path = %path,
        query = %query,
        "=> 请求开始"
    );

    // 使用 instrument 将 handler 日志作为子 span
    let response = next.run(req).instrument(span!(
        Level::INFO,
        "request",
        method = %method,
        path = %path,
    )).await;

    let latency = start.elapsed().as_millis();
    let status = response.status().as_u16();

    // 记录请求完成
    info!(
        method = %method,
        path = %path,
        status = status,
        latency = latency,
        "<= 请求完成"
    );

    response
}
```

### 日志输出示例

```
2026-03-27 17:00:28.288 🟢 INFO  framework::middleware::request_logger (request_logger.rs:28) GET /health => 请求开始
2026-03-27 17:00:28.288 🟢 INFO  user::routes::user_routes (user_routes.rs:103) getInfo 调用开始
2026-03-27 17:00:28.290 🟢 INFO  user::routes::user_routes (user_routes.rs:103) getInfo 调用完成
2026-03-27 17:00:28.290 🟢 INFO  framework::middleware::request_logger (request_logger.rs:43) GET /health <= 请求完成 200 2ms
```

## Handler 函数日志

### 使用 `#[tracing::instrument]` 自动记录函数调用

这是 Rust 社区推荐的自动函数日志记录方式，类似于 Java 的 AOP：

```rust
use tracing::instrument;

// GET /api/user/info - 获取当前用户信息
#[instrument(skip(db))]
async fn getInfo(
    State(db): State<Pool<MySql>>,
) -> ApiResult<Json<SuccessResponse<UserResp>>> {
    let uid = 1i64;
    let resp = UserService::getInfo(&db, uid).await?;
    Ok(success(resp))
}

// POST /api/user/list - 用户列表
#[instrument(skip(db))]
async fn list(
    State(db): State<Pool<MySql>>,
    Json(req): Json<UserListReq>,
) -> ApiResult<Json<SuccessResponse<UserListResp>>> {
    validateJson(&req)?;
    let resp = UserService::list(&db, req).await?;
    Ok(success(resp))
}
```

### `#[tracing::instrument]` 参数说明

| 参数 | 用途 | 示例 |
|------|------|------|
| `skip(db)` | 跳过记录 db 参数（避免日志过大） | `#[instrument(skip(db))]` |
| `fields(uid = uid)` | 添加自定义字段 | `#[instrument(fields(uid = uid))]` |
| `level = "debug"` | 设置日志级别 | `#[instrument(level = "debug")]` |
| `name = "handler_name"]` | 自定义 span 名称 | `#[instrument(name = "get_user_info")]` |

### 自动记录的内容

使用 `#[tracing::instrument]` 会自动记录：

1. **函数名称** - 调用的具体函数名（如 `getInfo`、`list`）
2. **函数参数** - 函数的所有参数值（除了被 skip 的）
3. **调用时间** - 函数执行开始和结束时间
4. **调用关系** - 通过 span 层级显示调用链

### 日志层级关系

```
request (中间件创建的 span)
  ├── getInfo (handler 函数的 span)
  │     ├── UserService::getInfo (service 层的 span)
  │     └── UserRepo::findById (repo 层的 span)
  └── request_complete
```

## 日志记录最佳实践

### DO - 推荐做法

```rust
// ✅ 使用 #[tracing::instrument] 自动记录函数调用
#[instrument(skip(db), fields(uid = uid))]
async fn getUserInfo(State(db): State<Pool<MySql>>, uid: i64) -> ApiResult<UserResp> {
    // 函数名、参数会自动记录到日志
    UserService::getInfo(&db, uid).await
}

// ✅ 使用结构化日志
tracing::info!("用户登录成功", user_id = uid, ip = req_ip);

// ✅ 使用字段语法记录复杂类型
tracing::error!("数据库查询失败", error = %err, table = "t_user");

// ✅ 记录关键业务流程
tracing::info!("创建订单", order_id = order.id, amount = order.amount);

// ✅ 在 Service 层也使用 instrument
#[instrument(skip(db))]
pub async fn getInfo(db: &Pool<MySql>, uid: i64) -> ApiResult<UserResp> {
    // ...
}
```

### DON'T - 避免做法

```rust
// ❌ 手动记录函数调用（应该使用 #[instrument]）
async fn getUserInfo(uid: i64) -> ApiResult<UserResp> {
    tracing::info!("进入 getUserInfo 函数");  // 不需要！
    // ...
}

// ❌ 字符串拼接
tracing::info!(format!("用户 {} 登录", uid));

// ❌ 过于详细的调试日志
tracing::debug!("进入函数", function = "process_data");

// ❌ 记录敏感信息
tracing::info!("用户登录", password = password);

// ❌ 不要 skip 太多参数导致日志信息不足
#[instrument(skip(db, req, ctx, state))]  // skip 太多了
async fn handler(db: Db, req: Request, ctx: Context, state: State) -> ApiResult<()> {
    // ...
}
```

## 日志文件管理

### 日志轮转

```rust
// 按天轮转
let file_appender = RollingFileAppender::new(Rotation::DAILY, log_dir, "xplan.log");

// 按小时轮转（高流量系统）
let file_appender = RollingFileAppender::new(Rotation::HOURLY, log_dir, "xplan.log");
```

### 日志清理

使用系统定时任务（如 cron）定期清理旧日志：

```bash
# 保留最近 30 天的日志
find /path/to/logs -name "xplan.log.*" -mtime +30 -delete
```

## 注意事项

### 环境过滤器配置

确保所有需要记录日志的 crate 都在过滤器中：

```rust
// ❌ 错误：缺少 framework=info
let env_filter = tracing_subscriber::EnvFilter::try_from_default_env()
    .unwrap_or_else(|_| "xplan_api=info,tower_http=off,axum=info".into());

// ✅ 正确：包含所有相关 crate
let env_filter = tracing_subscriber::EnvFilter::try_from_default_env()
    .unwrap_or_else(|_| "xplan_api=info,framework=info,tower_http=off,axum=info".into());
```

### `#[tracing::instrument]` 使用要点

1. **生产环境禁用 DEBUG** - 避免日志过多影响性能
2. **敏感信息脱敏** - 密码、Token 等绝不记录
3. **合理使用 skip** - 只 skip 大对象（如 db pool），保留关键参数
4. **异步日志** - 使用非阻塞写入避免影响性能
5. **结构化字段** - 使用字段语法而非字符串拼接
6. **Span 嵌套** - 中间件创建父 span，handler 创建子 span

## 相关文档

- [日志格式最佳实践](./23-logging-format.md) - 详细的日志格式和配置说明
