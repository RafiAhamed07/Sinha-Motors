from django.db.models import Q
from django.views.generic import DetailView, ListView

from apps.blog.models import Category, Post


class BlogListView(ListView):
    """Articles, buying guides and automotive news."""

    model = Post
    template_name = "pages/blog_list.html"
    context_object_name = "posts"
    paginate_by = 9

    def get_queryset(self):
        qs = (
            Post.objects.filter(is_published=True)
            .select_related("category")
            .order_by("-published_at", "-created_at")
        )

        cat_slug = self.request.GET.get("category")
        if cat_slug:
            qs = qs.filter(category__slug=cat_slug)

        query = self.request.GET.get("q")
        if query:
            qs = qs.filter(
                Q(title__icontains=query)
                | Q(excerpt__icontains=query)
                | Q(body__icontains=query)
            )

        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.all().order_by("name")
        context["selected_category"] = self.request.GET.get("category", "")
        context["query"] = self.request.GET.get("q", "")
        return context


class BlogDetailView(DetailView):
    """Article detail page with reading time, author and share links."""

    model = Post
    template_name = "pages/blog_detail.html"
    context_object_name = "post"

    def get_queryset(self):
        return Post.objects.filter(is_published=True).select_related("category")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["related_posts"] = (
            Post.objects.filter(is_published=True)
            .exclude(pk=self.object.pk)
            .filter(category=self.object.category)
            .order_by("-published_at")[:3]
        )
        if not context["related_posts"]:
            context["related_posts"] = (
                Post.objects.filter(is_published=True)
                .exclude(pk=self.object.pk)
                .order_by("-published_at")[:3]
            )
        return context
