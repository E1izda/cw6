from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from django.contrib.auth import get_user_model
from .models import Post, Comment

class PostSerializer(serializers.ModelSerializer):
	class Meta:
		model = Post
		fields = ['id', 'title', 'author', 'created_at', 'updated_at']	

class CommentSerializer(serializers.ModelSerializer):
	class Meta:
		model = Comment
		fields = ['id', 'post', 'author', 'created_at']	

class PostValidateSerializer(serializers.ModelSerializer):
	class Meta:
		model = Post
		fields = ['title', 'content', 'author_id', 'is_published']

	def validate_title(self, value):
		if len(value) < 5:
			raise ValidationError("Title must be at least 5 characters long.")
		return value