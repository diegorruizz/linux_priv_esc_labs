import sys
from unittest.mock import MagicMock, patch

# Parchear docker.from_env antes de que se importe lab.py
mock_docker_client = MagicMock()
mock_docker_module = MagicMock()
mock_docker_module.from_env.return_value = mock_docker_client
sys.modules["docker"] = mock_docker_module
sys.modules["docker.errors"] = MagicMock()