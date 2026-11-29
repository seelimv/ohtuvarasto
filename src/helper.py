"""Form validation and warehouse operations for the Flask interface."""

from math import isfinite

from flask import current_app, flash

from varasto import Varasto


def kasittele_varaston_luonti(lomake):
    """Validate and create a warehouse from form values."""
    tiedot = lue_varaston_tiedot(lomake)
    if tiedot is None:
        return

    nimi, tilavuus = tiedot
    varastot = current_app.extensions["varastot"]
    varasto_id = max(varastot, default=0) + 1
    varastot[varasto_id] = {"nimi": nimi, "varasto": Varasto(tilavuus)}
    flash(f"Varasto '{nimi}' luotiin.", "onnistui")


def lue_varaston_tiedot(lomake):
    """Read and validate a warehouse name and capacity from form values."""
    nimi = lomake.get("nimi", "").strip()
    tilavuus = lue_maara(lomake.get("tilavuus", ""))
    if not nimi:
        flash("Anna varastolle nimi.", "virhe")
        return None
    if tilavuus is None or tilavuus <= 0:
        flash("Tilavuuden tulee olla positiivinen luku.", "virhe")
        return None
    return nimi, tilavuus


def kasittele_lisaaminen(varasto_id, maara_arvo):
    """Validate a stock addition and update the selected warehouse."""
    varasto = hae_varasto(varasto_id)
    maara = lue_maara(maara_arvo)
    if varasto is None:
        return
    if maara is None or maara <= 0:
        flash("Lisättävän määrän tulee olla positiivinen luku.", "virhe")
        return
    if maara > varasto.paljonko_mahtuu():
        flash("Määrä ylittää varaston vapaan tilan.", "virhe")
        return

    varasto.lisaa_varastoon(maara)
    flash(f"Varastoon lisättiin {maara:g} yksikköä.", "onnistui")


def kasittele_ottaminen(varasto_id, maara_arvo):
    """Validate a stock removal and update the selected warehouse."""
    varasto = hae_varasto(varasto_id)
    maara = lue_maara(maara_arvo)
    if varasto is None:
        return
    if maara is None or maara <= 0:
        flash("Otettavan määrän tulee olla positiivinen luku.", "virhe")
        return
    if not tarkista_otto(varasto, maara):
        return

    varasto.ota_varastosta(maara)
    flash(f"Varastosta otettiin {maara:g} yksikköä.", "onnistui")


def tarkista_otto(varasto, maara):
    """Ensure a requested removal is available in the warehouse."""
    if varasto.saldo == 0:
        flash("Varasto on tyhjä, mitään ei otettu.", "virhe")
        return False
    if maara > varasto.saldo:
        flash("Määrä ylittää varaston saldon.", "virhe")
        return False
    return True


def hae_varasto(varasto_id):
    """Return a warehouse by ID, showing a message if it doesn't exist."""
    tieto = current_app.extensions["varastot"].get(varasto_id)
    if tieto is None:
        flash("Varastoa ei löytynyt.", "virhe")
        return None
    return tieto["varasto"]


def lue_maara(arvo):
    """Parse a decimal input, accepting Finnish decimal commas."""
    try:
        maara = float(arvo.strip().replace(",", "."))
    except (AttributeError, ValueError):
        return None
    return maara if isfinite(maara) else None
