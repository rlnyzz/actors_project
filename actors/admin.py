from django.contrib import admin
from django.db.models import Count
from .models import Actor, Movie


class MovieInline(admin.TabularInline):
    """Отображение фильмов на странице актера (встроенная форма)."""
    model = Movie.actors.through
    extra = 0
    can_delete = False
    verbose_name = "Фильм"
    verbose_name_plural = "Фильмография"


@admin.register(Actor)
class ActorAdmin(admin.ModelAdmin):
    # Настройки списка
    list_display = (
        "id",
        "full_name",
        "age",
        "role_type",
        "status",
        "is_veteran",
        "movies_count"
    )
    list_display_links = ("full_name",)
    list_editable = ("status",)
    search_fields = ("full_name", "role_type")
    list_filter = ("role_type", "status", "is_veteran")
    ordering = ("full_name",)
    list_per_page = 10

    # Поля только для чтения
    readonly_fields = ("id", "is_veteran")

    # Встроенные формы
    inlines = (MovieInline,)

    # Массовое действие (ПР10)
    @admin.action(description="Сделать выбранных актеров свободными")
    def make_free(self, request, queryset):
        updated = queryset.update(status=Actor.Status.FREE)
        self.message_user(request, f"Обновлено актеров: {updated}.")

    actions = ("make_free",)

    # Оптимизация запросов (считаем фильмы для каждого актера одним запросом)
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(movies_count=Count("movies"))

    @admin.display(description="Кол-во фильмов", ordering="movies_count")
    def movies_count(self, obj):
        return obj.movies_count


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    # Настройки списка
    list_display = ("id", "title", "year", "genre", "slug")
    list_display_links = ("title",)
    search_fields = ("title", "genre")
    list_filter = ("year", "genre")
    ordering = ("-year",)
    list_per_page = 10

    # Поля только для чтения
    readonly_fields = ("id", "slug")

    # Удобный виджет для выбора актеров (ManyToMany)
    filter_horizontal = ("actors",)

    # Массовое действие для фильмов
    @admin.action(description="Установить год 2024")
    def set_year_2024(self, request, queryset):
        updated = queryset.update(year=2024)
        self.message_user(request, f"Обновлено фильмов: {updated}.")

    actions = ("set_year_2024",)
