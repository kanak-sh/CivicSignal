from app.database.session import SessionLocal
from app.models.category import Category
from app.models.locality import Locality


categories = [
    {
        "name": "Garbage",
        "description": "Waste collection and disposal problems.",
    },
    {
        "name": "Roads",
        "description": "Damaged roads, potholes, and road maintenance.",
    },
    {
        "name": "Water Supply",
        "description": "Water shortages, leakage, and supply problems.",
    },
    {
        "name": "Electricity",
        "description": "Power outages and streetlight problems.",
    },
    {
        "name": "Drainage",
        "description": "Blocked drains and waterlogging.",
    },
    {
        "name": "Public Health",
        "description": "Sanitation and public health concerns.",
    },
]

localities = [
    "Central Ward",
    "Shanti Nagar",
    "Green Park",
    "Old Town",
    "Lakeview",
    "Industrial Area",
]


def seed_reference_data():
    db = SessionLocal()

    try:
        # Insert categories that do not already exist.
        for item in categories:
            existing = (
                db.query(Category)
                .filter(Category.name == item["name"])
                .first()
            )

            if existing is None:
                db.add(Category(**item))

        # Insert localities that do not already exist.
        for name in localities:
            existing = (
                db.query(Locality)
                .filter(Locality.name == name)
                .first()
            )

            if existing is None:
                db.add(Locality(name=name))

        db.commit()

        print("Reference data seeded successfully!")

        print("\nCategories:")
        for category in db.query(Category).order_by(Category.name).all():
            print(category.name, category.id)

        print("\nLocalities:")
        for locality in db.query(Locality).order_by(Locality.name).all():
            print(locality.name, locality.id)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_reference_data()
