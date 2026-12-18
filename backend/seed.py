from datetime import date, timedelta
from app.core.database import SessionLocal
from app.core.security import get_password_hash
from app.models import (
    AwardRule,
    AwardTier,
    AwardTierType,
    ChallengeParticipant,
    ChallengeTask,
    Company,
    Department,
    LeaveBalance,
    LeaveType,
    User,
    UserRole,
    WellnessChallenge,
    WellnessGoal,
    WellnessMetric,
)


def seed():
    db = SessionLocal()
    try:
        # Prevent duplicate seeding if run more than once
        if db.query(User).filter(User.email == "superadmin@platform.com").first():
            print("Database already seeded.")
            return

        # 1. Platform Super Admin (no company_id — platform-wide access)
        super_admin = User(
            email="superadmin@platform.com",
            hashed_password=get_password_hash("Admin@123"),
            full_name="Platform Super Admin",
            designation="Super Administrator",
            role=UserRole.SUPER_ADMIN,
        )
        db.add(super_admin)

        # 2. Demo Company A: Acme Corp
        acme = Company(
            name="Acme Corp",
            slug="acme-corp",
            plan="enterprise",
            enabled_features={"wellness": True, "awards": True, "challenges": True},
        )
        db.add(acme)
        db.flush()

        eng_dept = Department(company_id=acme.id, name="Engineering")
        hr_dept = Department(company_id=acme.id, name="Human Resources")
        db.add_all([eng_dept, hr_dept])
        db.flush()

        company_admin = User(
            company_id=acme.id,
            department_id=hr_dept.id,
            email="admin@acme.com",
            hashed_password=get_password_hash("Admin@123"),
            full_name="Aarav Sharma",
            designation="Company Admin",
            role=UserRole.COMPANY_ADMIN,
        )
        hr_user = User(
            company_id=acme.id,
            department_id=hr_dept.id,
            email="hr@acme.com",
            hashed_password=get_password_hash("Hr@123"),
            full_name="Priya Verma",
            designation="HR Manager",
            role=UserRole.HR,
        )
        manager = User(
            company_id=acme.id,
            department_id=eng_dept.id,
            email="manager@acme.com",
            hashed_password=get_password_hash("Manager@123"),
            full_name="Rohan Mehta",
            designation="Engineering Manager",
            role=UserRole.MANAGER,
        )
        db.add_all([company_admin, hr_user, manager])
        db.flush()

        employee = User(
            company_id=acme.id,
            department_id=eng_dept.id,
            manager_id=manager.id,
            email="employee@acme.com",
            hashed_password=get_password_hash("Employee@123"),
            full_name="Sandeep Kumar",
            designation="Software Engineer",
            role=UserRole.EMPLOYEE,
        )
        db.add(employee)
        db.flush()

        # Default Leave Types & Balance for Employee
        casual = LeaveType(company_id=acme.id, name="Casual Leave", annual_quota=12)
        sick = LeaveType(company_id=acme.id, name="Sick Leave", annual_quota=8)
        db.add_all([casual, sick])
        db.flush()

        db.add_all([
            LeaveBalance(
                company_id=acme.id,
                user_id=employee.id,
                leave_type_id=casual.id,
                year=2026,
                remaining_days=12.0,
            ),
            LeaveBalance(
                company_id=acme.id,
                user_id=employee.id,
                leave_type_id=sick.id,
                year=2026,
                remaining_days=8.0,
            ),
        ])

        # Default Dynamic Wellness Goals
        goals = [
            WellnessGoal(company_id=acme.id, metric=WellnessMetric.STEPS, target_value=6000, unit="steps"),
            WellnessGoal(company_id=acme.id, metric=WellnessMetric.SLEEP_HOURS, target_value=7, unit="hours"),
            WellnessGoal(company_id=acme.id, metric=WellnessMetric.WATER_ML, target_value=2500, unit="ml"),
            WellnessGoal(company_id=acme.id, metric=WellnessMetric.WORKOUT_KCAL, target_value=100, unit="kcal"),
            WellnessGoal(
                company_id=acme.id,
                metric=WellnessMetric.MEAL_BREAKFAST,
                target_value=100,
                unit="kcal",
                window_start="04:00",
                window_end="10:30",
            ),
            WellnessGoal(
                company_id=acme.id,
                metric=WellnessMetric.MEAL_LUNCH,
                target_value=100,
                unit="kcal",
                window_start="12:00",
                window_end="14:00",
            ),
            WellnessGoal(
                company_id=acme.id,
                metric=WellnessMetric.MEAL_DINNER,
                target_value=100,
                unit="kcal",
                window_start="18:00",
                window_end="21:00",
            ),
        ]
        db.add_all(goals)

        # Default Challenge (modeled after the reference UI)
        today = date.today()
        challenge = WellnessChallenge(
            company_id=acme.id,
            title="Holistic Wellness Challenge",
            description="14-day daily wellness habit challenge with coins and leaderboard.",
            start_date=today - timedelta(days=5),
            end_date=today + timedelta(days=8),
        )
        db.add(challenge)
        db.flush()

        tasks = [
            ChallengeTask(
                challenge_id=challenge.id,
                day_number=1,
                title="Warm Water & Malasana",
                instructions="Drink warm water after waking up and practice Malasana squat.",
                points=10,
            ),
            ChallengeTask(
                challenge_id=challenge.id,
                day_number=2,
                title="Healthy Fat Addition",
                instructions="Include nuts, seeds, or ghee in your daily diet.",
                points=10,
            ),
            ChallengeTask(
                challenge_id=challenge.id,
                day_number=3,
                title="Reading Habit",
                instructions="Read 5 pages from a self-help book.",
                points=10,
            ),
            ChallengeTask(
                challenge_id=challenge.id,
                day_number=4,
                title="Plate Method Challenge",
                instructions="50% fiber/vegetables, 25% protein, 25% carbohydrates.",
                points=20,
            ),
            ChallengeTask(
                challenge_id=challenge.id,
                day_number=5,
                title="Guided Breathwork",
                instructions="Complete the guided breathwork session.",
                points=10,
            ),
            ChallengeTask(
                challenge_id=challenge.id,
                day_number=6,
                title="Plank Challenge",
                instructions="Hold a plank for 1–3 minutes.",
                points=20,
            ),
        ]
        db.add_all(tasks)
        db.add(
            ChallengeParticipant(
                challenge_id=challenge.id,
                user_id=employee.id,
                total_points=40,
                completion_pct=44.0,
            )
        )

        # Default Award Tiers & Rules (Silver, Gold, Diamond)
        silver = AwardTier(
            company_id=acme.id,
            name="Silver",
            tier_type=AwardTierType.SILVER,
            benefit_description="Silver recognition badge + 50 wellness points",
        )
        gold = AwardTier(
            company_id=acme.id,
            name="Gold",
            tier_type=AwardTierType.GOLD,
            benefit_description="Gold recognition badge + ₹500 wellness voucher",
        )
        diamond = AwardTier(
            company_id=acme.id,
            name="Diamond",
            tier_type=AwardTierType.DIAMOND,
            benefit_description="Diamond badge + 1 extra paid wellness day",
        )
        db.add_all([silver, gold, diamond])
        db.flush()

        db.add_all([
            AwardRule(
                company_id=acme.id,
                tier_id=silver.id,
                name="Silver Monthly Goal",
                criteria_config={"min_points": 30, "period": "monthly"},
            ),
            AwardRule(
                company_id=acme.id,
                tier_id=gold.id,
                name="Gold Monthly Goal",
                criteria_config={"min_points": 100, "period": "monthly"},
            ),
            AwardRule(
                company_id=acme.id,
                tier_id=diamond.id,
                name="Diamond Monthly Goal",
                criteria_config={"min_points": 200, "period": "monthly"},
            ),
        ])

        # 3. Demo Company B: NovaTech (for tenant-isolation verification)
        novatech = Company(name="NovaTech", slug="novatech", plan="standard")
        db.add(novatech)
        db.flush()
        db.add(
            User(
                company_id=novatech.id,
                email="admin@novatech.com",
                hashed_password=get_password_hash("Admin@123"),
                full_name="Nova Admin",
                designation="Company Admin",
                role=UserRole.COMPANY_ADMIN,
            )
        )

        db.commit()
        print("Database seeded successfully!")
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
