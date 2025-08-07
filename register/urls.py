from django.urls import path
from .views import register_truck, my_view, user_info, menu_add

# views 연결
urlpatterns = [
    path('trucks/', register_truck),
    path('view/', my_view),
    path('user-info/', user_info),
    path('menu-add/', menu_add),
]
