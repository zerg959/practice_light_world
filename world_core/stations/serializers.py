from rest_framework import serializers

from decimal import Decimal
from .services import apply_config, _validate_for_apply, _validate_snapshot, publish_config, ConfigError
from .models import Station, StationConfig, StationStatus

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
            if not isinstance(value, list) or len(slots) == 0:
                raise serializers.ValidationError(
                    {
                        'slots': "Снапшот должен содержать непустой список"
                    }
                )
            
            def create(self, validated_data):
                pass

            