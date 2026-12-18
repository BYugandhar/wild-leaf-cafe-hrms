from datetime import datetime, date, time
from decimal import Decimal
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from app.core.config import settings
from app.db.session import Base, engine, get_db, SessionLocal
from app.models import User, Employee, Attendance, Shift, ShiftAssignment, LeaveType, LeaveRequest, Salary, PayrollRun, PayrollItem
from app.security import hash_password, verify_password, create_access_token, current_user, require_roles

Base.metadata.create_all(bind=engine)
app = FastAPI(title=settings.app_name, version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in settings.cors_origins.split(",")], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

def bootstrap():
    db = SessionLocal()
    try:
        if not db.scalar(select(User).where(User.email == settings.bootstrap_admin_email)):
            db.add(User(email=settings.bootstrap_admin_email, password_hash=hash_password(settings.bootstrap_admin_password), role="OWNER"))
            db.commit()
        if not db.scalar(select(LeaveType).limit(1)):
            db.add_all([LeaveType(name="Casual Leave", is_paid=True, annual_quota=12), LeaveType(name="Sick Leave", is_paid=True, annual_quota=6), LeaveType(name="Unpaid Leave", is_paid=False, annual_quota=0)])
            db.commit()
    finally:
        db.close()

bootstrap()

class EmployeeIn(BaseModel):
    employee_code: str
    full_name: str
    phone: str | None = None
    designation: str = "Staff"
    joining_date: date = Field(default_factory=date.today)
    email: EmailStr | None = None
    temporary_password: str | None = None
    role: str = "EMPLOYEE"
    monthly_basic: Decimal = Decimal("0")
    monthly_allowances: Decimal = Decimal("0")

class ShiftIn(BaseModel):
    shift_name: str
    start_time: time
    end_time: time

class AssignShiftIn(BaseModel):
    employee_id: int
    shift_id: int
    shift_date: date

class LeaveIn(BaseModel):
    leave_type_id: int
    start_date: date
    end_date: date
    reason: str | None = None

class PayrollIn(BaseModel):
    month: int = Field(ge=1, le=12)
    year: int = Field(ge=2020, le=2100)
    overtime_by_employee: dict[int, Decimal] = {}
    incentives_by_employee: dict[int, Decimal] = {}
    deductions_by_employee: dict[int, Decimal] = {}

@app.get("/")
def root():
    return {"application": settings.app_name, "status": "running"}

@app.get("/api/health")
def health(db: Session = Depends(get_db)):
    db.execute(select(1))
    return {"status": "healthy", "database": "connected"}

