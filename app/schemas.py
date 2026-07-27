from pydantic import BaseModel

class LoginRequest(BaseModel):
    role: str
    username: str
    password: str

class ClassResponse(BaseModel):
    id: int
    class_name: str

    model_config = {
        "from_attributes":True
    }

class CreateClassRequest(BaseModel):
    class_name: str

class StudentResponse(BaseModel):
    id:int
    roll_no: int
    full_name: str

class CreateStudentRequest(BaseModel):
    full_name: str
    roll_no: int
    username: str
    password: str

class UpdateStudentRequest(BaseModel):
    full_name: str
    roll_no: int
    username: str

class TeacherResponse(BaseModel):
    id: int
    username: str
    full_name: str
    classes: list[str]
    subjects: list[str]

class CreateTeacherRequest(BaseModel):
    full_name: str
    username: str
    password: str

    classes: list[int]