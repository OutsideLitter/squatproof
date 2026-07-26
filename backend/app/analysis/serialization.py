from dataclasses import asdict
from typing import Any, Dict

from .models import AnalysisResult


def result_to_dict(result: AnalysisResult) -> Dict[str, Any]:
    return asdict(result)

