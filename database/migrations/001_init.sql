-- 知行 · MindStep MVP
-- MariaDB 11.x / MySQL 8.x
-- 所有 DATETIME 字段统一存储 UTC，由应用层转换为 Asia/Shanghai。

SET NAMES utf8mb4;
SET time_zone = '+00:00';

CREATE TABLE IF NOT EXISTS users (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '用户ID',
    username VARCHAR(50) COLLATE utf8mb4_bin NOT NULL COMMENT '登录账号，区分大小写',
    password_hash VARCHAR(255) NOT NULL COMMENT '密码哈希，禁止存明文',
    real_name VARCHAR(50) NOT NULL COMMENT '真实姓名',
    role VARCHAR(32) NOT NULL COMMENT 'super_admin/admin/teacher/student',
    is_active TINYINT(1) NOT NULL DEFAULT 1 COMMENT '账号是否启用',
    created_by BIGINT UNSIGNED NULL COMMENT '账号创建人；自注册和内置超管为空',
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
    PRIMARY KEY (id),
    UNIQUE KEY uk_users_username (username),
    KEY idx_users_role_active (role, is_active),
    CONSTRAINT fk_users_created_by FOREIGN KEY (created_by) REFERENCES users (id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='系统用户';

CREATE TABLE IF NOT EXISTS classes (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '班级ID',
    code VARCHAR(50) NOT NULL COMMENT '班级唯一编码，如 CS2201',
    name VARCHAR(100) NOT NULL COMMENT '班级名称，如 计算机2201班',
    enrollment_year SMALLINT UNSIGNED NULL COMMENT '入学年份',
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
    PRIMARY KEY (id),
    UNIQUE KEY uk_classes_code (code),
    KEY idx_classes_active_name (is_active, name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='班级';

CREATE TABLE IF NOT EXISTS class_members (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '成员关系ID',
    class_id BIGINT UNSIGNED NOT NULL,
    user_id BIGINT UNSIGNED NOT NULL,
    member_role VARCHAR(32) NOT NULL COMMENT 'teacher/student；表示用户在本班的身份',
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    joined_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    PRIMARY KEY (id),
    UNIQUE KEY uk_class_members_class_user (class_id, user_id),
    KEY idx_class_members_user_active (user_id, is_active),
    KEY idx_class_members_class_role_active (class_id, member_role, is_active),
    CONSTRAINT fk_class_members_class FOREIGN KEY (class_id) REFERENCES classes (id) ON DELETE RESTRICT,
    CONSTRAINT fk_class_members_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='班级成员关系';

CREATE TABLE IF NOT EXISTS checkin_tasks (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '打卡任务ID',
    class_id BIGINT UNSIGNED NOT NULL COMMENT '任务所属班级',
    creator_id BIGINT UNSIGNED NOT NULL COMMENT '发布教师',
    checkin_type VARCHAR(32) NOT NULL COMMENT 'dorm/class/internship，可扩展',
    title VARCHAR(100) NOT NULL,
    description VARCHAR(1000) NOT NULL DEFAULT '',
    start_at DATETIME(3) NOT NULL COMMENT '开放时间 UTC',
    end_at DATETIME(3) NOT NULL COMMENT '截止时间 UTC',
    is_required TINYINT(1) NOT NULL DEFAULT 1 COMMENT '是否计入必做任务统计',
    status VARCHAR(32) NOT NULL DEFAULT 'published' COMMENT 'draft/published/closed/cancelled',
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
    PRIMARY KEY (id),
    KEY idx_tasks_class_status_time (class_id, status, start_at, end_at),
    KEY idx_tasks_creator_created (creator_id, created_at),
    CONSTRAINT fk_tasks_class FOREIGN KEY (class_id) REFERENCES classes (id) ON DELETE RESTRICT,
    CONSTRAINT fk_tasks_creator FOREIGN KEY (creator_id) REFERENCES users (id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='教师发布的打卡任务';

CREATE TABLE IF NOT EXISTS checkins (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '打卡记录ID',
    task_id BIGINT UNSIGNED NOT NULL,
    user_id BIGINT UNSIGNED NOT NULL COMMENT '提交学生',
    content TEXT NOT NULL COMMENT '实践内容或心得',
    status VARCHAR(32) NOT NULL DEFAULT 'pending' COMMENT 'pending/approved/rejected',
    submitted_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
    PRIMARY KEY (id),
    UNIQUE KEY uk_checkins_task_user (task_id, user_id),
    KEY idx_checkins_task_status_time (task_id, status, submitted_at),
    KEY idx_checkins_user_time (user_id, submitted_at),
    CONSTRAINT fk_checkins_task FOREIGN KEY (task_id) REFERENCES checkin_tasks (id) ON DELETE RESTRICT,
    CONSTRAINT fk_checkins_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='学生打卡记录';

CREATE TABLE IF NOT EXISTS checkin_reviews (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '审核流水ID',
    checkin_id BIGINT UNSIGNED NOT NULL,
    reviewer_id BIGINT UNSIGNED NOT NULL COMMENT '审核教师',
    action VARCHAR(32) NOT NULL COMMENT 'approved/rejected',
    comment VARCHAR(500) NOT NULL DEFAULT '',
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    PRIMARY KEY (id),
    KEY idx_reviews_checkin_time (checkin_id, created_at),
    KEY idx_reviews_reviewer_time (reviewer_id, created_at),
    CONSTRAINT fk_reviews_checkin FOREIGN KEY (checkin_id) REFERENCES checkins (id) ON DELETE RESTRICT,
    CONSTRAINT fk_reviews_reviewer FOREIGN KEY (reviewer_id) REFERENCES users (id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='打卡审核流水';
