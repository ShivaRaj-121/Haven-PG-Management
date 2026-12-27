from django.urls import include, path
from rest_framework.routers import DefaultRouter
from . import api_views as views

router = DefaultRouter()
router.register('managers', views.ManagerViewSet, basename='manager')
router.register('residents', views.ResidentViewSet, basename='resident')
router.register('cooks', views.CookViewSet, basename='cook')
router.register('rooms', views.RoomViewSet, basename='room')
router.register('allocations', views.AllocationViewSet, basename='allocation')
router.register('complaints', views.ComplaintViewSet, basename='complaint')
router.register('announcements', views.AnnouncementViewSet, basename='announcement')
router.register('food-menu', views.MealViewSet, basename='meal')
router.register('rent', views.RentViewSet, basename='rent')
router.register('notifications', views.NotificationViewSet, basename='notification')
urlpatterns = [path('auth/csrf/', views.csrf_token), path('auth/login/', views.sign_in),
               path('auth/logout/', views.sign_out), path('auth/me/', views.MeView.as_view()),
               path('auth/password-reset/', views.request_password_reset),
               path('auth/password-reset/confirm/', views.confirm_password_reset),
               path('auth/register-owner/', views.register_owner),
               path('property/', views.PropertySettingsView.as_view()),
               path('property/logo/', views.PropertyLogoView.as_view()),
               path('my-room/', views.MyRoomView.as_view()), path('', include(router.urls))]
