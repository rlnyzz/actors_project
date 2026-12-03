class DataMixin:
    """Примесь для унификации заголовков и пагинации."""
    title_page = None
    paginate_by = 4  # По 4 актера на страницу
    extra_context = {}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.title_page:
            self.extra_context["title"] = self.title_page

    def get_mixin_context(self, context, **kwargs):
        if self.title_page:
            context["title"] = self.title_page
        context.update(kwargs)
        return context
