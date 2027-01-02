from __future__ import annotations

import os
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, request, send_file


ROOT_DIR = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT_DIR / "backend"
DEFAULT_TEMPLATE_DIR = (
    ROOT_DIR / "templates"
    if (ROOT_DIR / "templates").is_dir()
    else ROOT_DIR / "uploads" / "templates"
)
DEFAULT_OUTPUT_DIR = ROOT_DIR / "central_api" / "outputs"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from services.lab_mech_docx import (  # noqa: E402
    fill_header_placeholders,
    fill_mech_docx_tables,
    safe_open_docx,
)


def _safe_filename(value: Any, fallback: str) -> str:
    text = str(value or "").strip()
    text = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", text).strip(" .")
    return (text or fallback)[:150] + ".docx"


def _api_key_required() -> str:
    return str(os.getenv("CENTRAL_API_KEY") or "").strip()


def _authorized() -> bool:
    expected = _api_key_required()
    if not expected:
        return os.getenv("CENTRAL_API_ALLOW_INSECURE", "0").lower() in {"1", "true", "yes"}
    supplied = request.headers.get("X-ITAC-API-Key", "")
    return supplied == expected


def _require_api_key():
    if not _authorized():
        return jsonify({"ok": False, "error": "unauthorized"}), 401
    return None


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = int(os.getenv("CENTRAL_MAX_REQUEST_BYTES", "5242880"))

    @app.get("/health")
    def health():
        return jsonify({"ok": True, "service": "itac-central-api", "version": "1"})

    @app.get("/v1/capabilities")
    def capabilities():
        denied = _require_api_key()
        if denied:
            return denied
        return jsonify({
            "ok": True,
            "service": "itac-central-api",
            "capabilities": ["lab-mech-docx"],
            "data_policy": "stateless-request-response",
        })

    @app.post("/v1/lab/mech/docx")
    def mech_docx():
        denied = _require_api_key()
        if denied:
            return denied

        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"ok": False, "error": "JSON object required"}), 400

        template_name = str(payload.get("template") or "QET-01-01.docx").strip()
        if Path(template_name).name != template_name or not template_name.lower().endswith(".docx"):
            return jsonify({"ok": False, "error": "invalid template name"}), 400

        template_dir = Path(os.getenv("CENTRAL_TEMPLATE_DIR") or DEFAULT_TEMPLATE_DIR)
        template_path = template_dir / template_name
        if not template_path.is_file():
            return jsonify({"ok": False, "error": "template not found", "template": template_name}), 404

        report = payload.get("report")
        if not isinstance(report, dict):
            return jsonify({"ok": False, "error": "report object required"}), 400

        output_dir = Path(os.getenv("CENTRAL_OUTPUT_DIR") or DEFAULT_OUTPUT_DIR)
        output_dir.mkdir(parents=True, exist_ok=True)

        try:
            doc = safe_open_docx(str(template_path))
            fill_header_placeholders(doc, report)
            fill_mech_docx_tables(doc, report)

            output_name = _safe_filename(
                report.get("entrust_no") or report.get("report_no"),
                "mechanical-report",
            )
            output_path = output_dir / output_name
            doc.save(str(output_path))
        except Exception as exc:
            app.logger.exception("central DOCX export failed")
            return jsonify({"ok": False, "error": "docx export failed", "detail": str(exc)}), 500

        return send_file(
            output_path,
            as_attachment=True,
            download_name=output_name,
            mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )

    return app


app = create_app()


if __name__ == "__main__":
    host = os.getenv("CENTRAL_API_HOST", "127.0.0.1")
    port = int(os.getenv("CENTRAL_API_PORT", "8090"))
    app.run(host=host, port=port)
