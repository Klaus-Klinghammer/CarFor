from fastapi import HTTPException
from sqlalchemy import text


def load_catalog(connection, make, model, vehicle_id):
    params = {"make": make, "model": model}
    makes = connection.execute(text("SELECT DISTINCT make FROM vehicle ORDER BY make")).scalars().all()
    models = connection.execute(text("""
        SELECT DISTINCT model FROM vehicle WHERE make = :make ORDER BY model
    """), params).scalars().all()
    variants = connection.execute(text("""
        SELECT v.*, t.kind, t.final_drive, t.launch_rpm, t.shift_seconds, t.efficiency,
               (SELECT count(*) FROM gear WHERE transmission_id = t.id) AS gear_count
        FROM vehicle v JOIN transmission t ON v.transmission_id = t.id
        WHERE v.make = :make AND v.model = :model
        ORDER BY v.year, v.trim, v.id
    """), params).mappings().all()

    selected = None
    gears = []
    if vehicle_id is not None:
        selected = next((v for v in variants if v.id == vehicle_id), None)
        if selected is None:
            raise HTTPException(404, "Модификация не найдена для выбранной модели")
        gears = connection.execute(text("""
            SELECT ratio FROM gear WHERE transmission_id = :id ORDER BY number
        """), {"id": selected.transmission_id}).scalars().all()

    return dict(makes=makes, models=models, variants=variants, make=make,
                model=model, selected=selected, gears=gears)
