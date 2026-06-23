"""
演示数据种子脚本

用法:
    python -m app.seed

幂等：重复运行不会产生重复账号、班级成员关系或打卡。
统一密码 `123456`，由种子程序哈希后写入。
"""

import sys
import io
from datetime import datetime, timedelta

# Windows 控制台 UTF-8 支持
if sys.platform == "win32":
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    except Exception:
        pass

from app.database import SessionLocal
from app.models.user import User
from app.models.class_ import Class
from app.models.class_member import ClassMember
from app.models.checkin_task import CheckinTask
from app.models.checkin import Checkin
from app.models.checkin_review import CheckinReview
from app.services.auth_service import hash_password


PASSWORD = "123456"


def _ensure_user(
    db,
    username: str,
    real_name: str,
    role: str,
    created_by: int | None = None,
) -> User:
    """幂等创建用户"""
    existing = db.query(User).filter(User.username == username).first()
    if existing:
        return existing
    user = User(
        username=username,
        password_hash=hash_password(PASSWORD),
        real_name=real_name,
        role=role,
        is_active=True,
        created_by=created_by,
    )
    db.add(user)
    db.flush()
    return user


def _ensure_class(db, code: str, name: str, year: int) -> Class:
    """幂等创建班级"""
    existing = db.query(Class).filter(Class.code == code).first()
    if existing:
        return existing
    cls = Class(
        code=code,
        name=name,
        enrollment_year=year,
        is_active=True,
    )
    db.add(cls)
    db.flush()
    return cls


def _ensure_member(db, class_id: int, user_id: int, member_role: str):
    """幂等创建班级成员关系"""
    existing = (
        db.query(ClassMember)
        .filter(ClassMember.class_id == class_id, ClassMember.user_id == user_id)
        .first()
    )
    if existing:
        return existing
    member = ClassMember(
        class_id=class_id,
        user_id=user_id,
        member_role=member_role,
        is_active=True,
    )
    db.add(member)
    db.flush()
    return member


def _ensure_task(
    db,
    class_id: int,
    creator_id: int,
    checkin_type: str,
    title: str,
    description: str,
    start_at: datetime,
    end_at: datetime,
    is_required: bool = True,
    status: str = "published",
) -> CheckinTask:
    """幂等创建任务（按 class_id + creator_id + title 去重）"""
    existing = (
        db.query(CheckinTask)
        .filter(
            CheckinTask.class_id == class_id,
            CheckinTask.creator_id == creator_id,
            CheckinTask.title == title,
        )
        .first()
    )
    if existing:
        return existing
    task = CheckinTask(
        class_id=class_id,
        creator_id=creator_id,
        checkin_type=checkin_type,
        title=title,
        description=description,
        start_at=start_at,
        end_at=end_at,
        is_required=is_required,
        status=status,
    )
    db.add(task)
    db.flush()
    return task


def _ensure_checkin(
    db, task_id: int, user_id: int, content: str, status: str = "pending"
) -> Checkin:
    """幂等创建打卡记录"""
    existing = (
        db.query(Checkin)
        .filter(Checkin.task_id == task_id, Checkin.user_id == user_id)
        .first()
    )
    if existing:
        return existing
    checkin = Checkin(
        task_id=task_id,
        user_id=user_id,
        content=content,
        status=status,
    )
    db.add(checkin)
    db.flush()
    return checkin


def _ensure_review(
    db, checkin_id: int, reviewer_id: int, action: str, comment: str = ""
):
    """幂等创建审核流水"""
    existing = (
        db.query(CheckinReview)
        .filter(CheckinReview.checkin_id == checkin_id)
        .first()
    )
    if existing:
        return existing
    review = CheckinReview(
        checkin_id=checkin_id,
        reviewer_id=reviewer_id,
        action=action,
        comment=comment,
    )
    db.add(review)
    db.flush()
    return review


