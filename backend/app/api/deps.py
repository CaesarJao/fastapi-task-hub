from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models import User

# HTTPBearer 是 FastAPI 内置的“提取 Bearer Token 工具”：
# 它会自动读取请求头里的 Authorization: Bearer <token>，把 "Bearer" 和后面的 <token> 拆开。
# auto_error=False 表示：如果请求头没带 Token，先别直接报错，而是返回 None 让我们在下面自定义中文 401 提示
bearer_scheme = HTTPBearer(auto_error=False)


# -> User 是 Python 的返回值类型标注，提示编辑器“这个函数最终会返回一个 User 对象”
def get_current_user(
    # Depends(bearer_scheme) 会先执行上面的 HTTPBearer，把结果塞进 credentials；
    # HTTPAuthorizationCredentials | None 表示它的类型可能是凭证对象，也可能是 None（未传 Token 时）
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    # 依赖可以嵌套：get_current_user 自己又依赖 get_db 拿到数据库会话 db
    db: Session = Depends(get_db),
) -> User:
    # 1. 如果前端请求头根本没带 Authorization: Bearer xxx，直接拦下报 401
    if not credentials:
        raise HTTPException(status_code=401, detail="未登录或缺少 Token")

    # credentials 对象有两个属性：.scheme（值为 "Bearer"）和 .credentials（值为真正的 JWT 字符串）
    # 2. 用密钥验签并解出里面的 user_id
    user_id = decode_access_token(credentials.credentials)
    if not user_id:
        raise HTTPException(status_code=401, detail="Token 无效或已过期")

    # 3. db.get(模型类, 主键值) 是 SQLAlchemy 2.0 按主键查单条记录的快捷写法
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=401, detail="用户不存在")

    # 校验全部通过，把查出来的 User 对象交还给具体的接口函数（如 /me、/items）使用
    return user