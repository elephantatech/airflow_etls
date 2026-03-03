import io

import pandas as pd
import pytest

from dags.jsonplaceholder_dag import (
    dag,
    extract_data,
    load_data,
    transform_data,
)


@pytest.fixture
def mock_ti():
    """A mock TaskInstance backed by a simple dict for xcom storage."""
    from unittest.mock import MagicMock

    ti = MagicMock()
    xcom_store = {}

    def xcom_push(key, value):
        xcom_store[key] = value

    def xcom_pull(task_ids=None, key=None):
        return xcom_store.get(key)

    ti.xcom_push = xcom_push
    ti.xcom_pull = xcom_pull
    ti._xcom_store = xcom_store
    return ti


class TestExtractData:
    def test_success(self, mocker, mock_ti):
        mock_response = mocker.MagicMock()
        mock_response.json.return_value = [
            {"userId": 1, "id": 1, "title": "test", "body": "test body"}
        ]
        mock_response.raise_for_status.return_value = None
        mock_get = mocker.patch(
            "dags.jsonplaceholder_dag.requests.get", return_value=mock_response
        )

        extract_data(ti=mock_ti)

        mock_get.assert_called_once_with("https://jsonplaceholder.typicode.com/posts")
        assert mock_ti._xcom_store["api_data"] == [
            {"userId": 1, "id": 1, "title": "test", "body": "test body"}
        ]

    def test_api_error_propagates(self, mocker, mock_ti):
        mock_response = mocker.MagicMock()
        mock_response.raise_for_status.side_effect = Exception("API error")
        mocker.patch(
            "dags.jsonplaceholder_dag.requests.get", return_value=mock_response
        )

        with pytest.raises(Exception, match="API error"):
            extract_data(ti=mock_ti)


class TestTransformData:
    def test_correct_dataframe(self, mock_ti):
        mock_ti._xcom_store["api_data"] = [
            {"userId": 1, "id": 1, "title": "test", "body": "test body"},
            {"userId": 2, "id": 2, "title": "test2", "body": "test body2"},
        ]

        transform_data(ti=mock_ti)

        result = pd.read_json(io.StringIO(mock_ti._xcom_store["transformed_data"]))
        assert result.shape == (2, 4)
        assert list(result.columns) == ["userId", "id", "title", "body"]

    def test_empty_input(self, mock_ti):
        mock_ti._xcom_store["api_data"] = []

        transform_data(ti=mock_ti)

        result = pd.read_json(io.StringIO(mock_ti._xcom_store["transformed_data"]))
        assert result.empty


class TestLoadData:
    def test_csv_write(self, mocker, mock_ti):
        mock_ti._xcom_store["transformed_data"] = pd.DataFrame(
            [{"userId": 1, "id": 1, "title": "test", "body": "test body"}]
        ).to_json(date_format="iso")

        mocker.patch("dags.jsonplaceholder_dag.os.makedirs")
        mock_to_csv = mocker.patch("pandas.DataFrame.to_csv")

        load_data(ti=mock_ti)

        mock_to_csv.assert_called_once()

    def test_directory_creation(self, mocker, mock_ti):
        mock_ti._xcom_store["transformed_data"] = pd.DataFrame(
            [{"userId": 1, "id": 1, "title": "test", "body": "test body"}]
        ).to_json(date_format="iso")

        mock_makedirs = mocker.patch("dags.jsonplaceholder_dag.os.makedirs")
        mocker.patch("pandas.DataFrame.to_csv")

        load_data(ti=mock_ti)

        mock_makedirs.assert_called_once_with("/opt/airflow/data", exist_ok=True)


class TestDagStructure:
    def test_dag_loads(self):
        assert dag is not None
        assert dag.dag_id == "jsonplaceholder_data_pipeline"

    def test_correct_task_count(self):
        assert len(dag.tasks) == 3

    def test_task_dependencies(self):
        extract = dag.get_task("extract_data")
        transform = dag.get_task("transform_data")
        load = dag.get_task("load_data")

        assert transform.task_id in [t.task_id for t in extract.downstream_list]
        assert load.task_id in [t.task_id for t in transform.downstream_list]
