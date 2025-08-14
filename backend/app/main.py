import os, json, re, hashlib, datetime
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import Dict, Any, Optional, List

from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.orm import sessionmaker, declarative_base

# --- Config ---
API_TITLE = "Openbiz Udyam API"
API_VERSION = "1.0.0"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE_DIR)
SCHEMA_PATH = os.path.join(ROOT, "schema", "udyam_steps_1_2.json")

DATABASE_URL = os.environ.get("DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'data', 'app.db')}")
os.makedirs(os.path.join(BASE_DIR, "data"), exist_ok=True)

engine = create_engine(DATABASE_URL, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
Base = declarative_base()

# --- Models ---
class Applicant(Base):
    __tablename__ = "applicants"
    id = Column(Integer, primary_key=True, index=True)
    aadhaar_hash = Column(String(128), nullable=True)
    name = Column(String(100), nullable=True)
    pan = Column(String(20), nullable=True)
    org_name = Column(String(200), nullable=True)
    pincode = Column(String(10), nullable=True)
    state = Column(String(100), nullable=True)
    city = Column(String(100), nullable=True)
    mobile = Column(String(20), nullable=True)
    email = Column(String(200), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

Base.metadata.create_all(bind=engine)

# --- App ---
app = FastAPI(title=API_TITLE, version=API_VERSION)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Load Schema ---
def load_schema() -> Dict[str, Any]:
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

SCHEMA = load_schema()

# --- Validators ---
PAN_RE = re.compile(r"^[A-Za-z]{5}[0-9]{4}[A-Za-z]{1}$")
AADHAAR_RE = re.compile(r"^[0-9]{12}$")
OTP_RE = re.compile(r"^[0-9]{6}$")
MOBILE_RE = re.compile(r"^[6-9][0-9]{9}$")

def validate_step(step: int, data: Dict[str, Any]) -> Dict[str, str]:
    errors: Dict[str, str] = {}
    if step == 1:
        if "aadhaar" in data and not AADHAAR_RE.fullmatch(str(data.get("aadhaar", ""))):
            errors["aadhaar"] = "Aadhaar must be 12 digits"
        if "name" in data and not re.fullmatch(r"^[A-Za-z ]{3,50}$", str(data.get("name", ""))):
            errors["name"] = "Name must be 3-50 letters/spaces"
        if "otp" in data and not OTP_RE.fullmatch(str(data.get("otp", ""))):
            errors["otp"] = "OTP must be 6 digits"
        if not data.get("consent"):
            errors["consent"] = "Consent is required"
    elif step == 2:
        if "pan" in data and not PAN_RE.fullmatch(str(data.get("pan", ""))):
            errors["pan"] = "Invalid PAN format"
        if "pincode" in data and not re.fullmatch(r"^[1-9][0-9]{5}$", str(data.get("pincode", ""))):
            errors["pincode"] = "PIN must be 6 digits (cannot start with 0)"
        if "mobile" in data and not MOBILE_RE.fullmatch(str(data.get("mobile", ""))):
            errors["mobile"] = "Invalid Indian mobile number"
        if "email" in data:
            try:
                EmailStr.validate(data["email"])
            except Exception:
                errors["email"] = "Invalid email"
    else:
        errors["step"] = "Unknown step"
    return errors

# --- Pydantic models ---
class ValidatePayload(BaseModel):
    step: int
    data: Dict[str, Any]

class SubmitPayload(BaseModel):
    step1: Dict[str, Any]
    step2: Dict[str, Any]

# --- Routes ---
@app.get("/schema")
def get_schema():
    # Reload to pick up scraper changes without restart
    try:
        return load_schema()
    except Exception as e:
        raise HTTPException(500, f"Failed to load schema: {e}")

@app.post("/validate")
def post_validate(payload: ValidatePayload):
    errors = validate_step(payload.step, payload.data)
    return {"ok": len(errors) == 0, "errors": errors}

@app.post("/submit")
def post_submit(payload: SubmitPayload):
    # Validate both steps
    e1 = validate_step(1, payload.step1)
    e2 = validate_step(2, payload.step2)
    if e1 or e2:
        return {"ok": False, "errors": {"step1": e1, "step2": e2}}

    # Persist
    with SessionLocal() as db:
        aadhaar_raw = str(payload.step1.get("aadhaar", ""))
        aadhaar_hash = hashlib.sha256(aadhaar_raw.encode()).hexdigest() if aadhaar_raw else None
        rec = Applicant(
            aadhaar_hash=aadhaar_hash,
            name=payload.step1.get("name"),
            pan=payload.step2.get("pan"),
            org_name=payload.step2.get("org_name"),
            pincode=payload.step2.get("pincode"),
            state=payload.step2.get("state"),
            city=payload.step2.get("city"),
            mobile=payload.step2.get("mobile"),
            email=payload.step2.get("email"),
        )
        db.add(rec)
        db.commit()
        db.refresh(rec)
        return {"ok": True, "id": rec.id, "created_at": rec.created_at.isoformat()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
