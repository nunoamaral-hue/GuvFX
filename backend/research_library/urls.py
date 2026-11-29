from django.urls import path

from research_library import views

urlpatterns = [
    path("sources/", views.LibrarySourceListCreateView.as_view(), name="library-source-list-create"),
    path("sources/<int:source_id>/", views.LibrarySourceDetailView.as_view(), name="library-source-detail"),
    path("discover/", views.LibraryDiscoverView.as_view(), name="library-discover"),
    path("propose/", views.LibraryProposeView.as_view(), name="library-propose"),
    path("hypotheses/<int:hyp_id>/", views.LibraryHypothesisDetailView.as_view(), name="library-hypothesis-detail"),
]
