from sqlalchemy.orm import Session
from models import Locker, Package
from schemas import PackageCreate
from datetime import datetime, timedelta


class RuleAgent:
    """规则式智能体：封装条件匹配、冲突消解与决策执行"""

    def __init__(self, db: Session):
        self.db = db
        self.rule_log = []  # 记录规则触发过程（便于论文展示可解释性）

    def _evaluate_rules(self, pkg: PackageCreate) -> Locker:
        size_priority = {"S": 1, "M": 2, "L": 3}
        target_rank = size_priority.get(pkg.size, 2)
        priority_weight = 10 if pkg.user_type == "staff" else 5  # 规则1：身份优先级

        candidates = self.db.query(Locker).filter(Locker.status == "empty").all()
        if not candidates:
            return None

        best_locker, best_score = None, -1

        for locker in candidates:
            score = 0
            locker_rank = size_priority.get(locker.size_type, 2)

            # 规则2：尺寸匹配优先（精确匹配 > 向上兼容 > 拒绝）
            if locker_rank == target_rank:
                score += 20
                self.rule_log.append("Rule[SizeMatch]: Exact fit +20")
            elif locker_rank > target_rank:
                score += 10
                self.rule_log.append("Rule[SizeMatch]: Upward fit +10")
            else:
                continue

            # 规则3：优先级加权
            score += priority_weight
            self.rule_log.append(f"Rule[Priority]: {pkg.user_type} +{priority_weight}")

            if score > best_score:
                best_score = score
                best_locker = locker

        return best_locker

    def schedule(self, pkg_data: PackageCreate) -> dict:
        pkg = Package(user_type=pkg_data.user_type, size=pkg_data.size, status="pending")
        self.db.add(pkg)
        self.db.flush()

        locker = self._evaluate_rules(pkg_data)
        if not locker:
            self.db.rollback()
            return {"status": "failed", "message": "柜位已满"}

        # 执行决策
        locker.status = "occupied"
        locker.package_id = pkg.id
        pkg.status = "stored"
        pkg.locker_id = locker.id
        self.db.commit()
        return {"status": "success", "locker_id": locker.id, "package_id": pkg.id}

    def check_overdue(self, hours: int = 24):
        limit = datetime.utcnow() - timedelta(hours=hours)
        overdue_pkgs = self.db.query(Package).filter(
            Package.status == "stored", Package.created_at < limit
        ).all()
        for pkg in overdue_pkgs:
            locker = self.db.query(Locker).get(pkg.locker_id)
            if locker: locker.status = "overdue"
        self.db.commit()
        return {"overdue_count": len(overdue_pkgs)}
