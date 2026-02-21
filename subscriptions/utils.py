"""
Subscription helpers for MindGrow.
"""
from .models import Plan, Subscription


def get_active_subscription(user):
    """
    Return the user's active (or trial) subscription, if any.
    """
    if not user or not user.is_authenticated:
        return None
    return (
        Subscription.objects.filter(
            user=user,
            status__in=(Subscription.Status.ACTIVE, Subscription.Status.TRIAL),
        )
        .select_related("plan")
        .order_by("-started_at")
        .first()
    )


def get_plan_for_user(user):
    """Return the Plan for the user's active subscription, or None."""
    sub = get_active_subscription(user)
    return sub.plan if sub else None
