from rest_framework import serializers

from decimal import Decimal
from .services import apply_config, _validate_for_apply, _validate_snapshot, publish_config, ConfigError
from .models import Station, StationConfig, StationStatus

class StationSerializer(serializers.ModelSerializer):
    """Базовый сериализатор для CRUD операций со Станцией."""
    station_status_display = serializers.CharField(
        source='get_station_status_display', 
        read_only=True
    )

    class Meta:
        model = Station
        fields = [
            'id',
            'location',
            'station_status',
            'station_status_display',
            'current_applied_config_version'
            ]
        read_only_fields = ['current_applied_config_version']

class SlotSnapshotSerializer(serializers.Serializer):
    """
    Сериализатор Ячейки (Slot serializer) внутри снапшота конфигурации.
    """
    controller_id = serializers.IntegerField(
        min_value=1,
        help_text="ID КОнтроллера Станции"
    )
    controller_channel_num = serializers.IntegerField(
        min_value=1,
        max_value=16,
        help_text="Номер канала Контроллера (1-16)"
    )
    slot_number = serializers.IntegerField(
        min_value=1,
        max_value=16,
        help_text="Номер Ячейки на Станции (1-16)"
    )


class StationConfigPublishSerializer(serializers.ModelSerializer):
    """
    Сериализатор для публикации новой Конфигурации Станции.
    Вадидация данных до передачи в stations/services
    """
    snapshot = serializers.JSONField(
        help_text=(
            "JSON-снапшот стурктуры ячейки: контроллер, канал контроллера, номер слота на станции"
        )
    )

    class Meta:
        model = StationConfig
        fields = ['snapshot']

    def validate_snapshot(self, value):
        if not isinstance(value, dict):
            raise serializers.ValidationError("Снапшот требует наличие JSON")
        slots = value.get("slots")
        if not isinstance(value, dict) or len(slots) == 0:
            raise serializers.ValidationError(
                {
                    'slots': "Снапшот должен содержать непустой список"
                }
            )

        def create(self, validated_data):
            """
            Создаёт конфигурацию через сервисный слой publish_config.

            created_by берётся из self.context['request'].user,
            который устанавливается ViewSet при создании экземпляра сериализатора.
            station передаётся через URL kwargs во ViewSet.
            """
            request = self.context.get('request')
            station = self.context.get('station')

            if not request or not hasattr(request, 'user'):
                raise serializers.ValidationError("Невозможно определить автора конфигурации")

            if station is None:
                raise serializers.ValidationError("Отсутствует Станция в конфигурации")

            config = publish_config(
                station=station,
                snapshot=validated_data['snapshot'],
                created_by=request.user
            )

            return config


class StationConfigApplySerializer(serializers.Serializer):
    """
    Сериализатор применяемой конфигурации Станции.
    ID конфигурации извлекаем из DRF-request
    """
    def validate(self, attrs):
        """
        Проверка наличия конфигурации в данных из Request
        """
        config = self.context.get('config')
        if config is None:
            raise serializers.ValidationError(
                "Обеъект конфигурации не передан в сериализатор"
            )
        return attrs
    
    def create(self, validated_data):
        """
        применяем конфигурации с использованием сервиса Станции (station/services.py)
        Возвращаем applied-конфигурацию
        """
        config = self.context['config']
        try:
            applied_config = apply_config(config)
            return applied_config
        except ConfigError as e:
            # Конвертируем бизнес-ошибку сервиса в ошибку валидации API (HTTP 400)
            raise serializers.ValidationError(str(e))
        except Exception as e:
            # На случай непредвиденных ошибок БД (например, нарушение constraints)
            raise serializers.ValidationError(
                f"Внутренняя ошибка при применении конфигурации: {str(e)}"
            )


class StationConfigReadSerializer(serializers.ModelSerializer):
    """
    Сериализатор для чтения конфигураций станции.
    Используется для вывода списка версий, детальной информации
    и получения текущей примененной конфигурации.
    
    Все поля доступны только для чтения (read_only).
    """
    # Человекочитаемый статус, чтобы не ходить каждый паз в бд
    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True
    )

    created_by_username = serializers.CharField(
        source='created_by.username',
        read_only=True,
        allow_null=True
    )

    class Meta:
        model = StationConfig
        fields = [
            'id',
            'station',
            'version_number',
            'status',
            'status_display',
            'snapshot',
            'created_by',
            'created_by_username',
            'created_at'
        ]
        read_only_fields = fields
