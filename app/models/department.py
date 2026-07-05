from sqlmodel import Field, SQLModel

class DepartmentInfo(SQLModel, table=True):
    __tablename__ = 'department_info'

    id: int | None = Field(None, primary_key=True)
    name: str
    location: str | None = Field(None, sa_column_kwargs={"comment": "部门地址"})