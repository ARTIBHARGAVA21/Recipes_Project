
from rest_framework.permissions import BasePermission

class IsCreatorOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        # Allow list and retrieve to any; modifications only for creators
        if request.method in ('POST','PUT','PATCH','DELETE'):
            user = request.user
            return user and user.is_authenticated and getattr(user, 'profile', None) and user.profile.role == 'creator'
        return True

    def has_object_permission(self, request, view, obj):
        if request.method in ('PUT','PATCH','DELETE'):
            return obj.creator == request.user
        return True
