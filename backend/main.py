from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import update
from database import engine, SessionLocal, Base
from schemas import *
import models
import csv
import io
from datetime import datetime, timedelta
from typing import Optional
import hashlib
import jwt
import os
from contextlib import asynccontextmanager

SECRET_KEY = "campus_locker_secret_key_2024"
ALGORITHM = "HS256"

def seed_data():
    db = SessionLocal()

    # 创建60个柜子 (S:01-20, M:21-40, L:41-60)
    if db.query(models.Locker).count() == 0:
        lockers = []
        # 小柜子 S (01-20)
        for i in range(1, 21):
            code = f"S{i:02d}"
            lockers.append(models.Locker(code=code, size_type="S", status="empty"))
        # 中柜子 M (21-40)
        for i in range(1, 21):
            code = f"M{i:02d}"
            lockers.append(models.Locker(code=code, size_type="M", status="empty"))
        # 大柜子 L (41-60)
        for i in range(1, 21):
            code = f"L{i:02d}"
            lockers.append(models.Locker(code=code, size_type="L", status="empty"))
        db.add_all(lockers)
        db.commit()

    # 创建管理员账号
    admin = db.query(models.User).filter(models.User.username == "admin").first()
    if not admin:
        hashed_password = hashlib.md5("admin123".encode()).hexdigest()
        admin = models.User(
            username="admin",
            password=hashed_password,
            name="管理员",
            user_id="admin001",
            status="approved"
        )
        db.add(admin)
        db.commit()

    db.close()


def allocate_locker(db: Session, item_size: str) -> models.Locker:
    """
    智能调度算法（原子更新版）
    S尺寸物品 -> S型柜子
    M尺寸物品 -> M型柜子
    L尺寸物品 -> L型柜子
    使用原子UPDATE操作 + 立即刷新，确保并发安全
    """
    # 清除所有缓存
    db.expire_all()

    # 先查询一个空闲柜子的ID
    locker = db.query(models.Locker).filter(
        models.Locker.size_type == item_size,
        models.Locker.status == "empty"
    ).first()

    if not locker:
        raise HTTPException(status_code=400, detail=f"没有可用的{item_size}型柜子")

    # 记录柜子ID
    locker_id = locker.id

    # 立即更新状态
    db.execute(
        update(models.Locker)
        .where(models.Locker.id == locker_id)
        .values(status="occupied")
    )

    # 提交当前事务
    db.commit()

    # 清除缓存，确保后续查询获取最新数据
    db.expire_all()

    # 重新查询该柜子并返回
    allocated_locker = db.query(models.Locker).filter(
        models.Locker.id == locker_id
    ).first()

    return allocated_locker

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时执行初始化
    Base.metadata.create_all(bind=engine)
    seed_data()
    yield
    # 关闭时清理资源（如果需要）

app = FastAPI(title="CampusLockerAgent", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

def create_access_token(data: dict):
    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except:
        return None

def get_current_user(token: str, db: Session):
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="无效的token")
    user_id = payload.get("user_id")
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="用户不存在")
    return user

# 用户认证相关接口
@app.post("/register", response_model=UserOut)
def register(user: UserCreate, db: Session = Depends(get_db)):
    # 检查用户名是否已存在
    if db.query(models.User).filter(models.User.username == user.username).first():
        raise HTTPException(status_code=400, detail="用户名已存在")
    
    # 检查用户编号是否已存在
    if db.query(models.User).filter(models.User.user_id == user.user_id).first():
        raise HTTPException(status_code=400, detail="用户编号已存在")
    
    hashed_password = hashlib.md5(user.password.encode()).hexdigest()
    db_user = models.User(
        username=user.username,
        password=hashed_password,
        name=user.name,
        user_id=user.user_id,
        phone=user.phone,
        status="pending"
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    hashed_password = hashlib.md5(user.password.encode()).hexdigest()
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    
    if not db_user or db_user.password != hashed_password:
        raise HTTPException(status_code=400, detail="用户名或密码错误")
    
    if db_user.status != "approved" and db_user.username != "admin":
        raise HTTPException(status_code=400, detail="账号未通过审批")
    
    token_data = {"user_id": db_user.id, "username": db_user.username}
    access_token = create_access_token(token_data)
    
    user_type = "admin" if db_user.username == "admin" else "user"
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user_type=user_type,
        user_id=db_user.id
    )

