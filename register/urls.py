from django.urls import path
from .views import register_truck, my_view, user_info, menu_add, get_all_trucks, get_truck_by_id, update_truck

# views 연결
urlpatterns = [
    path('trucks/', register_truck),
    path('view/', my_view),
    path('user-info/', user_info),
    path('menu-add/', menu_add),
    path('truck-list/', get_all_trucks), 
    path('get-truck/', get_truck_by_id), 
    path('truck-update/', update_truck)
]
