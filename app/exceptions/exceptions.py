class WorkForceException(Exception):
    status_code = 400

class ValidationException(WorkForceException):
    pass

class EmployeeNotFoundException(WorkForceException):
    status_code = 404

class DuplicateRecordException(WorkForceException):
    status_code = 409

class DatabaseException(WorkForceException):
    status_code = 500

class PayrollException(WorkForceException):
    status_code = 409

class UnauthorizedException(WorkForceException):
    status_code = 401
