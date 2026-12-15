from django import template

from store.models import PdfDownload, Review, SiteVisit, Subscriber

register = template.Library()


@register.simple_tag
def get_admin_dashboard_stats():
    visits_count = SiteVisit.objects.count()
    downloads_count = PdfDownload.objects.count()
    leads_count = Subscriber.objects.count()
    max_val = max(visits_count, downloads_count, leads_count, 1)

    leads = list(
        Subscriber.objects.select_related("pack")
        .order_by("-created_at")[:5]
    )
    pending_reviews = list(
        Review.objects.filter(is_published=False).order_by("-created_at")[:5]
    )
    pending_reviews_count = Review.objects.filter(is_published=False).count()

    return {
        "visits_count": visits_count,
        "downloads_count": downloads_count,
        "leads_count": leads_count,
        "visits_pct": round((visits_count / max_val) * 100),
        "downloads_pct": round((downloads_count / max_val) * 100),
        "leads_pct": round((leads_count / max_val) * 100),
        "leads": leads,
        "pending_reviews": pending_reviews,
        "pending_reviews_count": pending_reviews_count,
    }


@register.simple_tag
def get_unique_visitors_count():
    return SiteVisit.objects.values("session_key").distinct().count()
