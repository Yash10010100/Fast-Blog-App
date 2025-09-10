class ApiError:
    statuscode=400
    message=""
    success=False

    def __init__(self, statuscode, message):
        self.statuscode = statuscode
        self.message = message