import enum
from datetime import datetime, date, time
from sqlalchemy import String, Boolean, DateTime, Date, Time, ForeignKey, Numeric, Text, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base

class Role(str, enum.Enum):
    OWNER = "OWNER"
    ADMIN = "ADMIN"
    MANAGER = "MANAGER"
    EMPLOYEE = "EMPLOYEE"

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(30), default=Role.EMPLOYEE.value)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    employee: Mapped["Employee"] = relationship(back_populates="user", uselist=False)

class Employee(Base):
    __tablename__ = "employees"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), unique=True, nullable=True)
    employee_code: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(150))
    phone: Mapped[str | None] = mapped_column(String(30), nullable=True)
    designation: Mapped[str] = mapped_column(String(100), default="Staff")
    joining_date: Mapped[date] = mapped_column(Date, default=date.today)
    employment_status: Mapped[str] = mapped_column(String(20), default="ACTIVE")
    user: Mapped[User | None] = relationship(back_populates="employee")
    salary: Mapped["Salary"] = relationship(back_populates="employee", uselist=False)

class Shift(Base):
    __tablename__ = "shifts"
    id: Mapped[int] = mapped_column(primary_key=True)
    shift_name: Mapped[str] = mapped_column(String(60))
    start_time: Mapped[time] = mapped_column(Time)
    end_time: Mapped[time] = mapped_column(Time)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

class ShiftAssignment(Base):
    __tablename__ = "shift_assignments"
    __table_args__ = (UniqueConstraint("employee_id", "shift_date", name="uq_employee_shift_date"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"))
    shift_id: Mapped[int] = mapped_column(ForeignKey("shifts.id"))
    shift_date: Mapped[date] = mapped_column(Date)

class Attendance(Base):
    __tablename__ = "attendance"
    id: Mapped[int] = mapped_column(primary_key=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"), index=True)
    shift_assignment_id: Mapped[int | None] = mapped_column(ForeignKey("shift_assignments.id"), nullable=True)
    check_in: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    check_out: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    check_in_lat: Mapped[float | None] = mapped_column(Numeric(10,7), nullable=True)
    check_in_lng: Mapped[float | None] = mapped_column(Numeric(10,7), nullable=True)
    check_out_lat: Mapped[float | None] = mapped_column(Numeric(10,7), nullable=True)
    check_out_lng: Mapped[float | None] = mapped_column(Numeric(10,7), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="PRESENT")
    remarks: Mapped[str | None] = mapped_column(Text, nullable=True)

class LeaveType(Base):
    __tablename__ = "leave_types"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(60), unique=True)
    is_paid: Mapped[bool] = mapped_column(Boolean, default=True)
    annual_quota: Mapped[float] = mapped_column(Numeric(6,2), default=0)

class LeaveRequest(Base):
    __tablename__ = "leave_requests"
    id: Mapped[int] = mapped_column(primary_key=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"), index=True)
    leave_type_id: Mapped[int] = mapped_column(ForeignKey("leave_types.id"))
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date] = mapped_column(Date)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="PENDING")
    approved_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class Salary(Base):
    __tablename__ = "salaries"
    id: Mapped[int] = mapped_column(primary_key=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"), unique=True)
    monthly_basic: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    monthly_allowances: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    employee: Mapped[Employee] = relationship(back_populates="salary")

class PayrollRun(Base):
    __tablename__ = "payroll_runs"
    id: Mapped[int] = mapped_column(primary_key=True)
    payroll_month: Mapped[int] = mapped_column(Integer)
    payroll_year: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20), default="DRAFT")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    __table_args__ = (UniqueConstraint("payroll_month", "payroll_year", name="uq_payroll_period"),)

class PayrollItem(Base):
    __tablename__ = "payroll_items"
    id: Mapped[int] = mapped_column(primary_key=True)
    payroll_run_id: Mapped[int] = mapped_column(ForeignKey("payroll_runs.id"))
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"))
    basic: Mapped[float] = mapped_column(Numeric(12,2))
    allowances: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    overtime: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    incentives: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    deductions: Mapped[float] = mapped_column(Numeric(12,2), default=0)
    gross: Mapped[float] = mapped_column(Numeric(12,2))
    net: Mapped[float] = mapped_column(Numeric(12,2))
    __table_args__ = (UniqueConstraint("payroll_run_id", "employee_id", name="uq_payroll_employee"),)

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    action: Mapped[str] = mapped_column(String(100))
    entity: Mapped[str] = mapped_column(String(100))
    entity_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    details: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
