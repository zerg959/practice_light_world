# stations/views.py

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Station, StationConfig
from .serializers import (
    StationConfigPublishSerializer,
    StationConfigApplySerializer,
    StationConfigReadSerializer,
    StationSerializer
)
from .permissions import IsAdminRole, IsAdminOrReadOnly


class StationConfigViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet для чтения и применения конфигураций.
    """
    serializer_class = StationConfigReadSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """
        Возвращает конфигурации, отфильтрованные по станции (если передан station_id),
        либо все конфигурации. Оптимизировано через select_related.
        """
        queryset = StationConfig.objects.select_related('created_by', 'station')
        station_id = self.request.query_params.get('station_id')
        if station_id is not None:
            queryset = queryset.filter(station_id=station_id)
        return queryset.order_by('-version_number')

    @action(
        detail=True,
        methods=['post'],
        url_path='apply',
        permission_classes=[permissions.IsAuthenticated, IsAdminRole]
    )
    def apply(self, request, pk=None):
        """
        POST /api/v1/stations/configs/{id}/apply/
        Применяет конкретную версию конфигурации.
        """
        config = self.get_object()

        # Передаем объект config через контекст в сериализатор
        serializer = StationConfigApplySerializer(
            data={}, 
            context={'config': config, 'request': request}
        )
        serializer.is_valid(raise_exception=True)
        applied_config = serializer.save()
        
        return Response(
            StationConfigReadSerializer(applied_config).data,
            status=status.HTTP_200_OK
        )


class StationViewSet(viewsets.ModelViewSet):
    """
    ViewSet для управления станциями и публикации конфигураций.
    """
    queryset = Station.objects.all()
    serializer_class = StationSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrReadOnly]
    # serializer_class для CRUD станции можно добавить позже, 
    # для MVP фокусируемся на конфигах.

    @action(
        detail=True,
        methods=['post'],
        url_path='configs/publish',
        permission_classes=[permissions.IsAuthenticated, IsAdminRole]
    )
    def publish_config(self, request, pk=None):
        """
        POST /api/v1/stations/{id}/configs/publish/
        Публикует новую версию конфигурации для станции. - Admin only
        """
        station = self.get_object()
        
        serializer = StationConfigPublishSerializer(
            data=request.data,
            context={'station': station, 'request': request}
        )
        serializer.is_valid(raise_exception=True)
        config = serializer.save()
        
        return Response(
            StationConfigReadSerializer(config).data,
            status=status.HTTP_201_CREATED
        )

    @action(
        detail=True,
        methods=['get'],
        url_path='current-config',
        permission_classes=[permissions.IsAuthenticated]
    )
    def current_config(self, request, pk=None):
        """
        GET /api/v1/stations/{id}/current-config/
        Возвращает текущую примененную конфигурацию станции. - All Auth users
        """
        station = self.get_object()
        config = station.current_applied_config_version
        
        if config is None:
            return Response(
                {"detail": "Для станции не применено ни одной конфигурации."},
                status=status.HTTP_404_NOT_FOUND
            )
            
        serializer = StationConfigReadSerializer(config)
        return Response(serializer.data, status=status.HTTP_200_OK)