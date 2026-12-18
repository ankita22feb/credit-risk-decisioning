"""
main.py - the API ("door") for the credit decision system.
Run from the project folder:   uvicorn api.main:app --reload
Then open:                     http://127.0.0.1:8000/docs
"""
import os
import sys
from typing import Any, Dict, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
from predict import CreditDecider  # noqa: E402

app = FastAPI(
    title="Credit Risk Decisioning API",
    version="1.0",
    description="Send a loan application → risk %, decision, responsible offer (never more than asked, "
                "EMI ≤ 50% of income) and top reasons. Clues not given are filled with typical values.",
)
decider = CreditDecider()          # load the model once, when the server starts


class Application(BaseModel):
    # Required: the loan request and income
    AMT_CREDIT: float = Field(..., gt=0, description="Requested loan amount")
    AMT_ANNUITY: float = Field(..., gt=0, description="Monthly instalment (EMI) for the requested loan")
    AMT_INCOME_TOTAL: float = Field(..., gt=0, description="Income")
    # Optional: the most important clues (leave out → typical value)
    AMT_GOODS_PRICE: Optional[float] = Field(None, gt=0, description="Price of goods bought with the loan")
    AGE_YEARS: Optional[float] = Field(None, ge=18, le=100)
    EMPLOYED_YEARS: Optional[float] = Field(None, ge=0, le=60)
    EXT_SOURCE_1: Optional[float] = Field(None, ge=0, le=1, description="Outside credit score 1 (0-1)")
    EXT_SOURCE_2: Optional[float] = Field(None, ge=0, le=1, description="Outside credit score 2 (0-1)")
    EXT_SOURCE_3: Optional[float] = Field(None, ge=0, le=1, description="Outside credit score 3 (0-1)")
    NAME_CONTRACT_TYPE: Optional[str] = Field(None, description="'Cash loans' or 'Revolving loans'")
    NAME_INCOME_TYPE: Optional[str] = None
    NAME_EDUCATION_TYPE: Optional[str] = None
    OCCUPATION_TYPE: Optional[str] = None
    INST_MAX_DAYS_LATE_6M: Optional[float] = Field(None, ge=0, description="Worst EMI delay in last 6 months (days)")
    BUR_N_OPENED_12M: Optional[float] = Field(None, ge=0, description="Outside loans opened in last 12 months")
    PREV_N_REFUSED_12M: Optional[float] = Field(None, ge=0, description="Applications refused in last 12 months")
    # Any other model clue, by its exact name
    other_clues: Dict[str, Any] = Field(default_factory=dict, description="Other model clues by exact name")

    model_config = {"json_schema_extra": {"example": {
        "AMT_CREDIT": 500000, "AMT_ANNUITY": 25000, "AMT_INCOME_TOTAL": 180000, "AMT_GOODS_PRICE": 450000,
        "AGE_YEARS": 35, "EMPLOYED_YEARS": 6, "EXT_SOURCE_2": 0.6, "EXT_SOURCE_3": 0.5,
        "NAME_CONTRACT_TYPE": "Cash loans", "INST_MAX_DAYS_LATE_6M": 0, "other_clues": {}}}}


@app.get("/health")
def health():
    return {"status": "ok", "model_version": decider.cfg["model_version"],
            "engine_version": decider.cfg["engine_version"]}


@app.post("/decide")
def decide(application: Application):
    data = application.model_dump(exclude_none=True)
    extra = data.pop("other_clues", {})
    unknown = [k for k in extra if k not in decider.features]
    if unknown:
        raise HTTPException(status_code=422, detail=f"Unknown clue names: {unknown}")
    return decider.decide({**data, **extra})