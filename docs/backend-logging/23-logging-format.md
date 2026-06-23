# 日志格式最佳实践

## 概述

本文档描述了 xplan 项目中日志记录的标准格式和配置方式。日志格式经过精心设计，旨在提供清晰的调试信息，同时保持可读性。

> MindStep 后端沿用本格式；Python 实现入口为
> `backend/app/logging_config.py`，请求日志入口为
> `backend/app/middleware/request_logger.py`。

## 日志格式标准

### 标准日志格式

```
[时间戳] [Emoji级别标识] [日志级别] [模块名] [文件名:行号] [日志内容]
```

### 实际输出示例

```
2026-03-27 17:00:28.288 🟢 INFO  framework::middleware::request_logger (request_logger.rs:28) GET /health => 请求开始
2026-03-27 17:00:28.586 🟢 INFO  framework::middleware::request_logger (request_logger.rs:43) GET /api/user/test?page=1&size=20 401 0ms
2026-03-27 16:59:08.372 🟢 INFO  xplan_api (main.rs:39) 加载配置: xplan-api (development)
```

### 格式元素说明

| 元素 | 格式 | 示例 | 说明 |
|------|------|------|------|
| 时间戳 | `YYYY-MM-DD HH:MM:SS.ms` | `2026-03-27 17:00:28.288` | 本地时间，精确到毫秒 |
| Emoji | 🟢🟠🔴🟡⚫ | `🟢` | 使用彩色圆点表示日志级别 |
| 级别 | INFO/WARN/ERROR/DEBUG/TRACE | `INFO` | 标准日志级别 |
| 模块名 | `crate::module` | `framework::middleware::request_logger` | 完整的模块路径 |
| 文件位置 | `(filename:line)` | `(request_logger.rs:28)` | 可点击跳转到代码 |

### Emoji 级别映射

| Emoji | Unicode | 级别 | 颜色 | 用途 |
|-------|---------|------|------|------|
| 🔴 | `\u{1f534}` | ERROR | 红色 | 错误导致功能失败 |
| 🟠 | `\u{1f7e0}` | WARN | 橙色 | 警告但不影响运行 |
| 🟢 | `\u{1f7e2}` | INFO | 绿色 | 重要信息 |
| 🟡 | `\u{1f7e1}` | DEBUG | 黄色 | 调试信息 |
| ⚫ | `\u{26ab}` | TRACE | 白色 | 详细跟踪 |

## 请求日志格式

### 请求开始日志

```
2026-03-27 17:00:28.288 🟢 INFO  framework::middleware::request_logger (request_logger.rs:28) GET /health => 请求开始
```

### 请求完成日志（带查询参数）

```
2026-03-27 17:00:28.586 🟢 INFO  framework::middleware::request_logger (request_logger.rs:43) GET /api/user/test?page=1&size=20 401 0ms
```

### 请求完成日志（无查询参数）

```
2026-03-27 17:00:28.288 🟢 INFO  framework::middleware::request_logger (request_logger.rs:43) GET /health 200 0ms
```

### 请求日志字段说明

| 字段 | 示例 | 说明 |
|------|------|------|
| Method | `GET` | HTTP 请求方法 |
| Path | `/api/user/test` | 请求路径 |
| Query | `page=1&size=20` | 查询参数（可选） |
| Status | `200` | HTTP 状态码 |
| Latency | `0ms` | 请求耗时（毫秒） |

## 完整配置实现

### 初始化函数

```rust
use tracing_subscriber::{layer::SubscriberExt, util::SubscriberInitExt};
use tracing_subscriber::fmt::FormatEvent;
use tracing_subscriber::registry::LookupSpan;
use tracing_subscriber::fmt::FmtContext;
use tracing_subscriber::fmt::time::FormatTime;
use tracing_appender::rolling::{RollingFileAppender, Rotation};

/// 初始化日志
/// 返回日志文件路径
fn init_tracing() -> Option<String> {
    // 日志目录: ./logs
    let log_dir = "logs";
    std::fs::create_dir_all(log_dir).ok();

    // 创建按日滚动的日志文件
    let file_appender = RollingFileAppender::new(Rotation::DAILY, log_dir, "xplan.log");

    let log_path = std::env::current_dir()
        .ok()
        .map(|p| p.join(log_dir).join("xplan.log").display().to_string());

    // 环境过滤器 - 确保包含所有需要记录的 crate
    let env_filter = tracing_subscriber::EnvFilter::try_from_default_env()
        .unwrap_or_else(|_| "xplan_api=info,framework=info,tower_http=off,axum=info".into());

    // ... (自定义格式化器实现，见下节)

    // 控制台层 - 支持 ANSI 颜色
    let console = tracing_subscriber::fmt::layer()
        .with_writer(std::io::stdout)
        .with_ansi(true)
        .event_format(CustomFormatter);

    // 文件层 - 不支持 ANSI 颜色
    let file = tracing_subscriber::fmt::layer()
        .with_writer(file_appender)
        .with_ansi(false)
        .event_format(CustomFormatter);

    tracing_subscriber::registry()
        .with(env_filter)
        .with(console)
        .with(file)
        .init();

    log_path
}
```

