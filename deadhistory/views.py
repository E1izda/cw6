from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status, permissions
from .models import Post, Comment
from .serializers import (
    PostSerializer,
    PostValidateSerializer,
    CommentSerializer
)
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticatedOrReadOnly, BasePermission
from django.db import transaction


class IsAuthorOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return getattr(obj, "author", None) == request.user


class CustomPagination(PageNumberPagination):
    page_size = 10

    def get_paginated_response(self, data):
        return Response({
            "total": self.page.paginator.count,
            "next": self.get_next_link(),
            "previous": self.get_previous_link(),
            "results": data,
        })


class PostListCreateAPIView(ListCreateAPIView):
    pagination_class = CustomPagination
    permission_classes = (IsAuthenticatedOrReadOnly,)

    def get_queryset(self):
        qs = Post.objects.select_related("author").prefetch_related("comments").all()
        user = getattr(self.request, "user", None)
        if not user or not user.is_authenticated:
            return qs.filter(is_published=True)
        return qs

    def get_serializer_class(self):
        return PostSerializer

    def create(self, request, *args, **kwargs):
        serializer = PostValidateSerializer(data=request.data, context={"request": request})
        if not serializer.is_valid():
            return Response(status=status.HTTP_400_BAD_REQUEST, data=serializer.errors)

        data = serializer.validated_data
        author = request.user if request.user.is_authenticated else None
        if data.get("author_id"):
            author = None

        with transaction.atomic():
            post = Post.objects.create(
                title=data["title"],
                body=data["body"],
                is_published=data.get("is_published", False),
                author_id=data.get("author_id") if data.get("author_id") else (author.id if author else None),
            )

        return Response(status=status.HTTP_201_CREATED, data=PostSerializer(post, context={"request": request}).data)


class PostDetailAPIView(RetrieveUpdateDestroyAPIView):
    lookup_field = "id"
    permission_classes = (IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly)

    def get_queryset(self):
        return Post.objects.select_related("author").prefetch_related("comments").all()

    def get_serializer_class(self):
        return PostSerializer

    def update(self, request, *args, **kwargs):
        post = self.get_object()
        if post.author != request.user:
            return Response(status=status.HTTP_403_FORBIDDEN)

        serializer = PostValidateSerializer(data=request.data, context={"request": request})
        if not serializer.is_valid():
            return Response(status=status.HTTP_400_BAD_REQUEST, data=serializer.errors)

        data = serializer.validated_data
        post.title = data["title"]
        post.body = data["body"]
        post.is_published = data.get("is_published", post.is_published)
        if data.get("author_id") and request.user.is_staff:
            post.author_id = data.get("author_id")
        post.save()
        return Response(status=status.HTTP_200_OK, data=PostDetailSerializer(post, context={"request": request}).data)


class CommentListCreateAPIView(ListCreateAPIView):
    permission_classes = (IsAuthenticatedOrReadOnly,)

    def get_post(self):
        return get_object_or_404(Post, id=self.kwargs.get("post_id"))

    def get_queryset(self):
        post = self.get_post()
        qs = post.comments.select_related("author").all()
        user = getattr(self.request, "user", None)
        if not user or not user.is_authenticated:
            return qs.filter(is_approved=True)
        return qs

    def get_serializer_class(self):
        return CommentSerializer

    def create(self, request, *args, **kwargs):
        post = self.get_post()
        serializer = CommentSerializer(data={**request.data, "post_id": post.id}, context={"request": request})
        if not serializer.is_valid():
            return Response(status=status.HTTP_400_BAD_REQUEST, data=serializer.errors)

        data = serializer.validated_data
        author = request.user if request.user.is_authenticated else None
        if not author:
            return Response(status=status.HTTP_401_UNAUTHORIZED)

        comment = Comment.objects.create(
            post=post,
            author=author,
            body=data["body"],
            is_approved=data.get("is_approved", False) if getattr(request.user, "is_staff", False) else False,
        )

        return Response(status=status.HTTP_201_CREATED, data=CommentSerializer(comment, context={"request": request}).data)



