from dotenv import load_dotenv
import os

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy import text

from app.models import EmployeeInfo

import asyncio

load_dotenv()
db_user = os.getenv("DB_USER")
db_password = os.getenv("DB_PASSWORD")
db_host = os.getenv("DB_HOST")
db_port = os.getenv("DB_PORT")
db_name = os.getenv("DB_NAME")


# 1. 使用 mysql+aiomysql 异步驱动协议
DATABASE_URL = f"mysql+aiomysql://{db_user}:{db_password}@127.0.0.1:{db_port}/{db_name}"

# 2. 创建异步引擎
async_engine = create_async_engine(
    DATABASE_URL,
    echo=True,            # 开启控制台 SQL 日志输出，方便调试
    future=True,          # 启用 SQLAlchemy 2.0 风格的 API
    pool_pre_ping=True  # 每次从连接池取出连接时进行 ping，防止连接失效
)

# 3. 创建异步会话生成器
AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False  # 防止 commit 后对象属性失效
)

# 方式 B：上下文管理器自动控制事务（离开 with 块时自动 commit，抛出异常自动 rollback）
async def auto_transaction_example():
    async with AsyncSessionLocal() as session:
        # 执行 DML 等操作
        # 1. 查询多行数据（使用命名参数绑定 :age_limit 防止 SQL 注入）
        query_stmt = text("SELECT id, name, age, salary, dept_id FROM employee_info")
        responses = await session.exec(query_stmt, params={})
        responses = responses.mappings().all()
        employees = [EmployeeInfo(**r) for r in responses]
        # 离开此 with 块时，若无异常会自动 commit；若有异常会自动 rollback
        return employees

# 值返回部分字段
async def get_employee_info():
    async with AsyncSessionLocal() as session:
        query_stmt = text("SELECT id, name, age FROM employee_info where salary > :salary")
        responses = await session.exec(query_stmt, params={'salary': 10000})
        responses = responses.mappings().all()
        return responses

async def main():
    try:
        # employees = await auto_transaction_example()
        employees = await get_employee_info()
        print("\n--- 查询结果 ---")
        for e in employees:
            print(e)
    finally:
        # 5. 修正：在单次运行的脚本结束前，优雅释放引擎连接池，避免抛出 Event loop closed 警告
        print("正在释放连接池...")
        await async_engine.dispose()

if __name__ == "__main__":
    asyncio.run(main())