# 用户管理接口
@app.get("/users/pending", response_model=list[UserOut])
def get_pending_users(db: Session = Depends(get_db)):
    return db.query(models.User).filter(models.User.status == "pending").all()

@app.get("/users", response_model=list[UserOut])
def get_all_users(db: Session = Depends(get_db)):
    return db.query(models.User).all()

@app.put("/users/{user_id}/status")
def update_user_status(user_id: int, status_update: UserStatusUpdate, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    user.status = status_update.status
    db.commit()
    return {"message": "用户状态更新成功"}

# 柜子管理接口
@app.get("/lockers", response_model=list[LockerOut])
def get_lockers(db: Session = Depends(get_db)):
    return db.query(models.Locker).all()

# 物品管理接口
@app.post("/items", response_model=ItemOut)
def store_item(item: ItemCreate, db: Session = Depends(get_db)):
    # 获取物品大小，默认M
    item_size = item.size if hasattr(item, 'size') and item.size else "M"

    # 检查用户是否存在且已审批
    user = db.query(models.User).filter(models.User.id == item.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    if user.status != "approved" and user.username != "admin":
        raise HTTPException(status_code=400, detail="用户未通过审批")

    # 分配柜子：手动指定或自动调度
    if item.locker_id:
        locker = db.query(models.Locker).filter(models.Locker.id == item.locker_id).first()
        if not locker:
            raise HTTPException(status_code=404, detail="柜子不存在")
        if locker.status != "empty":
            raise HTTPException(status_code=400, detail="柜子已被占用")
    else:
        # 使用智能调度算法自动分配
        locker = allocate_locker(db, item_size)

    # 创建物品记录
    db_item = models.Item(
        name=item.name,
        size=item_size,
        locker_id=locker.id,
        user_id=item.user_id,
        status="stored"
    )
    db.add(db_item)

    # 更新柜子状态
    locker.status = "occupied"

    db.commit()
    db.refresh(db_item)

    # 发送消息给用户
    message = models.Message(
        user_id=item.user_id,
        title="物品存入通知",
        content=f"管理员已将【{item.name}】（{item_size}型）存入【{locker.code}】，存入时间【{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}】。"
    )
    db.add(message)
    db.commit()
    
    return db_item

@app.get("/items/user/{user_id}", response_model=list[ItemOut])
def get_user_items(user_id: int, db: Session = Depends(get_db)):
    return db.query(models.Item).filter(
        models.Item.user_id == user_id,
        models.Item.status == "stored"
    ).all()

@app.post("/items/{item_id}/retrieve")
def retrieve_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="物品不存在")
    
    if item.status != "stored":
        raise HTTPException(status_code=400, detail="物品已被取出")
    
    locker = db.query(models.Locker).filter(models.Locker.id == item.locker_id).first()
    
    # 更新物品状态
    item.status = "retrieved"
    item.retrieved_at = datetime.now()
    
    # 更新柜子状态
    locker.status = "empty"
    
    db.commit()
    
    # 发送消息给用户
    message = models.Message(
        user_id=item.user_id,
        title="物品取出通知",
        content=f"您已取出【{item.name}】（柜子【{locker.code}】），取出时间【{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}】。"
    )
    db.add(message)
    db.commit()
    
    return {"message": "物品取出成功"}

@app.post("/items/{item_id}/force-retrieve")
def force_retrieve_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="物品不存在")
    
    if item.status != "stored":
        raise HTTPException(status_code=400, detail="物品已被取出")
    
    locker = db.query(models.Locker).filter(models.Locker.id == item.locker_id).first()
    
    # 更新物品状态
    item.status = "forced_retrieved"
    item.retrieved_at = datetime.now()
    
    # 更新柜子状态
    locker.status = "empty"
    
    db.commit()
    
    # 发送消息给用户
    message = models.Message(
        user_id=item.user_id,
        title="物品强制取出通知",
        content=f"管理员已将您的【{item.name}】从【{locker.code}】强制取出（滞留处理）。"
    )
    db.add(message)
    db.commit()
    
    return {"message": "物品强制取出成功"}

