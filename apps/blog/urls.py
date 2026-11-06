from django.urls import path

from apps.blog.views import BlogDetailView, BlogListView

app_name = "blog"

urlpatterns = [
    path("", BlogListView.as_view(), name="post_list"),
    path("<slug:slug>/", BlogDetailView.as_view(), name="post_detail"),
]
