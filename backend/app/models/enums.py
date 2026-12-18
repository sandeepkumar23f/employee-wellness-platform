import enum


class UserRole(str, enum.Enum):
    SUPER_ADMIN = "super_admin"
    COMPANY_ADMIN = "company_admin"
    HR = "hr"
    MANAGER = "manager"
    EMPLOYEE = "employee"


class CompanyStatus(str, enum.Enum):
    ACTIVE = "active"
    SUSPENDED = "suspended"
    DEACTIVATED = "deactivated"


class AttendanceStatus(str, enum.Enum):
    PRESENT = "present"
    HALF_DAY = "half_day"
    LATE = "late"
    ABSENT = "absent"


class RequestStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


class PermissionType(str, enum.Enum):
    LATE_ARRIVAL = "late_arrival"
    EARLY_DEPARTURE = "early_departure"
    SHORT_ABSENCE = "short_absence"


class WellnessMetric(str, enum.Enum):
    STEPS = "steps"
    SLEEP_HOURS = "sleep_hours"
    WATER_ML = "water_ml"
    WORKOUT_KCAL = "workout_kcal"
    MEAL_BREAKFAST = "meal_breakfast"
    MEAL_LUNCH = "meal_lunch"
    MEAL_DINNER = "meal_dinner"


class DataSource(str, enum.Enum):
    AUTO = "auto"
    MANUAL = "manual"


class AwardTierType(str, enum.Enum):
    SILVER = "silver"
    GOLD = "gold"
    DIAMOND = "diamond"
    CUSTOM = "custom"
