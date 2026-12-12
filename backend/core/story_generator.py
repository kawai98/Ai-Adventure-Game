from turtle import title

from dotenv import load_dotenv
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from sqlalchemy.orm import Session
from sqlalchemy.sql.schema import HasSchemaAttr

from core.models import StoryLLMResponse, StoryNodeLLM
from core.prompts import STORY_PROMPT
from models.story import Story, StoryNode

load_dotenv()


class StoryGenerator:
    @classmethod
    def __get_llm(cls):
        return ChatGroq(
            model="openai/gpt-oss-120b",
            temperature=0.7,
            max_tokens=8192,
        )

    @classmethod
    def generate_story(
        cls, db: Session, session_id: str, theme: str = "fantasy"
    ) -> Story | None:
        llm = cls.__get_llm()
        story_parser = PydanticOutputParser(pydantic_object=StoryLLMResponse)
        prompt = ChatPromptTemplate.from_messages(
            [("system", STORY_PROMPT), ("human", f"Создай историю по теме: {theme}")]
        ).partial(format_instructions=story_parser.get_format_instructions())

        raw_response = llm.invoke(prompt.invoke({}))

        response_text = raw_response
        if hasattr(raw_response, "content"):
            response_text = raw_response.content

        if not isinstance(response_text, str):
            response_text = str(response_text)

        story_structure = story_parser.parse(response_text)
        story_db = Story(title=story_structure.title, session_id=session_id)
        db.add(story_db)
        db.flush()

        root_node_data = story_structure.rootNode

        cls._process_story_node(db, story_db.id, root_node_data, is_root=True)

        if isinstance(root_node_data, dict):
            root_node_data = StoryNodeLLM.model_validate(root_node_data)

        db.commit()
        return story_db

    @classmethod
    def _process_story_node(
        cls, db: Session, story_id: int, node_data: StoryNodeLLM, is_root: bool = False
    ) -> StoryNode:
        node = StoryNode(
            story_id=story_id,
            content=node_data.content,
            is_root=is_root,
            is_ending=node_data.isEnding if hasattr(node_data, "content") else False,
            is_winning_ending=node_data.isWinningEnding
            if hasattr(node_data, "isWinningEnding")
            else False,
            options=[],
        )
        db.add(node)
        db.flush()

        if not node.is_ending and (hasattr(node_data, "options") and node_data.options):
            options_list = []
            for option_data in node_data.options:
                next_node = option_data.nextNode

                if isinstance(next_node, dict):
                    next_node = StoryNodeLLM.model_validate(next_node)

                child_node = cls._process_story_node(db, story_id, next_node, False)

                options_list.append(
                    {"text": option_data.text, "node_id": child_node.id}
                )
            node.options = options_list

        db.flush()
        return node
