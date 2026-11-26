
# CivicSignal — Database Design

## 1. Overview

CivicSignal uses PostgreSQL as its relational database.

The database stores citizen accounts, individual reports, community issues, intelligence results, and administrative actions.

The system maintains a clear distinction between:

- Reports: Individual submissions made by citizens.
- Issues: Underlying community problems identified from reports.
- Administrative actions: Verification, assignment, and resolution activities performed by administrators.

A report must remain an independent record even when it is associated with a community issue.

## 2. Database Tables

### A. Users and Access Management

#### 1. users
Stores all registered citizens and administrators.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| full_name | VARCHAR(100) | User's name |
| email | VARCHAR(255) | Unique email address |
| password_hash | VARCHAR(255) | Hashed password |
| phone | VARCHAR(15) | Optional phone number |
| role | VARCHAR(20) | citizen or admin |
| is_active | BOOLEAN | Account status |
| created_at | TIMESTAMP | Account creation time |
| updated_at | TIMESTAMP | Last update time |

### B. City Structure

#### 2. categories
Stores report categories.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| name | VARCHAR(100) | Category name |
| description | TEXT | Category description |
| is_active | BOOLEAN | Category availability |

Initial examples: Garbage, Roads, Water, Electricity, Drainage, Public Health.

#### 3. localities
Stores the localities of Nayapur.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| name | VARCHAR(100) | Locality name |
| description | TEXT | Optional description |
| is_active | BOOLEAN | Locality availability |

#### 4. departments
Stores administrative departments.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| name | VARCHAR(100) | Department name |
| description | TEXT | Department description |
| is_active | BOOLEAN | Department availability |

### C. Citizen Reports

#### 5. reports
Stores individual reports submitted by citizens.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| user_id | UUID | Foreign key → users.id |
| category_id | UUID | Foreign key → categories.id |
| locality_id | UUID | Foreign key → localities.id |
| title | VARCHAR(200) | Report title |
| description | TEXT | Detailed problem description |
| latitude | DECIMAL(10,7) | Geographic latitude |
| longitude | DECIMAL(10,7) | Geographic longitude |
| address | TEXT | Optional location description |
| status | VARCHAR(30) | Report processing status |
| created_at | TIMESTAMP | Submission time |
| updated_at | TIMESTAMP | Last update time |

#### 6. report_images
Stores images attached to reports.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| report_id | UUID | Foreign key → reports.id |
| image_url | TEXT | Image storage path or URL |
| uploaded_at | TIMESTAMP | Upload time |

### D. Community Intelligence

#### 7. issues
Stores underlying community problems discovered by CivicSignal.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| category_id | UUID | Foreign key → categories.id |
| locality_id | UUID | Foreign key → localities.id |
| title | VARCHAR(200) | Community issue title |
| description | TEXT | Issue summary |
| status | VARCHAR(30) | Issue verification/resolution status |
| priority_score | DECIMAL(8,2) | Calculated priority |
| created_at | TIMESTAMP | Creation time |
| updated_at | TIMESTAMP | Last update time |

#### 8. issue_reports
Connects individual reports to community issues.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| issue_id | UUID | Foreign key → issues.id |
| report_id | UUID | Foreign key → reports.id |
| linked_at | TIMESTAMP | Association time |
| linked_by | UUID | Optional foreign key → users.id |

A report must not be duplicated or deleted when associated with an issue.

#### 9. duplicate_suggestions
Stores potential duplicate report suggestions.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| report_id | UUID | Foreign key → reports.id |
| suggested_report_id | UUID | Foreign key → reports.id |
| similarity_score | DECIMAL(5,4) | Text similarity score |
| distance_meters | DECIMAL(10,2) | Geographic distance |
| status | VARCHAR(20) | pending, accepted, rejected |
| reviewed_by | UUID | Optional foreign key → users.id |
| reviewed_at | TIMESTAMP | Review time |
| created_at | TIMESTAMP | Suggestion creation time |

