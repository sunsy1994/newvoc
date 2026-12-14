from __future__ import annotations

from io import BytesIO
from urllib.parse import quote

import pandas as pd
from fastapi.responses import StreamingResponse

EXPORT_LIMIT = 100_000


def excel_response(dataframe: pd.DataFrame, filename: str) -> StreamingResponse:
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        dataframe.to_excel(writer, sheet_name="data", index=False)
    buffer.seek(0)
    encoded_filename = quote(filename)
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}"},
    )


def payload_to_dataframe(payload: dict) -> pd.DataFrame:
    column_labels = {column["key"]: column["label"] for column in payload.get("columns", [])}
    rows = payload.get("rows", [])
    dataframe = pd.DataFrame(rows)
    if dataframe.empty:
        return pd.DataFrame(columns=list(column_labels.values()))
    ordered_keys = [column["key"] for column in payload.get("columns", []) if column["key"] in dataframe.columns]
    dataframe = dataframe[ordered_keys]
    return dataframe.rename(columns=column_labels)
