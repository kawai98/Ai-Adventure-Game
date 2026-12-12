from typing import List, Optional

from pydantic import BaseModel, Field


class StoryOptionLLM(BaseModel):
    text: str = Field(description="текст варианта, отображаемый пользователю")
    nextNode: "StoryNodeLLM" = Field(
        description="следующий узел истории после выбора этого варианта"
    )


class StoryNodeLLM(BaseModel):
    content: str = Field(description="Основное содержание сюжетного узла")
    isEnding: bool = Field(
        default=False, description="Является ли этот узел конечным узлом"
    )
    isWinningEnding: bool = Field(
        default=False, description="Является ли этот узел выигрышным конечным узлом"
    )
    options: Optional[List[StoryOptionLLM]] = Field(
        default=None,
        description="Варианты выбора для этого узла (пусто, если isEnding=True)",
    )


class StoryLLMResponse(BaseModel):
    title: str = Field(description="Название рассказа")
    rootNode: StoryNodeLLM = Field(description="Корневой узел истории")


StoryOptionLLM.model_rebuild()
