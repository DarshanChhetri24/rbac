from django.urls import path
from .views import dashboard, signup
from .views import user_logout

urlpatterns = [
    path('dashboard/', dashboard, name='dashboard'),
    path('signup/', signup, name='signup'),
    path('logout/', user_logout, name='logout')
]