#### 10. clustering_runs
Stores the history of intelligence and clustering executions.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| algorithm | VARCHAR(100) | Algorithm used |
| parameters | JSONB | Algorithm configuration |
| reports_processed | INTEGER | Number of processed reports |
| clusters_found | INTEGER | Number of discovered clusters |
| status | VARCHAR(30) | Execution status |
| started_at | TIMESTAMP | Start time |
| completed_at | TIMESTAMP | Completion time |

### E. Administrative Management

#### 11. assignments
Stores department and staff assignments for community issues.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| issue_id | UUID | Foreign key → issues.id |
| department_id | UUID | Foreign key → departments.id |
| assigned_to | UUID | Optional foreign key → users.id |
| assigned_by | UUID | Foreign key → users.id |
| notes | TEXT | Assignment details |
| status | VARCHAR(30) | Assignment status |
| assigned_at | TIMESTAMP | Assignment time |
| completed_at | TIMESTAMP | Completion time |

#### 12. status_history
Maintains the status-change history of community issues.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| issue_id | UUID | Foreign key → issues.id |
| changed_by | UUID | Foreign key → users.id |
| previous_status | VARCHAR(30) | Previous status |
| new_status | VARCHAR(30) | Updated status |
| remarks | TEXT | Optional explanation |
| changed_at | TIMESTAMP | Change time |

#### 13. admin_notes
Stores internal administrative notes about issues.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| issue_id | UUID | Foreign key → issues.id |
| admin_id | UUID | Foreign key → users.id |
| note | TEXT | Note content |
| created_at | TIMESTAMP | Creation time |

#### 14. notifications
Stores notifications for users.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| user_id | UUID | Foreign key → users.id |
| title | VARCHAR(200) | Notification title |
| message | TEXT | Notification content |
| is_read | BOOLEAN | Read status |
| created_at | TIMESTAMP | Creation time |

#### 15. audit_logs
Records important administrative and system activities.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| user_id | UUID | Optional foreign key → users.id |
| action | VARCHAR(100) | Action performed |
| entity_type | VARCHAR(50) | Type of affected record |
| entity_id | UUID | ID of affected record |
| details | JSONB | Additional information |
| created_at | TIMESTAMP | Event time |

#### 16. priority_settings
Stores configurable parameters used for issue prioritization.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| name | VARCHAR(100) | Setting name |
| weight | DECIMAL(6,3) | Weight value |
| description | TEXT | Setting explanation |
| is_active | BOOLEAN | Whether setting is active |
| updated_at | TIMESTAMP | Last update time |

## 3. Important Database Rules

1. Every table must have a primary key.
2. Foreign keys must maintain referential integrity.
3. User passwords must never be stored as plain text.
4. Citizen reports and community issues must remain separate.
5. A report may be linked to an issue without losing its original details.
6. Duplicate suggestions require review before being accepted.
7. Important administrative actions must be recorded.
8. Geographic coordinates must be validated before saving.
9. Important creation and modification timestamps must be maintained.
10. Deletion rules must protect historical records.

## 4. Technology

- Database: PostgreSQL
- ORM: SQLAlchemy
- Migrations: Alembic
- Primary key strategy: UUID
- Structured algorithm parameters and audit details: JSONB


