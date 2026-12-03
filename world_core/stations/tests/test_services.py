import pytest
from stations.models import Station, StationConfig, ConfigStatus, StationStatus
from stations.services import ConfigError, duplicate_config, _validate_for_apply, _validate_snapshot, publish_config, apply_config


@pytest.mark.django_db
class TestPublishedConfig:
    """
    Юнит-тесты Station_services
    """
    def test_config_has_published_status(self, station, station_config):
        pass

    def test_config_change_publish_to_applied(self, station, station_config):
        pass


