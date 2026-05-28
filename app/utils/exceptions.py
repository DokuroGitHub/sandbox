class AppException(Exception):
    status_code = 500
    message = "Internal Server Error"

    def __init__(self, message=None, status_code=None):
        self.status_code = (
            status_code if status_code is not None else type(self).status_code
        )
        self.message = message or type(self).message
        super().__init__(self.message)


class BadRequestException(AppException):
    status_code = 400
    message = "Bad Request"


class NotFoundException(AppException):
    status_code = 404
    message = "Not Found"


class RequestTimeoutException(AppException):
    status_code = 408
    message = "Request Timeout"


class ConflictException(AppException):
    status_code = 409
    message = "Conflict"


class UnsupportedMediaTypeException(AppException):
    status_code = 415
    message = "Unsupported Media Type"


class NotImplementedErrorException(AppException):
    status_code = 501
    message = "Not Implemented"


class BadGatewayException(AppException):
    status_code = 502
    message = "Bad Gateway"


class ServiceUnavailableException(AppException):
    status_code = 503
    message = "Service Unavailable"


class GatewayTimeoutException(AppException):
    status_code = 504
    message = "Gateway Timeout"
