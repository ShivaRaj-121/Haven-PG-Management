from rest_framework import mixins, serializers, status, viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView
from ..models import Allocation, Room, User
from ..serializers import AllocationSerializer, RoomSerializer
from ..services import assign_bed, release_bed
from .common import MANAGEMENT, PropertyPermission, PropertyViewSet

class MyRoomView(APIView):
    permission_classes = [PropertyPermission]

    def get(self, request):
        if request.user.role != User.Role.RESIDENT:
            raise PermissionDenied()
        allocation = Allocation.objects.select_related('room').filter(resident=request.user).first()
        if not allocation:
            return Response({'room': None, 'roommates': []})
        roommates = Allocation.objects.filter(room=allocation.room).exclude(resident=request.user).select_related('resident')
        return Response({'room': allocation.room.number, 'bed': allocation.bed,
            'roommates': [{'name': item.resident.display_name, 'phone': item.resident.phone} for item in roommates]})


class RoomViewSet(PropertyViewSet):
    queryset = Room.objects.all()
    serializer_class = RoomSerializer
    http_method_names = ['get', 'post', 'put', 'patch', 'head', 'options']


class AssignmentInput(serializers.Serializer):
    resident = serializers.IntegerField(min_value=1)
    room = serializers.IntegerField(min_value=1)
    bed = serializers.IntegerField(min_value=1)


class AllocationViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, mixins.DestroyModelMixin, viewsets.GenericViewSet):
    permission_classes = [PropertyPermission]
    roles = MANAGEMENT
    serializer_class = AllocationSerializer

    def get_queryset(self):
        return Allocation.objects.filter(room__property_id=self.request.user.property_id).select_related('room', 'resident')

    def create(self, request, *args, **kwargs):
        data = AssignmentInput(data=request.data)
        data.is_valid(raise_exception=True)
        allocation = assign_bed(request.user.property_id, data.validated_data['resident'],
                                data.validated_data['room'], data.validated_data['bed'])
        return Response(self.get_serializer(allocation).data, status=status.HTTP_201_CREATED)

    def perform_destroy(self, instance):
        release_bed(instance.resident)
