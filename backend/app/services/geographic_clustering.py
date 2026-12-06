import numpy as np

from sklearn.cluster import DBSCAN
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.models.report import Report
from app.models.clustering_run import ClusteringRun

# Geographic clustering configuration
EARTH_RADIUS_METERS = 6_371_000

DEFAULT_CLUSTER_RADIUS_METERS = 500

DEFAULT_MIN_SAMPLES = 3


def perform_geographic_clustering(
    coordinates: list[tuple[float, float]],
    cluster_radius_meters: float = DEFAULT_CLUSTER_RADIUS_METERS,
    min_samples: int = DEFAULT_MIN_SAMPLES,
) -> list[int]:

    if not coordinates:
        return []

    if cluster_radius_meters <= 0:
        raise ValueError("Cluster radius must be greater than zero.")

    if min_samples < 1:
        raise ValueError("Minimum samples must be at least 1.")

    # Validate and prepare coordinates.
    for latitude, longitude in coordinates:
        if not (-90 <= latitude <= 90):
            raise ValueError("Latitude must be between -90 and 90.")

        if not (-180 <= longitude <= 180):
            raise ValueError("Longitude must be between -180 and 180.")

    # Haversine expects coordinates in [latitude, longitude] order
    # and measured in radians.
    coordinates_radians = np.radians(
        np.array(coordinates, dtype=float)
    )

    # Convert the distance threshold from metres to radians.
    eps_radians = cluster_radius_meters / EARTH_RADIUS_METERS

    clustering = DBSCAN(
        eps=eps_radians,
        min_samples=min_samples,
        metric="haversine",
        algorithm="ball_tree",
    )

    cluster_labels = clustering.fit_predict(coordinates_radians)

    return cluster_labels.tolist()

def get_reports_for_clustering(db: Session):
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

def group_reports_by_category_and_locality(reports):
    report_groups = {}

    for report in reports:
        group_key = (
            report.category_id,
            report.locality_id,
        )

        report_groups.setdefault(group_key, []).append(report)

    return report_groups

def run_geographic_clustering(
    db: Session,
    cluster_radius_meters: float = DEFAULT_CLUSTER_RADIUS_METERS,
    min_samples: int = DEFAULT_MIN_SAMPLES,
):
    if cluster_radius_meters <= 0:
        raise ValueError("Cluster radius must be greater than zero.")

    if min_samples < 1:
        raise ValueError("Minimum samples must be at least 1.")

    # Create a clustering run record.
    clustering_run = ClusteringRun(
        algorithm="DBSCAN",
        parameters={
            "cluster_radius_meters": cluster_radius_meters,
            "min_samples": min_samples,
            "distance_metric": "haversine",
            "grouping": "category_and_locality",
        },
        status="running",
    )

    db.add(clustering_run)
    db.commit()
    db.refresh(clustering_run)

    try:
        reports = get_reports_for_clustering(db)

        report_groups = group_reports_by_category_and_locality(
            reports
        )

        clusters = []
        noise_reports = []
        clusters_found = 0

        for (category_id, locality_id), group_reports in report_groups.items():

            coordinates = [
                (
                    float(report.latitude),
                    float(report.longitude),
                )
                for report in group_reports
            ]

            labels = perform_geographic_clustering(
                coordinates,
                cluster_radius_meters=cluster_radius_meters,
                min_samples=min_samples,
            )

            # Organize reports using their cluster labels.
            grouped_labels = {}

            for report, label in zip(group_reports, labels):
                if label == -1:
                    noise_reports.append({
                        "report_id": str(report.id),
                        "category_id": str(category_id),
                        "locality_id": str(locality_id),
                    })
                else:
                    grouped_labels.setdefault(label, []).append(
                        str(report.id)
                    )

            # Save each detected cluster.
            for cluster_id, report_ids in grouped_labels.items():
                clusters.append({
                    "cluster_id": cluster_id,
                    "category_id": str(category_id),
                    "locality_id": str(locality_id),
                    "report_ids": report_ids,
                })

                clusters_found += 1

        clustering_run.reports_processed = len(reports)
        clustering_run.clusters_found = clusters_found

        clustering_run.results = {
            "clusters": clusters,
            "noise_reports": noise_reports,
        }

        clustering_run.status = "completed"
        clustering_run.completed_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(clustering_run)

        return {
            "clustering_run_id": str(clustering_run.id),
            "reports_processed": clustering_run.reports_processed,
            "clusters_found": clustering_run.clusters_found,
            "noise_reports": len(noise_reports),
            "status": clustering_run.status,
        }

    except Exception:
        db.rollback()

        # Mark the already-created run as failed.
        failed_run = db.get(ClusteringRun, clustering_run.id)

        if failed_run:
            failed_run.status = "failed"
            failed_run.completed_at = datetime.now(timezone.utc)
            db.commit()

        raise