from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

PriorityType = Literal["low", "medium", "high"]


class TaskBase(BaseModel):
    title: str = Field(..., min_length=2, max_length=100, description="Название задачи")
    description: str = Field(..., min_length=3, max_length=300, description="Описание задачи")
    priority: PriorityType = Field("medium", description="Приоритет")
    completed: bool = Field(False, description="Статус выполнения")


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=2, max_length=100)
    description: Optional[str] = Field(None, min_length=3, max_length=300)
    priority: Optional[PriorityType] = None
    completed: Optional[bool] = None


class Task(TaskBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