### 自定义时间格式化器

```rust
// 自定义时间格式化器 - 格式: 2026-03-27 17:00:28.288
struct LocalTimer;

impl FormatTime for LocalTimer {
    fn format_time(&self, w: &mut tracing_subscriber::fmt::format::Writer<'_>) -> std::fmt::Result {
        let now = chrono::Local::now();
        write!(w, "{} ", now.format("%Y-%m-%d %H:%M:%S%.3f"))
    }
}
```

### 自定义事件格式化器

```rust
// 自定义事件格式化器
struct CustomFormatter;

impl<S, N> FormatEvent<S, N> for CustomFormatter
where
    S: tracing::Subscriber + for<'a> LookupSpan<'a>,
    N: for<'a> tracing_subscriber::fmt::FormatFields<'a> + 'static,
{
    fn format_event(
        &self,
        _ctx: &FmtContext<'_, S, N>,
        mut writer: tracing_subscriber::fmt::format::Writer<'_>,
        event: &tracing::Event<'_>,
    ) -> std::fmt::Result {
        // 1. 写入时间戳
        let timer = LocalTimer;
        timer.format_time(&mut writer)?;

        // 2. 获取元数据
        let metadata = event.metadata();
        let level = metadata.level();
        let target = metadata.target();

        // 3. 写入 emoji + 级别
        let emoji = match *level {
            tracing::Level::ERROR => "\u{1f534}", // 🔴
            tracing::Level::WARN => "\u{1f7e0}",  // 🟠
            tracing::Level::INFO => "\u{1f7e2}",  // 🟢
            tracing::Level::DEBUG => "\u{1f7e1}", // 🟡
            tracing::Level::TRACE => "\u{26ab}",  // ⚫
        };
        write!(writer, "{} {}  ", emoji, level)?;

        // 4. 写入 target
        write!(writer, "{} ", target)?;

        // 5. 写入文件和行号
        if let Some(file) = metadata.file() {
            let filename = file.rfind('\\').or_else(|| file.find('/'))
                .map(|i| &file[i + 1..])
                .unwrap_or(file);
            if let Some(line) = metadata.line() {
                write!(writer, "({}:{}) ", filename, line)?;
            } else {
                write!(writer, "({}) ", filename)?;
            }
        }

        // 6. 访问事件字段来获取消息和结构化数据
        struct FieldVisitor {
            message: String,
            method: Option<String>,
            path: Option<String>,
            query: Option<String>,
            status: Option<u16>,
            latency: Option<u128>,
        }

        impl tracing::field::Visit for FieldVisitor {
            fn record_str(&mut self, field: &tracing::field::Field, value: &str) {
                match field.name() {
                    "message" => self.message = value.to_string(),
                    "method" => self.method = Some(value.to_string()),
                    "path" => self.path = Some(value.to_string()),
                    "query" => self.query = Some(value.to_string()),
                    _ => {}
                }
            }

            fn record_u64(&mut self, field: &tracing::field::Field, value: u64) {
                if field.name() == "status" {
                    self.status = Some(value as u16);
                } else if field.name() == "latency" {
                    self.latency = Some(value as u128);
                }
            }

            fn record_debug(&mut self, field: &tracing::field::Field, value: &dyn std::fmt::Debug) {
                match field.name() {
                    "message" => self.message = format!("{:?}", value),
                    _ => {}
                }
            }
        }

        let mut visitor = FieldVisitor {
            message: String::new(),
            method: None,
            path: None,
            query: None,
            status: None,
            latency: None,
        };
        event.record(&mut visitor);

        // 7. 对于请求日志，使用特殊格式
        if visitor.method.is_some() || visitor.path.is_some() {
            let method = visitor.method.unwrap_or_else(|| "GET".to_string());
            let path = visitor.path.unwrap_or_else(|| "/".to_string());
            let query = visitor.query.unwrap_or_default();
            let status = visitor.status.map(|s| s.to_string()).unwrap_or_default();
            let latency = visitor.latency.unwrap_or(0);

            if !query.is_empty() {
                write!(writer, "{} {}?{} {} {}ms", method, path, query, status, latency)?;
            } else {
                write!(writer, "{} {} {} {}ms", method, path, status, latency)?;
            }
        } else {
            write!(writer, "{}", visitor.message)?;
        }

        writeln!(writer)
    }
}
```

