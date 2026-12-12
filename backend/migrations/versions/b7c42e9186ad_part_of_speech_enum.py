"""Change word part of speech to enum.

Revision ID: b7c42e9186ad
Revises: a31c9e72f4d0
Create Date: 2026-12-12
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "b7c42e9186ad"
down_revision: Union[str, Sequence[str], None] = "a31c9e72f4d0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


part_of_speech_enum = postgresql.ENUM(
    "NOUN",
    "VERB",
    "ADJECTIVE",
    "ADVERB",
    "PRONOUN",
    "PREPOSITION",
    "CONJUNCTION",
    "ARTICLE",
    "DETERMINER",
    "NUMERAL",
    "INTERJECTION",
    "PARTICLE",
    "AUXILIARY_VERB",
    "OTHER",
    name="partofspeechenum",
)


def upgrade() -> None:
    part_of_speech_enum.create(op.get_bind(), checkfirst=True)
    op.alter_column(
        "words",
        "part_of_speech",
        type_=part_of_speech_enum,
        postgresql_using=(
            "CASE WHEN part_of_speech IS NULL THEN NULL ELSE "
            "CASE lower(part_of_speech) "
            "WHEN 'noun' THEN 'NOUN' "
            "WHEN 'verb' THEN 'VERB' "
            "WHEN 'adjective' THEN 'ADJECTIVE' "
            "WHEN 'adverb' THEN 'ADVERB' "
            "WHEN 'pronoun' THEN 'PRONOUN' "
            "WHEN 'preposition' THEN 'PREPOSITION' "
            "WHEN 'conjunction' THEN 'CONJUNCTION' "
            "WHEN 'article' THEN 'ARTICLE' "
            "WHEN 'determiner' THEN 'DETERMINER' "
            "WHEN 'numeral' THEN 'NUMERAL' "
            "WHEN 'interjection' THEN 'INTERJECTION' "
            "WHEN 'particle' THEN 'PARTICLE' "
            "WHEN 'auxiliary_verb' THEN 'AUXILIARY_VERB' "
            "ELSE 'OTHER' END END::partofspeechenum"
        ),
    )


def downgrade() -> None:
    op.alter_column(
        "words",
        "part_of_speech",
        type_=sa.String(),
        postgresql_using="part_of_speech::text",
    )
    part_of_speech_enum.drop(op.get_bind(), checkfirst=True)
