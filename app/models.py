from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, Any


class LossRecord(BaseModel):
    """Контракт для записи одного шага обучения."""
    experiment_id: str = Field(..., description="ID эксперимента")
    step: int = Field(..., ge=0, description="Номер шага")
    loss: float = Field(..., ge=0, description="Значение loss")

class Experiment(BaseModel):
    """Конфигурация эксперимента (для ArangoDB).
    
    Гибкая схема: hyperparameters — вложенный JSON, структура зависит от типа эксперимента.
    """
    name: str = Field(..., examples=["Llama-2 Zero-shot v1"])
    researcher: str = Field(..., examples=["ivanov@uni.ru"])
    model: str = Field(..., examples=["meta-llama/Llama-2-7b"])
    hyperparameters: Optional[Dict[str, Any]] = Field(
        None,
        description="Гиперпараметры эксперимента (структура зависит от типа)",
        examples=[{"learning_rate": 0.0001, "epochs": 3, "batch_size": 16}],
    )

class ValidationLoss(BaseModel):
    experiment_id: str = Field(pattern=r"^[a-zA-Z0-9_:-]{1,254}$")
    step: int = Field(ge=0, le=4294967295)
    loss: float = Field(ge=0, allow_inf_nan=False)


class Dataset(BaseModel):
    name: str = Field(min_length=1, max_length=128)
    rows: int = Field(ge=0)