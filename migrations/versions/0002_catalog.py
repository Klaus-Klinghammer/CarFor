"""Add two US-market Mazda MX-5 Sport variants."""

from alembic import op
import sqlalchemy as sa


revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

BROCHURE = (
    "https://www.mazdausa.com/siteassets/pdf/brochures/2021/mx-5-miata/"
    "2021-mx-5-miata-brochure.pdf#page=21"
)


def upgrade():
    transmissions = op.create_table(
        "transmission",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("kind", sa.String, nullable=False),
        sa.Column("final_drive", sa.Float, nullable=False),
        sa.Column("launch_rpm", sa.Integer, nullable=False),
        sa.Column("shift_seconds", sa.Float, nullable=False),
        sa.Column("efficiency", sa.Float, nullable=False),
    )
    gears = op.create_table(
        "gear",
        sa.Column("transmission_id", sa.Integer, sa.ForeignKey("transmission.id"), primary_key=True),
        sa.Column("number", sa.Integer, primary_key=True),
        sa.Column("ratio", sa.Float, nullable=False),
    )
    vehicles = op.create_table(
        "vehicle",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("make", sa.String, nullable=False),
        sa.Column("model", sa.String, nullable=False),
        sa.Column("year", sa.Integer, nullable=False),
        sa.Column("market", sa.String, nullable=False),
        sa.Column("trim", sa.String, nullable=False),
        sa.Column("engine", sa.String, nullable=False),
        sa.Column("drive", sa.String, nullable=False),
        sa.Column("engine_power_kw", sa.Float, nullable=False),
        sa.Column("curb_mass_kg", sa.Float, nullable=False),
        sa.Column("transmission_id", sa.Integer, sa.ForeignKey("transmission.id"), nullable=False),
        sa.Column("source_url", sa.String, nullable=False),
    )
    # Launch rpm, shift time and efficiency are model assumptions.
    op.bulk_insert(transmissions, [
        dict(id=1, kind="МКПП", final_drive=2.866, launch_rpm=3000, shift_seconds=0.4, efficiency=0.90),
        dict(id=2, kind="АКПП", final_drive=3.583, launch_rpm=2200, shift_seconds=0.25, efficiency=0.85),
    ])
    for transmission_id, ratios in [
        (1, [5.087, 2.991, 2.035, 1.594, 1.286, 1.000]),
        (2, [3.538, 2.060, 1.404, 1.000, 0.713, 0.582]),
    ]:
        op.bulk_insert(gears, [
            dict(transmission_id=transmission_id, number=i, ratio=ratio)
            for i, ratio in enumerate(ratios, start=1)
        ])

    # The US brochure reports mechanical horsepower and pounds.
    for transmission_id, mass_lb in [(1, 2341), (2, 2403)]:
        op.bulk_insert(vehicles, [dict(
            id=transmission_id, make="Mazda", model="MX-5 Miata", year=2021,
            market="США", trim="Sport", engine="Skyactiv-G 2.0", drive="Задний",
            engine_power_kw=round(181 * 0.745699872, 3),
            curb_mass_kg=round(mass_lb * 0.45359237, 3),
            transmission_id=transmission_id, source_url=BROCHURE,
        )])


def downgrade():
    op.drop_table("vehicle")
    op.drop_table("gear")
    op.drop_table("transmission")
