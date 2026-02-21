"""
Gamification: points, streaks, daily goals, and bonuses (inspired by Prodigy, Duolingo, Khan Academy).
"""
from datetime import date

from core.models import StudentProfile


POINTS_CORRECT = 10
POINTS_WRONG = 0
DAILY_LOGIN_BONUS = 5
STREAK_MILESTONE_EVERY = 5
STREAK_MILESTONE_BONUS = 15
DAILY_GOAL_BONUS = 20


def update_student_activity(student, is_correct):
    """
    Update StudentProfile after an attempt: points, streak, questions_today, daily goal.
    Applies daily login bonus (first question of day), streak milestone bonus (every 5 in a row),
    and daily goal bonus (first time reaching goal today).
    Returns (points_earned, total_points, current_streak, extras).
    extras = dict with keys: daily_goal_reached (bool), bonus_messages (list of str).
    """
    profile, _ = StudentProfile.objects.get_or_create(
        user=student,
        defaults={
            "total_points": 0,
            "current_streak": 0,
            "longest_streak": 0,
            "daily_goal": 5,
        },
    )
    today = date.today()
    bonus_messages = []
    was_first_question_today = False
    if profile.last_activity_date != today:
        profile.questions_today = 0
        if profile.last_activity_date is not None and (today - profile.last_activity_date).days > 1:
            profile.current_streak = 0
        was_first_question_today = True
    profile.last_activity_date = today
    profile.questions_today += 1

    points_earned = POINTS_CORRECT if is_correct else POINTS_WRONG
    if is_correct:
        profile.total_points += points_earned
        profile.current_streak += 1
        if profile.current_streak > profile.longest_streak:
            profile.longest_streak = profile.current_streak
        # Daily login bonus (first correct question of the day)
        if was_first_question_today:
            profile.total_points += DAILY_LOGIN_BONUS
            bonus_messages.append(f"Daily login bonus +{DAILY_LOGIN_BONUS} pts!")
        # Streak milestone (every 5 correct in a row)
        if profile.current_streak > 0 and profile.current_streak % STREAK_MILESTONE_EVERY == 0:
            profile.total_points += STREAK_MILESTONE_BONUS
            bonus_messages.append(f"{profile.current_streak} in a row! +{STREAK_MILESTONE_BONUS} pts!")
    else:
        profile.current_streak = 0

    daily_goal_reached = False
    if profile.questions_today >= profile.daily_goal and profile.daily_goal_reached_date != today:
        profile.daily_goal_reached_date = today
        profile.total_points += DAILY_GOAL_BONUS
        daily_goal_reached = True
        bonus_messages.append(f"Daily goal reached! +{DAILY_GOAL_BONUS} pts! 🎉")

    update_fields = [
        "total_points", "current_streak", "longest_streak",
        "questions_today", "last_activity_date", "updated_at",
    ]
    if daily_goal_reached:
        update_fields.append("daily_goal_reached_date")
    profile.save(update_fields=update_fields)

    extras = {"daily_goal_reached": daily_goal_reached, "bonus_messages": bonus_messages}
    return points_earned, profile.total_points, profile.current_streak, extras
