"""Create core tables: expenses, attendance, bills, votes, companies."""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0002_create_tables'
down_revision = '0001_initial'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'expenses',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('politician_id', sa.Integer(), sa.ForeignKey('politicians.id'), nullable=False, index=True),
        sa.Column('data_documento', sa.Date(), nullable=True),
        sa.Column('ano', sa.Integer(), nullable=True),
        sa.Column('mes', sa.Integer(), nullable=True),
        sa.Column('categoria', sa.String(length=128), nullable=True),
        sa.Column('fornecedor', sa.String(length=256), nullable=True),
        sa.Column('cnpj', sa.String(length=20), nullable=True),
        sa.Column('valor', sa.Numeric(18, 2), nullable=False),
        sa.Column('documento_url', sa.String(length=1024), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
    )

    op.create_table(
        'attendance',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('politician_id', sa.Integer(), sa.ForeignKey('politicians.id'), nullable=False, index=True),
        sa.Column('data', sa.Date(), nullable=False),
        sa.Column('situacao', sa.String(length=64), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
    )

    op.create_table(
        'bills',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('politician_id', sa.Integer(), sa.ForeignKey('politicians.id'), nullable=False, index=True),
        sa.Column('numero', sa.String(length=64), nullable=True),
        sa.Column('ano', sa.Integer(), nullable=True),
        sa.Column('tipo', sa.String(length=64), nullable=True),
        sa.Column('ementa', sa.String(length=1024), nullable=True),
        sa.Column('descricao', sa.Text(), nullable=True),
        sa.Column('status', sa.String(length=64), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
    )

    op.create_table(
        'votes',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('politician_id', sa.Integer(), sa.ForeignKey('politicians.id'), nullable=False, index=True),
        sa.Column('projeto', sa.String(length=256), nullable=True),
        sa.Column('voto', sa.String(length=64), nullable=True),
        sa.Column('data', sa.Date(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
    )

    op.create_table(
        'companies',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('nome', sa.String(length=512), nullable=False),
        sa.Column('cnpj', sa.String(length=20), nullable=True),
        sa.Column('cidade', sa.String(length=128), nullable=True),
        sa.Column('estado', sa.String(length=2), nullable=True),
        sa.Column('atividade_principal', sa.String(length=256), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
    )


def downgrade():
    op.drop_table('companies')
    op.drop_table('votes')
    op.drop_table('bills')
    op.drop_table('attendance')
    op.drop_table('expenses')
