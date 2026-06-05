"""create tasks table

Revision ID: b9a06e59b852
Revises: 
Create Date: 2026-06-05 22:39:34.603863

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b9a06e59b852'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'tasks',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('description', sa.String(length=1000), nullable=True),
        sa.Column('city', sa.String(length=100), nullable=False),
        sa.Column('is_completed', sa.Boolean(), nullable=False, server_default='f'),
        sa.Column('weather_cache', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_tasks_id', 'id')
    )


def downgrade() -> None:
    op.drop_table('tasks')
