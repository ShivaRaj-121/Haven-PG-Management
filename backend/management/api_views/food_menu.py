from django.db import transaction
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response
from ..models import Meal, User
from ..serializers import MealSerializer
from .common import MANAGEMENT, PropertyViewSet

class MealViewSet(PropertyViewSet):
    queryset = Meal.objects.all()
    serializer_class = MealSerializer
    roles = None

    def check_permissions(self, request):
        super().check_permissions(request)
        if request.method not in ('GET', 'HEAD', 'OPTIONS') and self.action != 'exchange' and request.user.role not in MANAGEMENT:
            raise PermissionDenied()

    @action(detail=False, methods=['post'])
    @transaction.atomic
    def exchange(self, request):
        if request.user.role not in (*MANAGEMENT, User.Role.COOK):
            raise PermissionDenied()
        try:
            first_id, second_id = int(request.data['first']), int(request.data['second'])
        except (KeyError, ValueError, TypeError):
            raise ValidationError('Choose two meal slots.')
        if first_id == second_id:
            raise ValidationError('Choose two different meal slots.')
        meals = list(self.get_queryset().select_for_update().filter(pk__in=[first_id, second_id]).order_by('pk'))
        if len(meals) != 2:
            raise ValidationError('Both meal slots must belong to this property.')
        meals[0].food, meals[1].food = meals[1].food, meals[0].food
        for meal in meals:
            meal.save(update_fields=['food'])
        return Response(self.get_serializer(meals, many=True).data)
