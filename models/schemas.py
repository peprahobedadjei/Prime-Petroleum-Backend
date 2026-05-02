# models/schemas.py
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from enum import Enum


# ── Auth ──────────────────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    full_name: str
    role: str = "engineer"  # engineer | manager | student | investor


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    full_name: str
    email: str


# ── AI Chat ───────────────────────────────────────────────────────────────────

class ChatMode(str, Enum):
    education = "education"
    business = "business"


class ChatMessage(BaseModel):
    role: str       # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str
    mode: ChatMode
    history: List[ChatMessage] = []


class ChatResponse(BaseModel):
    reply: str
    mode: ChatMode


# ── YouTube ───────────────────────────────────────────────────────────────────

class VideoItem(BaseModel):
    video_id: str
    title: str
    description: str
    thumbnail: str
    channel: str
    published_at: str


class VideoSearchResponse(BaseModel):
    videos: List[VideoItem]
    query_used: str


# ── Simulation ────────────────────────────────────────────────────────────────

class SimulationInput(BaseModel):
    porosity: float = Field(0.2, ge=0.01, le=0.5, description="Fraction 0–0.5")
    permeability: float = Field(100.0, ge=0.1, le=10000.0, description="milli-Darcy")
    initial_pressure: float = Field(250.0, ge=10.0, le=1000.0, description="bar")
    water_saturation: float = Field(0.2, ge=0.0, le=1.0)
    oil_viscosity: float = Field(2.0, ge=0.1, le=100.0, description="cP")
    water_viscosity: float = Field(1.0, ge=0.1, le=10.0, description="cP")
    time_steps: int = Field(20, ge=5, le=100)
    grid_size: int = Field(20, ge=5, le=50)


class SimulationResult(BaseModel):
    time_days: List[float]
    oil_production: List[float]
    water_cut: List[float]
    pressure_map: List[List[float]]
    saturation_map: List[List[float]]
    recovery_factor: float
    breakthrough_day: Optional[float]


# ── Document Q&A ──────────────────────────────────────────────────────────────

class DocumentQARequest(BaseModel):
    question: str
    mode: ChatMode


class DocumentQAResponse(BaseModel):
    answer: str
    source_preview: str


# ── Business ──────────────────────────────────────────────────────────────────

class CompanyProfile(BaseModel):
    company_name: str
    sector: str
    country: str
    description: str
    contact_email: EmailStr
    website: Optional[str] = None


class CompanyResponse(CompanyProfile):
    id: str
    user_id: str
    created_at: str
