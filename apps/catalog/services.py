from django.contrib.auth import get_user_model

from apps.collection.models import CollectionItem


def get_issue_detail_context(user, issue):
    """Contexto compartido por la ficha pública y el panel de la colección."""
    collector_model = get_user_model()
    held_states = [
        CollectionItem.State.OWNED,
        CollectionItem.State.DUPLICATED,
    ]
    item = None
    if user.is_authenticated:
        item = CollectionItem.objects.filter(
            collector=user, issue=issue
        ).first()

    can_view_collections = user.is_authenticated
    if can_view_collections:
        visible_collectors = collector_model.objects.filter(
            is_active=True,
            show_collection=True,
        ).exclude(pk=user.pk)
        owners = (
            visible_collectors.filter(
                collection_items__issue=issue,
                collection_items__state=CollectionItem.State.DUPLICATED,
            )
            .distinct()
            .order_by("username")
        )
        seekers = (
            visible_collectors.exclude(
                collection_items__issue=issue,
                collection_items__state__in=held_states,
            )
            .distinct()
            .order_by("username")
        )
    else:
        owners = collector_model.objects.none()
        seekers = collector_model.objects.none()

    return {
        "issue": issue,
        "item": item,
        "comics": issue.comics.select_related("character"),
        "schematics": issue.schematics.all(),
        "owners": owners,
        "seekers": seekers,
        "can_view_collections": can_view_collections,
    }
