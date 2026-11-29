"""Web interface for the in-memory warehouse application."""

from flask import (
    Blueprint,
    Flask,
    current_app,
    redirect,
    render_template,
    request,
    url_for,
)

from helper import (
    kasittele_lisaaminen,
    kasittele_ottaminen,
    kasittele_varaston_luonti,
)

varasto_reitit = Blueprint("varasto", __name__)


def create_app():
    """Create the Flask application and its in-memory warehouse collection."""
    sovellus = Flask(__name__)
    sovellus.config["SECRET_KEY"] = "varasto-sovellus"
    sovellus.extensions["varastot"] = {}
    sovellus.register_blueprint(varasto_reitit)
    return sovellus


@varasto_reitit.get("/")
def index():
    """Render the warehouse list."""
    varastot = current_app.extensions["varastot"]
    return render_template("index.html", varastot=varastot)


@varasto_reitit.post("/varastot")
def luo_varasto():
    """Create a warehouse from the submitted form."""
    kasittele_varaston_luonti(request.form)
    return redirect(url_for("varasto.index"))


@varasto_reitit.post("/varastot/<int:varasto_id>/lisaa")
def lisaa_tavaraa(varasto_id):
    """Add stock to an existing warehouse."""
    kasittele_lisaaminen(varasto_id, request.form.get("maara", ""))
    return redirect(url_for("varasto.index"))


@varasto_reitit.post("/varastot/<int:varasto_id>/ota")
def ota_tavaraa(varasto_id):
    """Remove stock from an existing warehouse."""
    kasittele_ottaminen(varasto_id, request.form.get("maara", ""))
    return redirect(url_for("varasto.index"))


application = create_app()


if __name__ == "__main__":
    application.run(debug=True)