# 获取所有物品（管理员用）
@app.get("/items/all")
def get_all_items(db: Session = Depends(get_db)):
    items = db.query(models.Item).order_by(models.Item.stored_at.desc()).all()

    result = []
    for item in items:
        user = db.query(models.User).filter(models.User.id == item.user_id).first()
        locker = db.query(models.Locker).filter(models.Locker.id == item.locker_id).first()

        result.append({
            "item_id": item.id,
            "name": item.name,
            "size": item.size,
            "locker_id": item.locker_id,
            "locker_code": locker.code if locker else "未知",
            "user_id": item.user_id,
            "user_name": user.name if user else "未知",
            "stored_at": item.stored_at.strftime("%Y-%m-%d %H:%M:%S") if item.stored_at else "",
            "retrieved_at": item.retrieved_at.strftime("%Y-%m-%d %H:%M:%S") if item.retrieved_at else "",
            "status": item.status
        })

    return result

# 消息管理接口
@app.get("/messages/user/{user_id}", response_model=list[MessageOut])
def get_user_messages(user_id: int, db: Session = Depends(get_db)):
    return db.query(models.Message).filter(models.Message.user_id == user_id).order_by(models.Message.sent_at.desc()).all()

@app.put("/messages/{message_id}/read")
def mark_message_read(message_id: int, db: Session = Depends(get_db)):
    message = db.query(models.Message).filter(models.Message.id == message_id).first()
    if not message:
        raise HTTPException(status_code=404, detail="消息不存在")
    
    message.is_read = True
    db.commit()
    return {"message": "消息已标记为已读"}

@app.get("/messages/user/{user_id}/unread-count")
def get_unread_message_count(user_id: int, db: Session = Depends(get_db)):
    count = db.query(models.Message).filter(
        models.Message.user_id == user_id,
        models.Message.is_read == False
    ).count()
    return {"unread_count": count}

# 滞留物品管理接口
@app.get("/items/overdue")
def get_overdue_items(db: Session = Depends(get_db)):
    overdue_time = datetime.now() - timedelta(hours=72)
    items = db.query(models.Item).filter(
        models.Item.status == "stored",
        models.Item.stored_at <= overdue_time
    ).all()
    
    result = []
    for item in items:
        user = db.query(models.User).filter(models.User.id == item.user_id).first()
        locker = db.query(models.Locker).filter(models.Locker.id == item.locker_id).first()
        overdue_duration = datetime.now() - item.stored_at
        
        result.append({
            "item_id": item.id,
            "item_name": item.name,
            "locker_code": locker.code,
            "user_name": user.name,
            "stored_at": item.stored_at,
            "overdue_hours": int(overdue_duration.total_seconds() / 3600)
        })
    
    return result

@app.post("/items/{item_id}/send-reminder")
def send_overdue_reminder(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="物品不存在")
    
    if item.status != "stored":
        raise HTTPException(status_code=400, detail="物品已被取出")
    
    # 发送滞留提醒消息
    message = models.Message(
        user_id=item.user_id,
        title="滞留物品提醒",
        content=f"您的【{item.name}】已滞留超过72小时，请尽快取走。"
    )
    db.add(message)
    db.commit()
    
    return {"message": "滞留提醒发送成功"}