@app.post("/api/auth/login")
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == form.username))
    if not user or not user.is_active or not verify_password(form.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    return {"access_token": create_access_token(user), "token_type": "bearer", "role": user.role, "email": user.email}

@app.get("/api/auth/me")
def me(user: User = Depends(current_user)):
    return {"id": user.id, "email": user.email, "role": user.role}

@app.get("/api/dashboard")
def dashboard(db: Session = Depends(get_db), user: User = Depends(current_user)):
    total = db.scalar(select(func.count(Employee.id)).where(Employee.employment_status == "ACTIVE")) or 0
    today = date.today()
    present = db.scalar(select(func.count(Attendance.id)).where(func.date(Attendance.check_in) == today)) or 0
    pending = db.scalar(select(func.count(LeaveRequest.id)).where(LeaveRequest.status == "PENDING")) or 0
    return {"total_employees": total, "checked_in_today": present, "pending_leaves": pending, "date": today.isoformat()}

@app.get("/api/employees")
def list_employees(db: Session = Depends(get_db), user: User = Depends(current_user)):
    rows = db.scalars(select(Employee).order_by(Employee.full_name)).all()
    return [{"id": e.id, "employee_code": e.employee_code, "full_name": e.full_name, "phone": e.phone, "designation": e.designation, "joining_date": e.joining_date.isoformat(), "employment_status": e.employment_status} for e in rows]

@app.post("/api/employees")
def create_employee(payload: EmployeeIn, db: Session = Depends(get_db), user: User = Depends(require_roles("OWNER", "ADMIN"))):
    if db.scalar(select(Employee).where(Employee.employee_code == payload.employee_code)):
        raise HTTPException(409, "Employee code already exists")
    account = None
    if payload.email:
        if not payload.temporary_password:
            raise HTTPException(400, "temporary_password is required when creating an employee login")
        if db.scalar(select(User).where(User.email == payload.email)):
            raise HTTPException(409, "Email already exists")
        if payload.role not in ("EMPLOYEE", "MANAGER", "ADMIN"):
            raise HTTPException(400, "Invalid employee role")
        account = User(email=payload.email, password_hash=hash_password(payload.temporary_password), role=payload.role)
        db.add(account)
        db.flush()
    employee = Employee(user_id=account.id if account else None, employee_code=payload.employee_code, full_name=payload.full_name, phone=payload.phone, designation=payload.designation, joining_date=payload.joining_date)
    db.add(employee)
    db.flush()
    db.add(Salary(employee_id=employee.id, monthly_basic=payload.monthly_basic, monthly_allowances=payload.monthly_allowances))
    db.commit()
    db.refresh(employee)
    return {"id": employee.id, "employee_code": employee.employee_code, "full_name": employee.full_name}

@app.post("/api/shifts")
def create_shift(payload: ShiftIn, db: Session = Depends(get_db), user: User = Depends(require_roles("OWNER", "ADMIN", "MANAGER"))):
    item = Shift(**payload.model_dump())
    db.add(item); db.commit(); db.refresh(item)
    return {"id": item.id, "shift_name": item.shift_name, "start_time": item.start_time.isoformat(), "end_time": item.end_time.isoformat()}

@app.get("/api/shifts")
def list_shifts(db: Session = Depends(get_db), user: User = Depends(current_user)):
    return [{"id": s.id, "shift_name": s.shift_name, "start_time": s.start_time.isoformat(), "end_time": s.end_time.isoformat()} for s in db.scalars(select(Shift).where(Shift.is_active == True)).all()]

@app.post("/api/shifts/assign")
def assign_shift(payload: AssignShiftIn, db: Session = Depends(get_db), user: User = Depends(require_roles("OWNER", "ADMIN", "MANAGER"))):
    if not db.get(Employee, payload.employee_id) or not db.get(Shift, payload.shift_id):
        raise HTTPException(404, "Employee or shift not found")
    existing = db.scalar(select(ShiftAssignment).where(ShiftAssignment.employee_id == payload.employee_id, ShiftAssignment.shift_date == payload.shift_date))
    if existing:
        existing.shift_id = payload.shift_id
    else:
        db.add(ShiftAssignment(**payload.model_dump()))
    db.commit()
    return {"status": "assigned"}

@app.post("/api/attendance/check-in")
def check_in(lat: float | None = None, lng: float | None = None, db: Session = Depends(get_db), user: User = Depends(current_user)):
    if not user.employee:
        raise HTTPException(400, "This login is not linked to an employee profile")
    emp = user.employee
    open_record = db.scalar(select(Attendance).where(Attendance.employee_id == emp.id, Attendance.check_out == None))
    if open_record:
        raise HTTPException(409, "You already have an open attendance session")
    today = date.today()
    assignment = db.scalar(select(ShiftAssignment).where(ShiftAssignment.employee_id == emp.id, ShiftAssignment.shift_date == today))
    record = Attendance(employee_id=emp.id, shift_assignment_id=assignment.id if assignment else None, check_in=datetime.utcnow(), check_in_lat=lat, check_in_lng=lng)
    db.add(record); db.commit(); db.refresh(record)
    return {"status": "checked_in", "check_in": record.check_in.isoformat()}

@app.post("/api/attendance/check-out")
def check_out(lat: float | None = None, lng: float | None = None, db: Session = Depends(get_db), user: User = Depends(current_user)):
    if not user.employee:
        raise HTTPException(400, "This login is not linked to an employee profile")
    record = db.scalar(select(Attendance).where(Attendance.employee_id == user.employee.id, Attendance.check_out == None).order_by(Attendance.id.desc()))
    if not record:
        raise HTTPException(409, "No open attendance session")
    record.check_out = datetime.utcnow()
    record.check_out_lat = lat
    record.check_out_lng = lng
    db.commit()
    hours = round((record.check_out - record.check_in).total_seconds() / 3600, 2)
    return {"status": "checked_out", "working_hours": hours}

@app.get("/api/attendance")
def attendance_report(day: date | None = None, db: Session = Depends(get_db), user: User = Depends(require_roles("OWNER", "ADMIN", "MANAGER"))):
    day = day or date.today()
    rows = db.scalars(select(Attendance).where(func.date(Attendance.check_in) == day).order_by(Attendance.check_in.desc())).all()
    result = []
    for a in rows:
        emp = db.get(Employee, a.employee_id)
        hours = round((a.check_out - a.check_in).total_seconds()/3600, 2) if a.check_out else None
        result.append({"employee": emp.full_name, "employee_code": emp.employee_code, "check_in": a.check_in.isoformat() if a.check_in else None, "check_out": a.check_out.isoformat() if a.check_out else None, "hours": hours, "status": a.status})
    return result

@app.post("/api/leaves")
def apply_leave(payload: LeaveIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    if not user.employee:
        raise HTTPException(400, "This login is not linked to an employee profile")
    if payload.end_date < payload.start_date:
        raise HTTPException(400, "End date must not be before start date")
    if not db.get(LeaveType, payload.leave_type_id):
        raise HTTPException(404, "Leave type not found")
    item = LeaveRequest(employee_id=user.employee.id, **payload.model_dump())
    db.add(item); db.commit(); db.refresh(item)
    return {"id": item.id, "status": item.status}

@app.get("/api/leaves")
def list_leaves(db: Session = Depends(get_db), user: User = Depends(current_user)):
    query = select(LeaveRequest).order_by(LeaveRequest.created_at.desc())
    if user.role == "EMPLOYEE" and user.employee:
        query = query.where(LeaveRequest.employee_id == user.employee.id)
    rows = db.scalars(query).all()
    return [{"id": x.id, "employee_id": x.employee_id, "leave_type_id": x.leave_type_id, "start_date": x.start_date.isoformat(), "end_date": x.end_date.isoformat(), "reason": x.reason, "status": x.status} for x in rows]

@app.post("/api/leaves/{leave_id}/decision")
def decide_leave(leave_id: int, decision: str, db: Session = Depends(get_db), user: User = Depends(require_roles("OWNER", "ADMIN", "MANAGER"))):
    if decision not in ("APPROVED", "REJECTED"):
        raise HTTPException(400, "decision must be APPROVED or REJECTED")
    item = db.get(LeaveRequest, leave_id)
    if not item:
        raise HTTPException(404, "Leave request not found")
    item.status = decision
    item.approved_by = user.id
    db.commit()
    return {"id": item.id, "status": item.status}

@app.post("/api/payroll/generate")
def generate_payroll(payload: PayrollIn, db: Session = Depends(get_db), user: User = Depends(require_roles("OWNER", "ADMIN"))):
    existing = db.scalar(select(PayrollRun).where(PayrollRun.payroll_month == payload.month, PayrollRun.payroll_year == payload.year))
    if existing and existing.status == "FINALIZED":
        raise HTTPException(409, "Payroll already finalized")
    if existing:
        db.query(PayrollItem).filter(PayrollItem.payroll_run_id == existing.id).delete()
        run = existing
    else:
        run = PayrollRun(payroll_month=payload.month, payroll_year=payload.year, status="DRAFT")
        db.add(run); db.flush()
    employees = db.scalars(select(Employee).where(Employee.employment_status == "ACTIVE")).all()
    for emp in employees:
        salary = emp.salary
        basic = Decimal(str(salary.monthly_basic if salary else 0))
        allowances = Decimal(str(salary.monthly_allowances if salary else 0))
        overtime = payload.overtime_by_employee.get(emp.id, Decimal("0"))
        incentives = payload.incentives_by_employee.get(emp.id, Decimal("0"))
        deductions = payload.deductions_by_employee.get(emp.id, Decimal("0"))
        gross = basic + allowances + overtime + incentives
        net = gross - deductions
        if net < 0:
            raise HTTPException(400, f"Net salary cannot be negative for {emp.full_name}")
        db.add(PayrollItem(payroll_run_id=run.id, employee_id=emp.id, basic=basic, allowances=allowances, overtime=overtime, incentives=incentives, deductions=deductions, gross=gross, net=net))
    db.commit()
    return {"payroll_run_id": run.id, "status": run.status, "employees": len(employees), "message": "Draft payroll generated. Review before finalization."}

@app.get("/api/payroll")
def payroll_runs(db: Session = Depends(get_db), user: User = Depends(require_roles("OWNER", "ADMIN"))):
    runs = db.scalars(select(PayrollRun).order_by(PayrollRun.payroll_year.desc(), PayrollRun.payroll_month.desc())).all()
    return [{"id": r.id, "month": r.payroll_month, "year": r.payroll_year, "status": r.status} for r in runs]

@app.get("/api/payroll/{run_id}")
def payroll_detail(run_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles("OWNER", "ADMIN"))):
    run = db.get(PayrollRun, run_id)
    if not run: raise HTTPException(404, "Payroll run not found")
    items = db.scalars(select(PayrollItem).where(PayrollItem.payroll_run_id == run_id)).all()
    return {"id": run.id, "month": run.payroll_month, "year": run.payroll_year, "status": run.status, "items": [{"employee_id": i.employee_id, "name": db.get(Employee, i.employee_id).full_name, "basic": float(i.basic), "allowances": float(i.allowances), "overtime": float(i.overtime), "incentives": float(i.incentives), "deductions": float(i.deductions), "gross": float(i.gross), "net": float(i.net)} for i in items]}

@app.post("/api/payroll/{run_id}/finalize")
def finalize_payroll(run_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles("OWNER", "ADMIN"))):
    run = db.get(PayrollRun, run_id)
    if not run: raise HTTPException(404, "Payroll run not found")
    if run.status == "FINALIZED": raise HTTPException(409, "Already finalized")
    run.status = "FINALIZED"
    run.created_at = datetime.utcnow()
    db.commit()
    return {"id": run.id, "status": run.status}
