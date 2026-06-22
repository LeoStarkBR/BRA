"""Initial migration - create politicians table."""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'politicians',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('nome', sa.String(length=256), nullable=False),
        sa.Column('nome_civil', sa.String(length=256), nullable=True),
        sa.Column('partido', sa.String(length=50), nullable=True),
        sa.Column('estado', sa.String(length=2), nullable=True),
        sa.Column('sexo', sa.String(length=10), nullable=True),
        sa.Column('foto_url', sa.String(length=1024), nullable=True),
        sa.Column('data_nascimento', sa.Date(), nullable=True),
        sa.Column('escolaridade', sa.String(length=128), nullable=True),
        sa.Column('profissao', sa.String(length=256), nullable=True),
        sa.Column('patrimonio', sa.Numeric(18, 2), nullable=True),
        sa.Column('url_oficial', sa.String(length=1024), nullable=True),
        sa.Column('mandato_inicio', sa.Date(), nullable=True),
        sa.Column('mandato_fim', sa.Date(), nullable=True),
        sa.Column('ativo', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
    )


def downgrade():
    op.drop_table('politicians')
