from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class StoryOptionLLM(BaseModel):
    text: str = Field(description="текст варианта, отображаемый пользователю")
    nextNode: Dict[str, Any] = Field(
        description="содержимое следующего узла и его параметры"
    )


class StoryNodeLLM(BaseModel):
    content: str = Field(description="Основное содержание сюжетного узла")
    isEnding: bool = Field(description="Является ли этот узел конечным узлом")
    isWinningEnding: bool = Field(
        description="Является ли этот узел выигрышным конечным узлом"
    )
    options: Optional[List[StoryOptionLLM]] = Field(
        default=None, description="Параметры для этого узла"
    )


class StoryLLMResponse(BaseModel):
    title: str = Field(description="Название рассказа")
    rootNode: StoryNodeLLM = Field(description="Корневой узел истории")
