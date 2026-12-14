from django.urls import path
from . import views

urlpatterns = [
    path("", views.list_list, name="lists"),
    path("create/", views.list_create, name="list_create"),
    path("<int:list_id>/", views.list_detail, name="list_detail"),
    path("<int:list_id>/share/", views.list_share, name="list_share"),
    path("<int:list_id>/share/<int:user_id>/remove/", views.list_unshare, name="list_unshare"),
    path("<int:list_id>/rename/", views.list_rename, name="list_rename"),
    path("<int:list_id>/delete/", views.list_delete, name="list_delete"),
    path("<int:list_id>/items/add/", views.item_add, name="item_add"),
    path("<int:list_id>/items/<int:item_id>/edit/", views.item_edit, name="item_edit"),
    path("<int:list_id>/items/<int:item_id>/toggle/", views.item_toggle, name="item_toggle"),
    path("<int:list_id>/items/<int:item_id>/delete/", views.item_delete, name="item_delete"),
    path("<int:list_id>/items/reorder/", views.item_reorder, name="item_reorder"),
    path("<int:list_id>/items/clear-completed/", views.item_clear_completed, name="item_clear_completed"),
]
