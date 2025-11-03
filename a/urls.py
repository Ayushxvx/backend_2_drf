from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from .views import *
from django.urls import path,include

r = DefaultRouter()
r.register(r'users',UserViewSet,basename="user")
r.register(r'posts',PostViewSet,basename="post")
r.register(r'comments',CommentViewSet,basename="comment")

urlpatterns = [
    path('',include(r.urls)),
    path("authenticate/",obtain_auth_token,name="authentication"),
    path("userdetails/",GetUserDetails.as_view(),name="getuserdetails"),
    path("logout/",LogoutUser.as_view(),name="logoutuser")
]