from django.shortcuts import render
from .serializers import *
from rest_framework import viewsets,permissions,status
from django.contrib.auth.models import User
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated,IsAuthenticatedOrReadOnly,AllowAny
from rest_framework.response import Response
from rest_framework.parsers import FormParser,MultiPartParser
from rest_framework.decorators import action
from django.shortcuts import get_object_or_404
from .permissions import IsAuthorOrReadOnly
from .models import *

# Create your views here.
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_permissions(self):
        if self.action == "create":
            return [AllowAny()]
        return [IsAuthorOrReadOnly()]

class GetUserDetails(APIView):
    permission_classes = [IsAuthenticated]

    def get(self,request):
        user = request.user
        return Response({
            'id':user.id,
            'username':user.username
        })
    
class LogoutUser(APIView):
    permission_classes = [IsAuthenticated]

    def post(self,request):
        user = request.user
        user.auth_token.delete()
        return Response({
            'message':"User logged out successfully"
        },status=status.HTTP_200_OK)
    
class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    permission_classes = [IsAuthorOrReadOnly]
    serializer_class = CommentSerializer

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all().order_by('-created_at')
    permission_classes = [IsAuthorOrReadOnly]
    serializer_class = PostSerializer
    parser_classes = [FormParser,MultiPartParser]    

    def get_serializer_context(self):
        return {'request': self.request}

    def perform_create(self,serializer):
        serializer.save(author=self.request.user)

    @action(detail=True,methods=['post'],permission_classes=[IsAuthenticated])
    def like(self,request,pk=None):
        post = get_object_or_404(Post,pk=pk)
        user = request.user

        Dislike.objects.filter(post=post,author=user).delete()

        like,created = Like.objects.get_or_create(post=post,author=user)
        if not created:
            like.delete()
            return Response({'message':"Like Removed"},status=status.HTTP_200_OK)
        
        return Response({'message':"Like Added"},status=status.HTTP_201_CREATED)
    
    @action(detail=True,methods=['post'],permission_classes=[IsAuthenticated])
    def dislike(self,request,pk=None):
        post = get_object_or_404(Post,pk=pk)
        user = request.user

        Like.objects.filter(post=post,author=user).delete()

        dislike,created = Dislike.objects.get_or_create(post=post,author=user)
        if not created:
            dislike.delete()
            return Response({'message':"Dislike Removed"},status=status.HTTP_200_OK)
        
        return Response({'message':"Dislike Added"},status=status.HTTP_201_CREATED)
    
    @action(detail=True,methods=['post'],permission_classes=[IsAuthenticatedOrReadOnly])
    def reactions(self,request,pk=None):
        post = get_object_or_404(Post,pk=pk)
        return Response({
            'like_count':post.likes.count(),
            'dislike_count':post.dislikes.count()
        })