from pydantic import BaseModel
from typing import List
from pydantic import BaseModel, Field


class UserRegistration(BaseModel):
    username: str
    email: str
    password: str
    role: str


class UserLogin(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    role: str


class ChatHistory(BaseModel):
    user_id: str
    query: str
    response: str


class ChatHistoryResponse(BaseModel):
    chat_session_id: str
    user_id: str
    queries: List[str]
    responses: List[str]
    created_at: str


class BuildVectorRequest(BaseModel):
    file_name: str = Field(...,
                           description="File Name")


class GradeDocuments(BaseModel):
    """Binary score for relevance check on retrieved documents."""
    binary_score: bool = Field(
        description="Documents are relevant to the question, 'True' or 'False'. Boolean response"
    )


class HealthQueryRequest(BaseModel):
    chat_session_id: str = None
    query: str = Field(description="Ask health query")


class AddDoctorRequest(BaseModel):
    doctor_id: str
    doctor_name: str = Field(description="Name of the Doctor")
    doctor_contact: str = Field(description="Contact NUmber of the Doctor")
    doctor_specialization: str = Field(
        description="Specialization details of the Doctor")


class DeleteDoctorRequest(BaseModel):
    doctor_id: str
