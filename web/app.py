import os
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    send_file,
)
from pathlib import Path

from werkzeug.utils import secure_filename

from pka.ingest import ingest_file
from pka.query import query_documents
from pka.summary import summarize_text
from pka.qa import answer_question
from pka.generate import generate_content
from pka.db import export_db, import_db, init_db

ALLOWED_EXTENSIONS = {
    ".txt",
    ".pdf",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".bmp",
}
IMPORT_ALLOWED_EXTENSIONS = {".json"}


def allowed_file(filename: str, allowed: set[str]) -> bool:
    """Return ``True`` if ``filename`` has an allowed extension."""

    return Path(filename).suffix.lower() in allowed


app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "./temp_uploads"
app.secret_key = os.environ.get("SECRET_KEY", "supersecretkey")  # Required for flash messages
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

current_llm_model = "llama2"  # Default LLM model


@app.route("/")
def index():
    return render_template("index.html", current_llm_model=current_llm_model)


@app.route("/settings", methods=["POST"])
def settings():
    global current_llm_model
    new_model = request.form["llm_model"]
    current_llm_model = new_model
    flash(f"LLM model set to {current_llm_model}")
    return redirect(url_for("index"))


@app.route("/ingest", methods=["POST"])
def ingest():
    if "file" not in request.files:
        flash("No file part")
        return redirect(url_for("index"))
    file = request.files["file"]
    if file.filename == "":
        flash("No selected file")
        return redirect(url_for("index"))
    if file and allowed_file(file.filename or "", ALLOWED_EXTENSIONS):
        filename = secure_filename(file.filename or "")
        filepath = Path(app.config["UPLOAD_FOLDER"]) / filename
        file.save(str(filepath))
        try:
            ingest_file(filepath)
            flash(f"File {filename} ingested successfully!")
        except Exception as e:
            flash(f"Error ingesting file {filename}: {e}")
            print(f"Error ingesting file: {e}")
        finally:
            os.remove(str(filepath))  # Clean up the temporary file
    else:
        flash("Unsupported file type")
        return redirect(url_for("index"))
    return redirect(url_for("index"))


@app.route("/query", methods=["POST"])
def query():
    user_query = request.form["query"]
    try:
        results = query_documents(user_query)
        if results:
            flash("Query Results:")
            for doc in results:
                flash(f'Path: {doc["path"]}\n' f'Content: {doc["content"]}')
        else:
            flash("No documents found for your query.")
    except Exception as e:
        flash(f"Error querying documents: {e}")
        print(f"Error querying documents: {e}")
    return redirect(url_for("index"))


@app.route("/summarize", methods=["POST"])
def summarize():
    text_to_summarize = request.form["text_to_summarize"]
    try:
        summary = summarize_text(text_to_summarize, model=current_llm_model)
        flash(f"Summary: {summary}")
    except Exception as e:
        flash(f"Error summarizing text: {e}")
        print(f"Error summarizing text: {e}")
    return redirect(url_for("index"))


@app.route("/answer", methods=["POST"])
def answer():
    question = request.form["question"]
    try:
        answer_text = answer_question(question, model=current_llm_model)
        flash(f"Answer: {answer_text}")
    except Exception as e:
        flash(f"Error answering question: {e}")
        print(f"Error answering question: {e}")
    return redirect(url_for("index"))


@app.route("/generate", methods=["POST"])
def generate():
    prompt = request.form["prompt"]
    query = request.form.get("query")  # Optional query
    try:
        generated_content = generate_content(prompt, query=query, model=current_llm_model)
        flash(f"Generated Content: {generated_content}")
    except Exception as e:
        flash(f"Error generating content: {e}")
        print(f"Error generating content: {e}")
    return redirect(url_for("index"))


@app.route("/export", methods=["GET"])
def export():
    try:
        conn = init_db()
        export_path = Path(app.config["UPLOAD_FOLDER"]) / "knowledge_export.json"
        export_db(conn, export_path)
        flash("Database exported successfully!")
        return send_file(str(export_path), as_attachment=True, download_name="knowledge_export.json")
    except Exception as e:
        flash(f"Error exporting database: {e}")
        print(f"Error exporting database: {e}")
    return redirect(url_for("index"))


@app.route("/import", methods=["POST"])
def import_db_route():
    if "file" not in request.files:
        flash("No file part")
        return redirect(url_for("index"))
    file = request.files["file"]
    if file.filename == "":
        flash("No selected file")
        return redirect(url_for("index"))
    if file and allowed_file(file.filename or "", IMPORT_ALLOWED_EXTENSIONS):
        filename = secure_filename(file.filename or "")
        filepath = Path(app.config["UPLOAD_FOLDER"]) / filename
        file.save(str(filepath))
        try:
            conn = init_db()
            import_db(conn, filepath)
            flash(f"Database imported successfully from {filename}!")
        except Exception as e:
            flash(f"Error importing database from {filename}: {e}")
            print(f"Error importing database: {e}")
        finally:
            os.remove(str(filepath))
    else:
        flash("Unsupported file type")
        return redirect(url_for("index"))
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
