import asyncio
import datetime
import re
import time

import aiohttp

from monitor.serializers import MonitoringResult, WebsiteSetting
from monitor.utils import logger

from .worker import Worker


class WebsiteWorker(Worker):
    def __init__(
        self, settings: WebsiteSetting, queue: asyncio.Queue, name: str = "BaseWorker"
    ):
        super().__init__(period=settings.period, name=name)
        self._url = str(settings.url)
        self._regexp = re.compile(settings.regexp) if settings.regexp else None
        self._queue = queue

    async def task(self):
        result = await self._check_website_status()
        logger.debug("Monitoring result for %s: %s", self._url, result.model_dump())
        try:
            self._queue.put_nowait(result)
        except asyncio.QueueFull as error:
            logger.error("Queue overflow! %s: %s", error.__class__.__name__, error)

    async def _check_website_status(self) -> MonitoringResult:
        timestamp = datetime.datetime.now(tz=datetime.UTC)
        start_time = time.time()
        status_code, text = await self._get_url_status()
        response_time = time.time() - start_time
        regexp_match = await self._parse_by_regexp(text)
        return MonitoringResult(
            url=self._url,
            timestamp=timestamp,
            status_code=status_code,
            response_time=response_time,
            regexp_match=regexp_match,
        )

    async def _get_url_status(self) -> tuple[int, str]:
        async with aiohttp.ClientSession() as session:
            try:
                # timeout for cases when site doesn't respond for too long
                async with session.get(
                    self._url, timeout=aiohttp.ClientTimeout(total=self._period)
                ) as response:
                    status_code = response.status
                    text = await response.text()
                    return status_code, text
            except (TimeoutError, aiohttp.ClientConnectionError) as error:
                logger.error(
                    "Failed to get status for %s. %s: %s",
                    self._url,
                    error.__class__.__name__,
                    error,
                )
                # assume that connection error is not our fault, but the error log should give a clue
                return 500, ""

    async def _parse_by_regexp(self, text) -> bool | None:
        if not self._regexp:
            return None
        loop = asyncio.get_running_loop()

        # in case there are some heavy calculations
        match = await loop.run_in_executor(None, self._regexp.search, text)
        return match is not None
