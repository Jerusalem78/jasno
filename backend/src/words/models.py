from core.database import Base, intpk, created_at_type, updated_at_type
from core.enums import PartOfSpeechEnum
from sqlalchemy.orm import mapped_column, Mapped

class WordOrm(Base):
    __tablename__ = "words"

    id: Mapped[intpk]
    word: Mapped[str]                 
    translation: Mapped[str]          
    transcription: Mapped[str | None] 
    part_of_speech: Mapped[PartOfSpeechEnum | None]
    example: Mapped[str | None]       
    example_translation: Mapped[str | None]
    created_at: Mapped[created_at_type]
    updated_at: Mapped[updated_at_type]
