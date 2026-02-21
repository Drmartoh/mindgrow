"""
Context processors for MindGrow (e.g. subscription/plan for templates).
"""


def subscription_context(request):
    """Add mindgrow_subscription and mindgrow_plan to template context when user is authenticated."""
    if not getattr(request, "user", None) or not request.user.is_authenticated:
        return {"mindgrow_subscription": None, "mindgrow_plan": None}
    from subscriptions.utils import get_active_subscription, get_plan_for_user
    sub = get_active_subscription(request.user)
    plan = get_plan_for_user(request.user)
    return {"mindgrow_subscription": sub, "mindgrow_plan": plan}
