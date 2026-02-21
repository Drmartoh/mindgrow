"""
Subscription views: plan list and upgrade CTA.
"""
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView

from .models import Plan


class PlanListView(LoginRequiredMixin, ListView):
    """List available plans (for upgrade CTA)."""
    model = Plan
    template_name = "subscriptions/plan_list.html"
    context_object_name = "plans"
    login_url = "core:login"

    def get_queryset(self):
        return Plan.objects.filter(is_active=True).order_by("price_monthly")
