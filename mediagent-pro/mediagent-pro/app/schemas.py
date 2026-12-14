from pydantic import BaseModel, Field
from typing import Literal

class NoteRequest(BaseModel):
    note_type: Literal["outpatient","inpatient","discharge"]
    patient_context: dict[str,str] = Field(default_factory=dict)
    chief_complaint: str = ""
    present_illness: str = ""
    past_history: str = ""
    medication_history: str = ""
    allergy_history: str = ""
    family_history: str = ""
    social_history: str = ""
    vitals: str = ""
    physical_exam: str = ""
    tests: str = ""
    assessment: str = ""
    plan: str = ""
    hospital_course: str = ""
    discharge_condition: str = ""
    follow_up: str = ""

class PolicySearchRequest(BaseModel):
    query: str = Field(min_length=2,max_length=500)
    region: str = "全国"
    category: str = "综合"
    top_k: int = Field(default=8,ge=1,le=20)

class PolicyImportRequest(BaseModel):
    filename: str
    content: str = Field(min_length=10,max_length=200000)
    region: str = "国家级"
    source_url: str = ""
    published_date: str = ""
    effective_date: str = ""
