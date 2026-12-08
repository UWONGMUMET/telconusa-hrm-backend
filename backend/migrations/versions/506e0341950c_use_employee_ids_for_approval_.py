"""Use employee IDs for approval delegations

Revision ID: 506e0341950c
Revises: 7df9fbeb375c
Create Date: 2026-12-07 16:33:10.752528

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '506e0341950c'
down_revision: Union[str, Sequence[str], None] = '7df9fbeb375c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    table_name = "approval_delegations"

    for column in ("delegator_id", "delegate_id"):
        constraint_name = f"{table_name}_{column}_fkey"

        op.drop_constraint(constraint_name, table_name, type_="foreignkey")
        op.alter_column(
            table_name,
            column,
            existing_type=sa.Integer(),
            type_=sa.Text(),
            postgresql_using=f"{column}::text"
        )
        op.execute(f"""
            UPDATE approval_delegations AS delegation
            SET {column} = account.employee_id
            FROM users AS account
            WHERE delegation.{column} = account.id::text
        """)
        op.create_foreign_key(
            constraint_name,
            table_name,
            "employees",
            [column],
            ["id"]
        )


def downgrade() -> None:
    raise NotImplementedError(
        "Employee IDs cannot always be converted back to user IDs."
    )
