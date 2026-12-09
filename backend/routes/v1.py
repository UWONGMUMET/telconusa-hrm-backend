from fastapi import APIRouter

from modules.departments.router import router as departments_router
from modules.departments.router import job_router
from modules.employees.router import work_area_router, employee_router
from modules.recruitment.router import router as applicants_router
from modules.employment.router import router as employment_router
from modules.access.router import router as access_router
from modules.attendance.router import router as shifts_router
from modules.attendance.router import shift_schedules_router as shifts_schedule_router
from modules.leave.router import router as leave_router
from modules.overtime.router import router as overtime_router
from modules.approvals.router import router as approvals_router
from modules.certificates.router import router as certificates_router
from modules.performance.router import router as performance_router
from modules.discipline.router import router as discipline_router
from modules.event_logs.router import router as event_logs_router
from modules.payroll.router import router as payroll_router
from modules.payroll.router import salary_components_router

router = APIRouter(prefix="/api/v1")
router.include_router(departments_router)
router.include_router(job_router)
router.include_router(work_area_router)
router.include_router(employee_router)
router.include_router(applicants_router)
router.include_router(employment_router)
router.include_router(access_router)
router.include_router(shifts_router)
router.include_router(shifts_schedule_router)
router.include_router(leave_router)
router.include_router(overtime_router)
router.include_router(approvals_router)
router.include_router(certificates_router)
router.include_router(performance_router)
router.include_router(discipline_router)
router.include_router(event_logs_router)
router.include_router(payroll_router)
router.include_router(salary_components_router)