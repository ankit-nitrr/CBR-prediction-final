"""Pydantic schemas for FastAPI request validation and responses."""

from typing import Dict, Optional
from pydantic import BaseModel, Field, model_validator


class SoilInputRequest(BaseModel):
    region: Optional[str] = Field(default="Central India", description="Geographical region")
    state: Optional[str] = Field(default="Chhattisgarh", description="Indian state")
    soil_type: Optional[str] = Field(default="Lateritic / Residual", description="Geological soil type")
    soil_classification: Optional[str] = Field(default="SC (Clayey Sand)", description="USCS / ISCS class")
    compaction_method: Optional[str] = Field(default="Heavy", description="Compaction method (Heavy/Light)")
    is_experimental: float = Field(default=1.0, description="1.0 = Experimental lab domain, 0.0 = Indian Regional Master domain")
    is_non_plastic: bool = Field(default=False, description="True if soil is Non-Plastic (NP)")

    # Grain-size distribution (%)
    gravel_pct: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    sand_pct: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    fines_pct: Optional[float] = Field(default=None, ge=0.0, le=100.0)

    # Atterberg limits (%)
    LL: Optional[float] = Field(default=None, ge=0.0, le=120.0)
    PL: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    PI: Optional[float] = Field(default=None, ge=0.0, le=100.0)

    # Compaction characteristics
    MDD: Optional[float] = Field(default=None, ge=1.0, le=2.6, description="Maximum Dry Density (g/cm3)")
    OMC: Optional[float] = Field(default=None, ge=1.0, le=50.0, description="Optimum Moisture Content (%)")

    @model_validator(mode="after")
    def validate_geotechnical_consistency(self):
        if self.is_non_plastic:
            self.LL = 0.0
            self.PL = 0.0
            self.PI = 0.0
        else:
            if self.LL is not None and self.PL is not None:
                if self.LL < self.PL:
                    raise ValueError("Liquid Limit (LL) must be greater than or equal to Plastic Limit (PL).")
                if self.PI is None:
                    self.PI = round(self.LL - self.PL, 3)

        if self.gravel_pct is not None and self.sand_pct is not None and self.fines_pct is not None:
            total = self.gravel_pct + self.sand_pct + self.fines_pct
            if abs(total - 100.0) > 1.5:
                raise ValueError(
                    f"Grain-size fractions (Gravel + Sand + Fines = {total:.1f}%) must sum to 100% (±1.5%)."
                )
        return self


class RecommendTestRequest(BaseModel):
    soil: SoilInputRequest
    alpha: float = Field(default=0.40, ge=0.0, le=1.0)
    beta: float = Field(default=0.35, ge=0.0, le=1.0)
    gamma: float = Field(default=0.25, ge=0.0, le=1.0)


class UpdatePredictionRequest(BaseModel):
    initial_soil: SoilInputRequest
    new_measurements: Dict[str, Optional[float]] = Field(
        default_factory=dict,
        description="Newly measured laboratory features, e.g. fines_pct, sand_pct, gravel_pct, LL, PL, PI, MDD, OMC"
    )
