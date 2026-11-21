from .models import Actor


def actors_context(request):
    return {
        "site_name": "ActorsSystem",
        "actors_count": Actor.objects.count(),
    }
