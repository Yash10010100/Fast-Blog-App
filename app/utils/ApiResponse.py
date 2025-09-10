import json

class ApiResponse:
    status=200
    data=None
    message=""
    success=True

    def __init__(self, status, message, data):
        self.status=status
        self.message=message
        self.data=data
        self.success=status<400

    def to_dict(self):
        dict = {"status": self.status,"message": self.message,"data": self.data,"success": self.success}
        return dict
    
def create_response(status, message, data):
    obj=ApiResponse(status, message, data)
    return json.dumps(obj.to_dict())