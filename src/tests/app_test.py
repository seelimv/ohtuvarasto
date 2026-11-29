"""Tests for the Flask warehouse interface."""

import pytest

from app import create_app


@pytest.fixture
def client():
    """Return a test client with an isolated in-memory warehouse list."""
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_etusivu_nayttaa_tyhjien_varastojen_viestin(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "Varastoja ei ole vielä luotu" in response.text


def test_varaston_luonti_nayttaa_nimen_ja_saldon(client):
    client.post("/varastot", data={"nimi": "Mehu", "tilavuus": "10"})

    response = client.get("/")
    assert "Mehu" in response.text
    assert "0.00 / 10.00" in response.text


@pytest.mark.parametrize(
    "nimi, tilavuus",
    [("", "10"), ("Mehu", "0"), ("Mehu", "abc"), ("Mehu", "inf")],
)
def test_varastoa_ei_luoda_virheellisilla_tiedoilla(client, nimi, tilavuus):
    client.post("/varastot", data={"nimi": nimi, "tilavuus": tilavuus})

    response = client.get("/")
    assert "Varastoja ei ole vielä luotu" in response.text
    assert 'class="viesti virhe"' in response.text


def test_tavaraa_voi_lisata_varastoon(client):
    client.post("/varastot", data={"nimi": "Mehu", "tilavuus": "10"})
    client.post("/varastot/1/lisaa", data={"maara": "4"})

    response = client.get("/")
    assert "4.00 / 10.00" in response.text


def test_tavaraa_voi_ottaa_varastosta(client):
    client.post("/varastot", data={"nimi": "Mehu", "tilavuus": "10"})
    client.post("/varastot/1/lisaa", data={"maara": "4"})
    client.post("/varastot/1/ota", data={"maara": "3"})

    response = client.get("/")
    assert "1.00 / 10.00" in response.text


def test_tyhjasta_varastosta_ottaminen_nayttaa_virheen(client):
    client.post("/varastot", data={"nimi": "Mehu", "tilavuus": "10"})
    client.post("/varastot/1/ota", data={"maara": "3"})

    response = client.get("/")
    assert "Varasto on tyhjä, mitään ei otettu" in response.text
    assert "0.00 / 10.00" in response.text


@pytest.mark.parametrize("maara", ["", "-1", "abc", "nan", "inf", "0"])
def test_virheellinen_maara_ei_muuta_saldoa(client, maara):
    client.post("/varastot", data={"nimi": "Mehu", "tilavuus": "10"})
    client.post("/varastot/1/lisaa", data={"maara": "4"})
    client.post("/varastot/1/ota", data={"maara": maara})

    response = client.get("/")
    assert "4.00 / 10.00" in response.text
    assert 'class="viesti virhe"' in response.text


def test_liian_suuri_lisays_hylataan(client):
    client.post("/varastot", data={"nimi": "Mehu", "tilavuus": "10"})
    client.post("/varastot/1/lisaa", data={"maara": "12"})

    response = client.get("/")
    assert "0.00 / 10.00" in response.text
    assert "Määrä ylittää varaston vapaan tilan" in response.text


def test_suurempi_otto_hylataan(client):
    client.post("/varastot", data={"nimi": "Mehu", "tilavuus": "10"})
    client.post("/varastot/1/lisaa", data={"maara": "4"})
    client.post("/varastot/1/ota", data={"maara": "10"})

    response = client.get("/")
    assert "4.00 / 10.00" in response.text
    assert "Määrä ylittää varaston saldon" in response.text


def test_tasmalleen_vapaa_tila_voidaan_tayttaa(client):
    client.post("/varastot", data={"nimi": "Mehu", "tilavuus": "10"})
    client.post("/varastot/1/lisaa", data={"maara": "10"})

    response = client.get("/")
    assert "10.00 / 10.00" in response.text
    assert "Varastoon lisättiin 10 yksikköä" in response.text


def test_tasmalleen_saldoa_vastaava_maara_voidaan_ottaa(client):
    client.post("/varastot", data={"nimi": "Mehu", "tilavuus": "10"})
    client.post("/varastot/1/lisaa", data={"maara": "4"})
    client.post("/varastot/1/ota", data={"maara": "4"})

    response = client.get("/")
    assert "0.00 / 10.00" in response.text
    assert "Varastosta otettiin 4 yksikköä" in response.text


def test_lomakkeet_rajoittavat_maaran_saatavilla_olevaan_tilaan(client):
    client.post("/varastot", data={"nimi": "Mehu", "tilavuus": "10"})
    client.post("/varastot/1/lisaa", data={"maara": "4"})

    response = client.get("/")
    assert 'name="maara" type="number" min="0.01" max="6.0"' in response.text
    assert 'name="maara" type="number" min="0.01" max="4.0"' in response.text


def test_usean_varaston_saldot_erillaan(client):
    client.post("/varastot", data={"nimi": "Mehu", "tilavuus": "10"})
    client.post("/varastot", data={"nimi": "Olut", "tilavuus": "20"})
    client.post("/varastot/2/lisaa", data={"maara": "5"})

    response = client.get("/")
    assert "Mehu" in response.text
    assert "Olut" in response.text
    assert "0.00 / 10.00" in response.text
    assert "5.00 / 20.00" in response.text
