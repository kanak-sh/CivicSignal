from decimal import Decimal

from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

from app.models.report import Report
from app.models.duplicate_suggestion import DuplicateSuggestion

from app.services.report_intelligence import (
    DEFAULT_SIMILARITY_THRESHOLD,
    DEFAULT_DISTANCE_THRESHOLD_METERS,
    build_report_text,
    generate_tfidf_vectors,
    calculate_report_similarity,
    find_similar_report_pairs,
    calculate_geographic_distance,
)

def get_reports_for_duplicate_detection(db: Session):
    return (
        db.query(Report)
        .filter(
            Report.status.in_(["submitted", "under_review"]),
            Report.latitude.isnot(None),
            Report.longitude.isnot(None),
        )
        .order_by(Report.created_at.asc())
        .all()
    )

def suggestion_already_exists(
    db: Session,
    report_id,
    suggested_report_id,
) -> bool:
    existing_suggestion = (
        db.query(DuplicateSuggestion)
        .filter(
            or_(
                and_(
                    DuplicateSuggestion.report_id == report_id,
                    DuplicateSuggestion.suggested_report_id == suggested_report_id,
                ),
                and_(
                    DuplicateSuggestion.report_id == suggested_report_id,
                    DuplicateSuggestion.suggested_report_id == report_id,
                ),
            )
        )
        .first()
    )

    return existing_suggestion is not None

def run_duplicate_detection(
    db: Session,
    similarity_threshold: float = DEFAULT_SIMILARITY_THRESHOLD,
    distance_threshold_meters: float = DEFAULT_DISTANCE_THRESHOLD_METERS,
):
    reports = get_reports_for_duplicate_detection(db)

    # Group reports by category and locality.
    report_groups = {}

    for report in reports:
        group_key = (report.category_id, report.locality_id)
        report_groups.setdefault(group_key, []).append(report)

    total_candidate_pairs = 0
    suggestions_created = 0
    existing_skipped = 0

    try:
        for group_reports in report_groups.values():

            if len(group_reports) < 2:
                continue

            report_texts = [
                build_report_text(report.title, report.description)
                for report in group_reports
            ]

            # Ignore reports that contain no useful text.
            valid_indices = [
                index
                for index, text in enumerate(report_texts)
                if text and any(word not in {
                    "a", "an", "the", "and", "or", "is", "are",
                    "was", "were", "in", "on", "at", "to", "of",
                } for word in text.split())
            ]

            if len(valid_indices) < 2:
                continue

            valid_reports = [
                group_reports[index] for index in valid_indices
            ]

            valid_texts = [
                report_texts[index] for index in valid_indices
            ]

            try:
                _, tfidf_matrix = generate_tfidf_vectors(valid_texts)
            except ValueError:
                continue

            similarity_matrix = calculate_report_similarity(tfidf_matrix)

            similar_pairs = find_similar_report_pairs(
                similarity_matrix,
                threshold=similarity_threshold,
            )

            for pair in similar_pairs:
                report_1 = valid_reports[pair["report_index_1"]]
                report_2 = valid_reports[pair["report_index_2"]]

                distance = calculate_geographic_distance(
                    float(report_1.latitude),
                    float(report_1.longitude),
                    float(report_2.latitude),
                    float(report_2.longitude),
                )

                if distance > distance_threshold_meters:
                    continue

                total_candidate_pairs += 1

                if suggestion_already_exists(
                    db,
                    report_1.id,
                    report_2.id,
                ):
                    existing_skipped += 1
                    continue

                suggestion = DuplicateSuggestion(
                    report_id=report_1.id,
                    suggested_report_id=report_2.id,
                    similarity_score=Decimal(
                        str(pair["similarity_score"])
                    ),
                    distance_meters=Decimal(
                        str(round(distance, 2))
                    ),
                    status="pending",
                )

                db.add(suggestion)
                suggestions_created += 1

        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "total_reports_checked": len(reports),
        "candidate_pairs_found": total_candidate_pairs,
        "suggestions_created": suggestions_created,
        "existing_suggestions_skipped": existing_skipped,
    }