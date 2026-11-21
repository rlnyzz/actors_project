from django.db import models
from django.db.models import Case, When, Value, BooleanField
from django.utils.text import slugify
from unidecode import unidecode
from django.urls import reverse


class ActorQuerySet(models.QuerySet):
    """Кастомный QuerySet для актеров."""

    def active(self):
        """Возвращает только свободных актеров."""
        return self.filter(status=self.model.Status.FREE)

    def by_role(self, role):
        """Фильтрует по амплуа (без учета регистра)."""
        return self.filter(role_type__icontains=role)


class ActorManager(models.Manager.from_queryset(ActorQuerySet)):
    """Менеджер для модели Actor."""
    pass


class Actor(models.Model):
    full_name = models.CharField(
        max_length=200,
        verbose_name="ФИО"
    )
    age = models.PositiveIntegerField(
        verbose_name="Возраст",
        help_text="Укажите полный возраст актера."
    )
    role_type = models.CharField(
        max_length=120,
        verbose_name="Амплуа"
    )

    class Status(models.TextChoices):
        FREE = "free", "Свободен"
        BUSY = "busy", "Занят"
        VACATION = "vacation", "В отпуске"

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.FREE,
        verbose_name="Статус занятости"
    )

    # Вычисляемое поле для актеров
    is_veteran = models.GeneratedField(
        expression=Case(
            When(age__gte=60, then=Value(True)),
            default=Value(False),
            output_field=BooleanField(),
        ),
        output_field=BooleanField(),
        db_persist=True,
        verbose_name="Ветеран (60+)"
    )

    # Подключаем кастомный менеджер
    objects = ActorManager()

    def __str__(self):
        return f"{self.full_name} ({self.role_type})"

    class Meta:
        verbose_name = "Актер"
        verbose_name_plural = "Актеры"
        ordering = ["full_name"]


class Movie(models.Model):
    title = models.CharField(
        max_length=200,
        verbose_name="Название фильма"
    )
    year = models.PositiveIntegerField(
        verbose_name="Год выпуска"
    )
    genre = models.CharField(
        max_length=100,
        verbose_name="Жанр"
    )
    actors = models.ManyToManyField(
        Actor,
        related_name="movies",
        verbose_name="Актеры"
    )

    # Поле для слага
    slug = models.SlugField(
        max_length=180,
        unique=True,
        blank=True,
        editable=False,
        verbose_name="URL-идентификатор"
    )

    def save(self, *args, **kwargs):
        if not self.slug:
            transliterated = unidecode(self.title)
            base_slug = slugify(transliterated) or "movie"
            self.slug = f"{base_slug}-{self.year}"
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("actors:movie_detail", kwargs={"slug": self.slug})

    def __str__(self):
        return f"{self.title} ({self.year})"

    class Meta:
        verbose_name = "Фильм"
        verbose_name_plural = "Фильмы"
