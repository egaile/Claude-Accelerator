"""Task type classifier for intelligent model routing."""

from __future__ import annotations

import re
from typing import Dict, List, Optional

from src.core.models import TaskType


# Keyword patterns for task classification
TASK_PATTERNS: dict[TaskType, list[str]] = {
    TaskType.CLASSIFICATION: [
        r"\bclassif(?:y|ication)\b",
        r"\bcategoriz(?:e|ation)\b",
        r"\bsentiment\b",
        r"\blabel(?:ing)?\b",
        r"\bdetect(?:ion)?\b",
        r"\bidentif(?:y|ication)\b",
        r"\bspam\b",
        r"\btopic\b",
        r"\bintent\b",
        r"\bpositive\s+(?:or|\/)\s+negative\b",
        r"\btrue\s+(?:or|\/)\s+false\b",
        r"\byes\s+(?:or|\/)\s+no\b",
    ],
    TaskType.EXTRACTION: [
        r"\bextract(?:ion)?\b",
        r"\bparse\b",
        r"\bpull\s+out\b",
        r"\bfind\s+(?:all|the)\b",
        r"\bidentify\s+(?:all|the)\b",
        r"\bentit(?:y|ies)\b",
        r"\bnamed\s+entity\b",
        r"\bner\b",
        r"\bjson\b",
        r"\bstructured\s+(?:data|output|format)\b",
        r"\bschema\b",
    ],
    TaskType.SUMMARIZATION: [
        r"\bsummar(?:y|ize|ization)\b",
        r"\bcondense\b",
        r"\bbrief(?:ly)?\b",
        r"\btl;?dr\b",
        r"\bkey\s+points?\b",
        r"\bhighlights?\b",
        r"\boverview\b",
        r"\bsynopsis\b",
        r"\bdigest\b",
        r"\bmain\s+(?:points?|ideas?|takeaways?)\b",
    ],
    TaskType.GENERATION: [
        r"\bwrite\b",
        r"\bgenerate\b",
        r"\bcreate\b",
        r"\bcompose\b",
        r"\bdraft\b",
        r"\bcraft\b",
        r"\bproduce\b",
        r"\bblog\s*post\b",
        r"\barticle\b",
        r"\bemail\b",
        r"\bessay\b",
        r"\bstory\b",
        r"\bpoem\b",
        r"\bmarketing\s+copy\b",
        r"\bad\s+copy\b",
        r"\bslogan\b",
        r"\btagline\b",
    ],
    TaskType.CODE: [
        r"\bcode\b",
        r"\bprogram(?:ming)?\b",
        r"\bfunction\b",
        r"\bclass\b",
        r"\bmethod\b",
        r"\balgorithm\b",
        r"\bscript\b",
        r"\bimplement(?:ation)?\b",
        r"\bdebug(?:ging)?\b",
        r"\bfix\s+(?:the\s+)?(?:bug|error|issue)\b",
        r"\brefactor\b",
        r"\breview\s+(?:the\s+)?code\b",
        r"\bpython\b",
        r"\bjavascript\b",
        r"\btypescript\b",
        r"\bjava\b",
        r"\brust\b",
        r"\bgo\b",
        r"\bc\+\+\b",
        r"\bsql\b",
        r"\bapi\b",
        r"\brest\b",
        r"\bgraphql\b",
    ],
    TaskType.REASONING: [
        r"\banalyze\b",
        r"\breason(?:ing)?\b",
        r"\bexplain\s+why\b",
        r"\bthink\s+(?:through|about)\b",
        r"\bstep[\s-]*by[\s-]*step\b",
        r"\blogic(?:al(?:ly)?)?\b",
        r"\bdeduc(?:e|tion)\b",
        r"\binfer(?:ence)?\b",
        r"\bcompare\s+and\s+contrast\b",
        r"\bevaluat(?:e|ion)\b",
        r"\bcritique\b",
        r"\bpros?\s+(?:and|&)\s+cons?\b",
        r"\btrade[\s-]*offs?\b",
        r"\bweigh(?:ing)?\s+(?:the\s+)?options?\b",
        r"\bdecision\b",
        r"\bproblem[\s-]*solv(?:e|ing)\b",
        r"\bcritical\s+thinking\b",
    ],
    TaskType.CONVERSATION: [
        r"\bchat\b",
        r"\bconvers(?:e|ation)\b",
        r"\bdialog(?:ue)?\b",
        r"\btalk\b",
        r"\bdiscuss(?:ion)?\b",
        r"\bq\s*&\s*a\b",
        r"\bquestion\s+and\s+answer\b",
        r"\bask(?:ing)?\b",
        r"\brespond\b",
        r"\breply\b",
        r"\bassistant\b",
        r"\bhelp\s+(?:me|with)\b",
    ],
    TaskType.TRANSLATION: [
        r"\btranslat(?:e|ion)\b",
        r"\bconvert\s+(?:to|from)\b",
        r"\bin\s+(?:english|spanish|french|german|chinese|japanese|korean|portuguese|italian|dutch|russian|arabic)\b",
        r"\bfrom\s+(?:english|spanish|french|german|chinese|japanese|korean|portuguese|italian|dutch|russian|arabic)\s+to\b",
        r"\blocali[sz](?:e|ation)\b",
        r"\bi18n\b",
    ],
}

# Task type base complexity scores
TASK_COMPLEXITY: dict[TaskType, float] = {
    TaskType.CLASSIFICATION: 0.2,
    TaskType.EXTRACTION: 0.4,
    TaskType.SUMMARIZATION: 0.4,
    TaskType.TRANSLATION: 0.5,
    TaskType.CONVERSATION: 0.5,
    TaskType.GENERATION: 0.6,
    TaskType.CODE: 0.7,
    TaskType.REASONING: 0.9,
}


def classify_task(
    prompt: str,
    system_prompt: Optional[str] = None,
    explicit_type: Optional[TaskType] = None,
) -> TaskType:
    """Classify the task type based on prompt content.

    Args:
        prompt: User prompt to classify
        system_prompt: Optional system prompt for additional context
        explicit_type: If provided, returns this type directly

    Returns:
        Detected TaskType
    """
    # Honor explicit type if provided
    if explicit_type is not None:
        return explicit_type

    # Combine prompts for analysis
    full_text = prompt.lower()
    if system_prompt:
        full_text = f"{system_prompt.lower()} {full_text}"

    # Score each task type based on pattern matches
    scores: dict[TaskType, int] = {task_type: 0 for task_type in TaskType}

    for task_type, patterns in TASK_PATTERNS.items():
        for pattern in patterns:
            matches = re.findall(pattern, full_text, re.IGNORECASE)
            scores[task_type] += len(matches)

    # Find task type with highest score
    max_score = max(scores.values())

    if max_score == 0:
        # No patterns matched, default to conversation
        return TaskType.CONVERSATION

    # Get all task types with max score
    top_types = [task_type for task_type, score in scores.items() if score == max_score]

    if len(top_types) == 1:
        return top_types[0]

    # Tie-breaker: prefer more complex task types when scores are equal
    # (they typically need more capable models anyway)
    return max(top_types, key=lambda t: TASK_COMPLEXITY[t])


def get_task_complexity_weight(task_type: TaskType) -> float:
    """Get the base complexity weight for a task type.

    Args:
        task_type: The task type

    Returns:
        Base complexity score (0.0-1.0)
    """
    return TASK_COMPLEXITY.get(task_type, 0.5)
