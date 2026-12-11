from pydantic import BaseModel, EmailStr, Field, field_validator


class EmployeeInput(BaseModel):
    employee_code: str = Field(min_length=2, max_length=30)
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: str
    mobile_number: str | None = None
    date_of_birth: str | None = None
    address: str | None = None
    department_id: int
    designation_id: int
    employment_type: str = "Permanent"
    joining_date: str
    work_location: str | None = None
    employee_status: str = "Active"
    skills: str | None = None
    total_experience: float = 0
    remarks: str | None = None
    basic_salary: float = Field(ge=0)
    hra: float = Field(default=0, ge=0)
    allowances: float = Field(default=0, ge=0)
    incentives: float = Field(default=0, ge=0)
    deductions: float = Field(default=0, ge=0)

    @field_validator("email")
    @classmethod
    def email_format(cls, value: str) -> str:
        if "@" not in value or "." not in value.rsplit("@", 1)[1]:
            raise ValueError("Enter a valid email address.")
        return value.strip().lower()

    @field_validator("mobile_number")
    @classmethod
    def mobile_format(cls, value: str | None) -> str | None:
        if value is not None:
            digits = "".join(ch for ch in value if ch.isdigit())
            if len(digits) not in (10, 12):
                raise ValueError("Mobile number must contain 10 or 12 digits.")
        return value
