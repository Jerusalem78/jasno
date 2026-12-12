import enum


class LangEnum(enum.Enum):

    EN = "en"
    RU = "ru"

class LevelEnum(enum.Enum):
    A1 = "A1"
    A2 = "A2"
    B1 = "B1"
    B2 = "B2"
    C1 = "C1"
    C2 = "C2"

class UserRole(enum.Enum):
    STUDENT = "student"
    ADMIN = "admin"

class TaskType(enum.Enum):
    TRANSLATION = "translation"
    MULTIPLE_CHOICE = "multiple_choice"
    LISTENING = "listening"
    FILL_GAP = "fill_gap"


class PartOfSpeechEnum(enum.Enum):
    NOUN = "noun"
    VERB = "verb"
    ADJECTIVE = "adjective"
    ADVERB = "adverb"
    PRONOUN = "pronoun"
    PREPOSITION = "preposition"
    CONJUNCTION = "conjunction"
    ARTICLE = "article"
    DETERMINER = "determiner"
    NUMERAL = "numeral"
    INTERJECTION = "interjection"
    PARTICLE = "particle"
    AUXILIARY_VERB = "auxiliary_verb"
    OTHER = "other"


class WordLearningStatus(enum.Enum):
    UNKNOWN = "unknown"
    LEARNING = "learning"
    REPETITION = "repetition"
    LEARNED = "learned"


class LessonProgressStatus(enum.Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
