from django.shortcuts import render
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView
)
from django.urls import reverse_lazy
from django.db.models import Count, Q, Avg, F
from actors_booking.utils import DataMixin
from actors.models import Actor, Movie


# 1. Список актеров (ListView)
class ActorListView(DataMixin, ListView):
    model = Actor
    template_name = "actors/actor_list.html"
    context_object_name = "actors"
    title_page = "База актеров"

    def get_queryset(self):
        queryset = super().get_queryset()

        # 1. Поиск по имени
        search_query = self.request.GET.get("q", "").strip()
        if search_query:
            queryset = queryset.filter(
                Q(full_name__icontains=search_query) |
                Q(role_type__icontains=search_query)
            )

        # 2. СОРТИРОВКА (обновленный блок)
        sort_param = self.request.GET.get("sort", "name")

        if sort_param == "age_desc":
            queryset = queryset.order_by("-age")   # По убыванию
        elif sort_param == "age_asc":
            queryset = queryset.order_by("age")    # По возрастанию
        else:
            queryset = queryset.order_by("full_name") # По имени

        return queryset


# 2. Детали актера (DetailView + DataMixin)
class ActorDetailView(DataMixin, DetailView):
    model = Actor
    template_name = "actors/actor_detail.html"
    context_object_name = "actor"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Динамический заголовок
        return self.get_mixin_context(
            context, title=f"Профиль: {self.object.full_name}"
        )


# 3. Список фильмов (ListView + DataMixin)
class MovieListView(DataMixin, ListView):
    model = Movie
    template_name = "actors/movie_list.html"
    context_object_name = "movies"
    title_page = "Фильмография"
    paginate_by = 6


# 4. Детали фильма (DetailView + DataMixin)
class MovieDetailView(DataMixin, DetailView):
    model = Movie
    template_name = "actors/movie_detail.html"
    context_object_name = "movie"
    slug_url_kwarg = "slug"
    slug_field = "slug"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(context, title=f"Фильм: {self.object.title}")


# 5. Статистика (TemplateView адаптированный)
class StatisticsView(DataMixin, ListView):
    model = Actor
    template_name = "actors/statistics.html"
    context_object_name = "stats"
    title_page = "Статистика"

    def get_queryset(self):
        return Actor.objects.values("role_type").annotate(count=Count("id")).order_by("-count")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["total"] = Actor.objects.count()
        context["avg_age"] = round(Actor.objects.aggregate(avg=Avg("age"))["avg"] or 0, 1)
        context["actors_with_future_age"] = Actor.objects.annotate(future_age=F("age") + 5)

        selected_role = self.request.GET.get("role")
        if selected_role:
            context["selected_role"] = selected_role
            context["role_actors"] = Actor.objects.filter(role_type=selected_role)

        return context


# 6. Создание актера (CreateView + DataMixin)
class ActorCreateView(DataMixin, CreateView):
    model = Actor
    fields = ["full_name", "age", "role_type", "status"]
    template_name = "actors/actor_form.html"
    success_url = reverse_lazy("actors:list")
    title_page = "Добавление актера"


# 7. Редактирование актера (UpdateView + DataMixin)
class ActorUpdateView(DataMixin, UpdateView):
    model = Actor
    fields = ["full_name", "age", "role_type", "status"]
    template_name = "actors/actor_form.html"
    success_url = reverse_lazy("actors:list")
    title_page = "Редактирование актера"


# 8. Главная страница (TemplateView + DataMixin) - в файле homepage/views.py