def seed():
    """主入口"""
    db = SessionLocal()
    try:
        print("🌱 开始播种演示数据...")

        # === 1. 用户 ===
        super_admin = _ensure_user(db, "super_admin", "系统超级管理员", "super_admin")
        admin = _ensure_user(db, "admin", "平台管理员", "admin")
        teacher_wang = _ensure_user(db, "teacher_wang", "王老师", "teacher")
        teacher_li = _ensure_user(db, "teacher_li", "李老师", "teacher")
        zhangsan = _ensure_user(db, "zhangsan", "张三", "student")
        lisi = _ensure_user(db, "lisi", "李四", "student")
        wangwu = _ensure_user(db, "wangwu", "王五", "student")
        zhaoliu = _ensure_user(db, "zhaoliu", "赵六", "student")
        print("  ✅ 用户已就绪")

        # === 2. 班级 ===
        class1 = _ensure_class(db, "CS2201", "计算机2201班", 2022)
        class2 = _ensure_class(db, "SE2202", "软件工程2202班", 2022)
        print("  ✅ 班级已就绪")

        # === 3. 班级成员 ===
        _ensure_member(db, class1.id, teacher_wang.id, "teacher")
        _ensure_member(db, class2.id, teacher_li.id, "teacher")
        _ensure_member(db, class1.id, zhangsan.id, "student")
        _ensure_member(db, class1.id, lisi.id, "student")
        _ensure_member(db, class1.id, wangwu.id, "student")
        _ensure_member(db, class2.id, zhaoliu.id, "student")
        print("  ✅ 班级成员已就绪")

        # === 4. 打卡任务 ===
        now = datetime.utcnow()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

        task1 = _ensure_task(
            db,
            class1.id,
            teacher_wang.id,
            "dorm",
            "今晚宿舍安全打卡",
            "确认已安全返回宿舍，并简要记录今日学习情况。",
            today_start + timedelta(hours=-2),
            today_start + timedelta(hours=10),
            is_required=True,
        )

        task2 = _ensure_task(
            db,
            class1.id,
            teacher_wang.id,
            "class",
            "思政课堂学习心得",
            "结合课堂内容，谈谈新时代青年的责任与担当。",
            today_start + timedelta(hours=-4),
            today_start + timedelta(hours=32),
            is_required=True,
        )

        task3 = _ensure_task(
            db,
            class1.id,
            teacher_wang.id,
            "internship",
            "社区实践日报",
            "记录社区志愿服务的工作内容与个人收获。",
            today_start + timedelta(hours=24),
            today_start + timedelta(hours=50),
            is_required=False,
        )

        task4 = _ensure_task(
            db,
            class2.id,
            teacher_li.id,
            "class",
            "中国式现代化课堂讨论",
            "课堂围绕中国式现代化展开讨论，结合专业谈理解。",
            today_start + timedelta(hours=-5),
            today_start + timedelta(hours=25),
            is_required=True,
        )

        task5 = _ensure_task(
            db,
            class2.id,
            teacher_li.id,
            "dorm",
            "晚间宿舍打卡",
            "确认宿舍成员均已安全返回。",
            today_start + timedelta(hours=-1),
            today_start + timedelta(hours=6),
            is_required=True,
        )
        print("  ✅ 打卡任务已就绪")

        # === 5. 打卡记录 ===
        c1 = _ensure_checkin(
            db, task1.id, lisi.id,
            "宿舍成员均已安全返回，今日完成了数据结构课程的复习任务。",
            "pending",
        )
        c2 = _ensure_checkin(
            db, task2.id, zhangsan.id,
            "课堂学习了新时代青年的使命担当，结合计算机专业进行了深入思考和讨论。",
            "approved",
        )
        c3 = _ensure_checkin(
            db, task1.id, wangwu.id,
            "已经安全返回宿舍，今天参与了校园志愿者服务活动，收获颇丰。",
            "pending",
        )
        c4 = _ensure_checkin(
            db, task4.id, zhaoliu.id,
            "课堂围绕中国式现代化展开热烈讨论，我对科技创新的作用有了更深认识。",
            "approved",
        )
        c5 = _ensure_checkin(
            db, task5.id, zhaoliu.id,
            "晚自习结束后按时返回宿舍，完成今日课程复习和预习计划。",
            "approved",
        )
        print("  ✅ 打卡记录已就绪")

        # === 6. 审核流水 ===
        _ensure_review(db, c2.id, teacher_wang.id, "approved", "学习认真，继续保持。")
        _ensure_review(db, c4.id, teacher_li.id, "approved", "讨论参与积极，认识深刻。")
        _ensure_review(db, c5.id, teacher_li.id, "approved", "")
        print("  ✅ 审核流水已就绪")

        db.commit()
        print("🎉 演示数据播种完成！")
        print()
        print("  演示账号 (统一密码 123456):")
        print("    super_admin   - 系统超级管理员")
        print("    admin         - 平台管理员")
        print("    teacher_wang  - 王老师 (计算机2201班)")
        print("    teacher_li    - 李老师 (软件工程2202班)")
        print("    zhangsan      - 张三 (学生)")
        print("    lisi          - 李四 (学生)")
        print("    wangwu        - 王五 (学生)")
        print("    zhaoliu       - 赵六 (学生)")

    except Exception as e:
        db.rollback()
        print(f"❌ 播种失败: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