## 5. Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ REPORTS : submits
    USERS ||--o{ ISSUE_REPORTS : links
    USERS ||--o{ DUPLICATE_SUGGESTIONS : reviews
    USERS ||--o{ ASSIGNMENTS : assigns
    USERS o|--o{ ASSIGNMENTS : receives
    USERS ||--o{ STATUS_HISTORY : changes
    USERS ||--o{ ADMIN_NOTES : writes
    USERS ||--o{ NOTIFICATIONS : receives
    USERS o|--o{ AUDIT_LOGS : performs

    CATEGORIES ||--o{ REPORTS : classifies
    CATEGORIES ||--o{ ISSUES : classifies

    LOCALITIES ||--o{ REPORTS : locates
    LOCALITIES ||--o{ ISSUES : locates

    REPORTS ||--o{ REPORT_IMAGES : contains
    REPORTS ||--o{ ISSUE_REPORTS : associated_with
    ISSUES ||--o{ ISSUE_REPORTS : contains

    REPORTS ||--o{ DUPLICATE_SUGGESTIONS : original_report
    REPORTS ||--o{ DUPLICATE_SUGGESTIONS : suggested_match

    ISSUES ||--o{ ASSIGNMENTS : receives
    DEPARTMENTS ||--o{ ASSIGNMENTS : handles
    ISSUES ||--o{ STATUS_HISTORY : tracks
    ISSUES ||--o{ ADMIN_NOTES : contains

    USERS {
        uuid id PK
        string full_name
        string email UK
        string password_hash
        string role
        boolean is_active
    }

    CATEGORIES {
        uuid id PK
        string name
        boolean is_active
    }

    LOCALITIES {
        uuid id PK
        string name
        boolean is_active
    }

    DEPARTMENTS {
        uuid id PK
        string name
        boolean is_active
    }

    REPORTS {
        uuid id PK
        uuid user_id FK
        uuid category_id FK
        uuid locality_id FK
        string title
        text description
        decimal latitude
        decimal longitude
        string status
    }

    REPORT_IMAGES {
        uuid id PK
        uuid report_id FK
        string image_url
    }

    ISSUES {
        uuid id PK
        uuid category_id FK
        uuid locality_id FK
        string title
        text description
        string status
        decimal priority_score
    }

    ISSUE_REPORTS {
        uuid id PK
        uuid issue_id FK
        uuid report_id FK
        uuid linked_by FK
    }

    DUPLICATE_SUGGESTIONS {
        uuid id PK
        uuid report_id FK
        uuid suggested_report_id FK
        decimal similarity_score
        decimal distance_meters
        string status
        uuid reviewed_by FK
    }

    CLUSTERING_RUNS {
        uuid id PK
        string algorithm
        json parameters
        integer reports_processed
        integer clusters_found
        string status
    }

    ASSIGNMENTS {
        uuid id PK
        uuid issue_id FK
        uuid department_id FK
        uuid assigned_to FK
        uuid assigned_by FK
        string status
    }

    STATUS_HISTORY {
        uuid id PK
        uuid issue_id FK
        uuid changed_by FK
        string previous_status
        string new_status
    }

    ADMIN_NOTES {
        uuid id PK
        uuid issue_id FK
        uuid admin_id FK
        text note
    }

    NOTIFICATIONS {
        uuid id PK
        uuid user_id FK
        string title
        text message
        boolean is_read
    }

    AUDIT_LOGS {
        uuid id PK
        uuid user_id FK
        string action
        string entity_type
        uuid entity_id
        json details
    }

    PRIORITY_SETTINGS {
        uuid id PK
        string name
        decimal weight
        boolean is_active
    }
```

## 6. Database Constraints and Rules

### User Roles
- citizen
- admin

### Report Statuses
- submitted
- under_review
- linked_to_issue
- rejected

### Community Issue Statuses
- detected
- pending_verification
- verified
- assigned
- in_progress
- resolved
- rejected

### Duplicate Suggestion Statuses
- pending
- accepted
- rejected

### Data Integrity Constraints
1. User email addresses must be unique.
2. Latitude must be between -90 and 90.
3. Longitude must be between -180 and 180.
4. Similarity scores must be between 0 and 1.
5. A report cannot be linked to the same issue more than once.
6. A report cannot be suggested as a duplicate of itself.
7. Priority weights must be non-negative.
8. Foreign keys must reference existing records.
9. Historical records must be preserved when their deletion could affect auditability.
10. Passwords must always be stored as secure hashes.

### Relationship Rules
- A citizen can submit multiple reports.
- A report belongs to one citizen.
- A report belongs to one category and one locality.
- A report can be associated with multiple community issues.
- A community issue can contain multiple reports.
- An issue can have multiple assignments and status-history records.
- Duplicate suggestions do not automatically merge reports.
