from datetime import datetime

import pydantic


class MonitoringResult(pydantic.BaseModel):
    url: str
    timestamp: datetime
    status_code: int
    response_time: float
    regexp_match: bool | None
