from fastapi import APIRouter
from app.models import LossRecord
from app.database import get_clickhouse_client

router = APIRouter(prefix="/training", tags=["Журнал функций потерь (ClickHouse)"])

@router.post("/loss", summary="Сохранить значение функции потерь")
async def log_loss(record: LossRecord):
    """Запись одного шага обучения."""
    client = get_clickhouse_client()
    client.insert(
        "training_loss",
        [[record.experiment_id, record.step, record.loss]],
        column_names=["experiment_id", "step", "loss"],
    )
    return {"status": "logged"}


@router.get("/experiments/{experiment_id}/loss", summary="Получить результаты эксперимента")
async def get_loss_curve(experiment_id):
    """Loss-кривая для эксперимента."""
    client = get_clickhouse_client()
    result = client.query(
        "SELECT step, loss FROM training_loss "
        "WHERE experiment_id = %(id)s ORDER BY step",
        parameters={"id": experiment_id},
    )
    return [{"step": row[0], "loss": row[1]} for row in result.result_rows]

@router.get("/experiments", summary="Получить идентификаторы экспериментов")
async def get_experiment_ids():
    """Различные идентификаторы экспериментов."""
    client = get_clickhouse_client()
    result = client.query(
        "SELECT DISTINCT experiment_id FROM training_loss",
    )
    return [{"experiment_id": row[0]} for row in result.result_rows]

@router.get("/experiments/{experiment_id}/stats")
def loss_stats(experiment_id: str):
    client = get_clickhouse_client()
    try:
        result = client.query("""
            SELECT count(), avgOrNull(loss), minOrNull(loss), maxOrNull(loss)
            FROM training_loss
            WHERE experiment_id = %(id)s
        """, parameters={"id": experiment_id})
        count, mean, low, high = result.result_rows[0]
        return {"count": count, "avg": mean, "min": low, "max": high}