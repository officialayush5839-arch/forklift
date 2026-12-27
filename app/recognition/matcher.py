"""1:N Cosine IdentityMatcher implementing the PH-07 decision table (MOD-REC)."""

from __future__ import annotations

import numpy as np

from app.database.contracts import FaceTemplateRecord, OperatorStatus
from app.recognition.contracts import RecognitionEvidence
from app.recognition.validator import (
    validate_and_normalize_embedding,
    validate_stored_template_bytes,
)


class IdentityMatcher:
    """Deterministic 1:N open-set matcher over Active and Inactive enrolled templates."""

    def __init__(
        self,
        similarity_threshold: float = 0.40,
        margin_threshold: float = 0.08,
        embedding_dim: int = 128,
        model_version: str = "sface-env-a-provisional-v1",
    ) -> None:
        self._tau = similarity_threshold
        self._margin = margin_threshold
        self._dim = embedding_dim
        self._model_version = model_version

    def match(
        self,
        probe_embedding: np.ndarray,
        gallery: list[FaceTemplateRecord],
        session_id: str,
        track_id: str,
        frame_id: str,
    ) -> RecognitionEvidence:
        """Evaluate probe against all Active/Inactive templates and return RecognitionEvidence."""
        probe = validate_and_normalize_embedding(probe_embedding, self._dim)

        # Aggregate max cosine similarity per operator across all templates
        op_scores: dict[str, tuple[float, OperatorStatus]] = {}
        for tpl in gallery:
            if tpl.operator_status not in ("Active", "Inactive"):
                continue
            unit_tpl = validate_stored_template_bytes(tpl.embedding_bytes, self._dim)
            sim = float(np.clip(float(np.dot(probe, unit_tpl)), -1.0, 1.0))
            prev = op_scores.get(tpl.operator_id)
            if prev is None or sim > prev[0]:
                op_scores[tpl.operator_id] = (sim, tpl.operator_status)

        if not op_scores:
            return RecognitionEvidence(
                session_id=session_id,
                track_id=track_id,
                frame_id=frame_id,
                candidate_operator_id=None,
                candidate_status=None,
                best_score=-1.0,
                second_best_score=-1.0,
                margin=0.0,
                outcome="UNKNOWN",
                model_version=self._model_version,
                reason_code="REC_001",
            )

        ranked = sorted(
            op_scores.items(),
            key=lambda item: (item[1][0], item[0]),
            reverse=True,
        )
        best_op_id, (s1, best_status) = ranked[0]
        s2 = ranked[1][1][0] if len(ranked) >= 2 else -1.0
        margin = s1 - s2

        if s1 < self._tau:
            return RecognitionEvidence(
                session_id=session_id,
                track_id=track_id,
                frame_id=frame_id,
                candidate_operator_id=None,
                candidate_status=None,
                best_score=s1,
                second_best_score=s2,
                margin=margin,
                outcome="UNKNOWN",
                model_version=self._model_version,
                reason_code="REC_001",
            )

        if len(ranked) >= 2 and margin < self._margin:
            return RecognitionEvidence(
                session_id=session_id,
                track_id=track_id,
                frame_id=frame_id,
                candidate_operator_id=None,
                candidate_status=None,
                best_score=s1,
                second_best_score=s2,
                margin=margin,
                outcome="AMBIGUOUS",
                model_version=self._model_version,
                reason_code="REC_002",
            )

        if best_status == "Inactive":
            return RecognitionEvidence(
                session_id=session_id,
                track_id=track_id,
                frame_id=frame_id,
                candidate_operator_id=best_op_id,
                candidate_status="Inactive",
                best_score=s1,
                second_best_score=s2,
                margin=margin,
                outcome="INACTIVE_MATCH",
                model_version=self._model_version,
                reason_code=None,
            )

        return RecognitionEvidence(
            session_id=session_id,
            track_id=track_id,
            frame_id=frame_id,
            candidate_operator_id=best_op_id,
            candidate_status="Active",
            best_score=s1,
            second_best_score=s2,
            margin=margin,
            outcome="MATCH_CANDIDATE",
            model_version=self._model_version,
            reason_code=None,
        )
