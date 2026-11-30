import pytest
from fastapi.testclient import TestClient

import data_updater
from expertRules import evaluateRules


def makeIndicators(**overrides) -> dict:
    base = {"year": 2024, "compareYear": 2019, "totalPopulation": 1000, "childrenShare": 15.0,
            "seniorsShare": 15.0, "agingIndex": 100, "preschoolChange": 0.0, "schoolAgeChange": 0.0}
    return base | overrides


def adviceIds(**overrides) -> list[str]:
    return [a["id"] for a in evaluateRules(makeIndicators(**overrides))]


def testNeutralMunicipalityGetsNoAdvice():
    assert adviceIds() == []


@pytest.mark.parametrize("agingIndex, severity", [(130, "warning"), (180, "critical")])
def testAgingRule(agingIndex, severity):
    result = evaluateRules(makeIndicators(agingIndex=agingIndex))
    assert result[0]["id"] == "aging" and result[0]["severity"] == severity


def testPreschoolGrowthAndDecline():
    assert adviceIds(preschoolChange=20) == ["preschoolGrowth"]
    assert adviceIds(preschoolChange=-20) == ["preschoolDecline"]


def testSchoolGrowth():
    assert adviceIds(schoolAgeChange=15) == ["schoolGrowth"]


@pytest.fixture
def client(tmp_path, monkeypatch):
    dbPath = tmp_path / "test.db"
    data_updater.saveToDb(data_updater.cleanData(data_updater.createMockData()), dbPath)
    monkeypatch.setattr("main.DB_PATH", dbPath)
    from main import app
    return TestClient(app)


def testSearchAndDetail(client):
    found = client.get("/api/municipalities", params={"q": "Jesen"}).json()
    assert found == [{"code": 539384, "name": "Jesenice"}]

    detail = client.get("/api/municipality/539384").json()
    assert len(detail["pyramid"]) == 18
    assert {"preschoolGrowth", "schoolGrowth"} <= {a["id"] for a in detail["advice"]}


def testAgingVillageGetsAgingAdvice(client):
    detail = client.get("/api/municipality/500011").json()
    assert "aging" in [a["id"] for a in detail["advice"]]


def testUnknownMunicipality(client):
    assert client.get("/api/municipality/1").status_code == 404
