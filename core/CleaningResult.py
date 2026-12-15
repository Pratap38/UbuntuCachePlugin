
from dataclasses import dataclass
from enum import Enum


class CleaningStatus(Enum):

    SUCCESS = "success"

    PARTIAL = "partial"

    FAILED = "failed"

    NOTHING_TO_CLEAN = "nothing_to_clean"

    UNSUPPORTED = "unsupported"


@dataclass
class CleaningResult:

    status: CleaningStatus

    deleted: int = 0

    failed: int = 0

    skipped: int = 0

    message: str = ""