## 环境过滤器配置

### 默认配置

```rust
let env_filter = tracing_subscriber::EnvFilter::try_from_default_env()
    .unwrap_or_else(|_| "xplan_api=info,framework=info,tower_http=off,axum=info".into());
```

### 配置说明

| 模块 | 级别 | 说明 |
|------|------|------|
| `xplan_api` | `info` | 主应用日志 |
| `framework` | `info` | 框架层日志（包括中间件） |
| `tower_http` | `off` | 关闭 tower_http 日志（使用自定义请求日志） |
| `axum` | `info` | Axum 框架日志 |

**重要提示：** 必须包含 `framework=info`，否则中间件日志不会输出！

### 通过环境变量配置

```bash
# 开发环境
RUST_LOG=xplan_api=debug,framework=debug,tower_http=off,axum=debug

# 生产环境
RUST_LOG=xplan_api=info,framework=info,tower_http=off,axum=warn
```

## 日志级别使用指南

| 级别 | Emoji | 用途 | 示例 |
|------|-------|------|------|
| ERROR | 🔴 | 错误导致功能失败 | 数据库连接失败 |
| WARN | 🟠 | 警告但不影响运行 | 使用默认配置 |
| INFO | 🟢 | 重要信息 | 服务启动、请求日志 |
| DEBUG | 🟡 | 调试信息 | 函数调用、参数值 |
| TRACE | ⚫ | 详细跟踪 | 函数内部执行细节 |

## 日志文件管理

### 日志轮转

```rust
// 按天轮转
let file_appender = RollingFileAppender::new(Rotation::DAILY, log_dir, "xplan.log");

// 按小时轮转（高流量系统）
let file_appender = RollingFileAppender::new(Rotation::HOURLY, log_dir, "xplan.log");

// 按分钟轮转（极高流量系统）
let file_appender = RollingFileAppender::new(Rotation::MINUTELY, log_dir, "xplan.log");
```

### 日志文件命名

```
logs/
├── xplan.log           # 当前日志文件
├── xplan.log.2026-03-26   # 昨日日志
├── xplan.log.2026-03-25   # 前日日志
└── ...
```

### 日志清理

使用系统定时任务定期清理旧日志：

**Windows (任务计划程序):**
```batch
# 保留最近 30 天的日志
forfiles /P "E:\my-project\xplan\code\xplan-api\logs" /M "xplan.log.*" /D -30 /C "cmd /c del @path"
```

**Linux (cron):**
```bash
# 保留最近 30 天的日志
0 2 * * * find /path/to/logs -name "xplan.log.*" -mtime +30 -delete
```

## 使用 `#[tracing::instrument]` 记录函数调用

### 基本用法

```rust
use tracing::instrument;

#[instrument(skip(db))]
async fn getUserInfo(
    State(db): State<Pool<MySql>>,
    uid: i64,
) -> ApiResult<UserResp> {
    UserService::getInfo(&db, uid).await
}
```

### 带自定义字段

```rust
#[instrument(skip(db), fields(user_id = uid))]
async fn getUserInfo(
    State(db): State<Pool<MySql>>,
    uid: i64,
) -> ApiResult<UserResp> {
    UserService::getInfo(&db, uid).await
}
```

### 输出示例

```
2026-03-27 17:00:28.288 🟢 INFO  user::routes::user_routes (user_routes.rs:103) getUserInfo 调用开始
2026-03-27 17:00:28.290 🟢 INFO  user::routes::user_routes (user_routes.rs:103) getUserInfo 调用完成
```

## 相关文档

- [日志配置最佳实践](./23-logging.md)