# CSV导入用户接口
@app.post("/users/import-csv")
def import_users_from_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="请上传CSV文件")
    
    content = file.file.read().decode('utf-8')
    csv_reader = csv.DictReader(io.StringIO(content))
    
    success_count = 0
    failed_count = 0
    failed_rows = []
    
    for row_num, row in enumerate(csv_reader, 2):  # 从第2行开始（跳过标题）
        try:
            # 检查必需字段
            if not row.get('姓名') or not row.get('编号'):
                failed_rows.append({"row": row_num, "reason": "缺少姓名或编号"})
                failed_count += 1
                continue
            
            # 生成用户名和密码
            username = row.get('用户名') or f"user{row['编号']}"
            password = row.get('密码') or "123456"
            
            # 检查用户名是否已存在
            if db.query(models.User).filter(models.User.username == username).first():
                failed_rows.append({"row": row_num, "reason": "用户名已存在"})
                failed_count += 1
                continue
            
            # 检查用户编号是否已存在
            if db.query(models.User).filter(models.User.user_id == row['编号']).first():
                failed_rows.append({"row": row_num, "reason": "用户编号已存在"})
                failed_count += 1
                continue
            
            # 创建用户
            hashed_password = hashlib.md5(password.encode()).hexdigest()
            user = models.User(
                username=username,
                password=hashed_password,
                name=row['姓名'],
                user_id=row['编号'],
                phone=row.get('手机号'),
                status="approved"  # 导入的用户默认已审批
            )
            db.add(user)
            success_count += 1
            
        except Exception as e:
            failed_rows.append({"row": row_num, "reason": str(e)})
            failed_count += 1
    
    db.commit()
    
    return CSVImportResult(
        total=success_count + failed_count,
        success=success_count,
        failed=failed_count,
        failed_rows=failed_rows
    )

# CSV批量导入物品接口（支持智能调度）
@app.post("/items/import-csv")
def import_items_from_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="请上传CSV文件")

    content = file.file.read().decode('utf-8')
    csv_reader = csv.DictReader(io.StringIO(content))

    success_count = 0
    failed_count = 0
    failed_rows = []
    allocated_items = []

    for row_num, row in enumerate(csv_reader, 2):  # 从第2行开始（跳过标题）
        try:
            # 检查必需字段
            if not row.get('物品名称') or not row.get('用户编号'):
                failed_rows.append({"row": row_num, "reason": "缺少物品名称或用户编号"})
                failed_count += 1
                continue

            # 获取物品大小，默认M
            item_size = row.get('尺寸') or row.get('大小') or "M"
            item_size = item_size.upper()
            if item_size not in ["S", "M", "L"]:
                item_size = "M"

            # 查找用户
            user = db.query(models.User).filter(models.User.user_id == row['用户编号']).first()
            if not user:
                failed_rows.append({"row": row_num, "reason": f"用户编号【{row['用户编号']}】不存在"})
                failed_count += 1
                continue

            if user.status != "approved":
                failed_rows.append({"row": row_num, "reason": f"用户【{user.name}】未通过审批"})
                failed_count += 1
                continue

            # 使用智能调度算法分配柜子（每次都重新查询确保获取最新空闲柜子）
            locker = allocate_locker(db, item_size)

            # 创建物品记录
            item = models.Item(
                name=row['物品名称'],
                size=item_size,
                locker_id=locker.id,
                user_id=user.id,
                status="stored"
            )
            db.add(item)

            # 更新柜子状态
            locker.status = "occupied"

            # 发送消息给用户
            message = models.Message(
                user_id=user.id,
                title="物品存入通知",
                content=f"管理员已将【{row['物品名称']}】（{item_size}型）存入【{locker.code}】，存入时间【{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}】。"
            )
            db.add(message)

            # 立即提交，确保柜子状态更新
            db.commit()

            # 刷新会话，清除缓存
            db.expire_all()

            # 刷新分配结果
            allocated_items.append({
                "物品名称": row['物品名称'],
                "尺寸": item_size,
                "柜子编号": locker.code,
                "用户": user.name
            })

            success_count += 1

        except HTTPException as e:
            db.rollback()
            failed_rows.append({"row": row_num, "reason": str(e.detail)})
            failed_count += 1
        except Exception as e:
            db.rollback()
            failed_rows.append({"row": row_num, "reason": str(e)})
            failed_count += 1

    return {
        "total": success_count + failed_count,
        "success": success_count,
        "failed": failed_count,
        "failed_rows": failed_rows,
        "allocated_items": allocated_items
    }

@app.post("/agent/check-overdue")
def check_overdue(db: Session = Depends(get_db)):
    from backend.agent import RuleAgent
    return RuleAgent(db).check_overdue(hours=24)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8001, reload=True)
