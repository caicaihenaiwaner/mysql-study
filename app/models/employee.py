from sqlmodel import Field, SQLModel

class EmployeeInfo(SQLModel, table=True):
    __tablename__ = 'employee_info'

    id: int | None = Field(None, primary_key=True)
    name: str
    age: str
    salary: float | None
    dept_id: int | None