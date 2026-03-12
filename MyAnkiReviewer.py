import os
import json
import time
import random
import threading
import webbrowser
from http.server import SimpleHTTPRequestHandler
from socketserver import ThreadingTCPServer

# ==========================================================
# FILE CONFIG
# ==========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VOCAB_FILE = os.path.join(BASE_DIR, "vocab_bank.json")
INDEX_HTML = os.path.join(BASE_DIR, "index.html")

# ==========================================================
# NORMALIZER (ANTI-CRASH)
# ==========================================================

def normalize_term(term):

    def normalize_list(lst):
        result = []
        if isinstance(lst, list):
            for item in lst:
                if isinstance(item, dict):
                    result.append({
                        "en": item.get("en", ""),
                        "pt": item.get("pt", "")
                    })
                elif isinstance(item, str):
                    result.append({
                        "en": item,
                        "pt": ""
                    })
        return result

    return {
        "term": term.get("term", ""),
        "translation": term.get("translation", ""),
        "examples": normalize_list(term.get("examples", [])),
        "expressions": normalize_list(term.get("expressions", [])),
        "stats": term.get("stats", {})
    }

# ==========================================================
# LOAD & FILTER
# ==========================================================

def load_vocab():
    with open(VOCAB_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def filter_terms(data):
    results = []
    for value in data.values():
        stats = value.get("stats", {})
        if stats.get("seen", 0) > 0 and stats.get("correct", 0) == 0:
            results.append(normalize_term(value))
    return results

# ==========================================================
# HTML GENERATION
# ==========================================================

def generate_html(terms):

    total = len(terms)
    cards = ""

    for i, term in enumerate(terms):

        stats = term["stats"]

        examples_html = "".join(
            f"<li>{e['en']}<br><small>{e['pt']}</small></li>"
            for e in term["examples"]
        )

        expressions_html = "".join(
            f"<li>{e['en']}<br><small>{e['pt']}</small></li>"
            for e in term["expressions"]
        )

        cards += f"""
        <div class="card mb-3 shadow-sm vocab-card" id="card{i}">
            <div class="card-header toggle-header fw-semibold d-flex justify-content-between align-items-center"
                 data-target="#content{i}" style="cursor:pointer;">
                 <span>{term["translation"]}</span>
                 <div class="d-flex gap-2 align-items-center">
                     <span class="badge bg-danger">Wrong: {stats.get("wrong",0)}</span>
                     <span class="badge bg-warning text-dark">Don't know: {stats.get("dont_know",0)}</span>
                     <span class="badge bg-primary">{i+1}/{total}</span>
                 </div>
            </div>
            <div id="content{i}" class="collapse">
                <div class="card-body">
                    <h5 class="fw-bold mb-3">{term["term"]}</h5>

                    <p><strong>Examples:</strong></p>
                    <ul>{examples_html}</ul>

                    <p><strong>Expressions:</strong></p>
                    <ul>{expressions_html}</ul>

                    <div class="text-end mt-3">
                        <button class="btn btn-success btn-sm like-btn" data-card="card{i}">
                            👍 Learned
                        </button>
                    </div>

                </div>
            </div>
        </div>
        """

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Vocabulary Reinforcement</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
<script src="https://code.jquery.com/jquery-3.7.1.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</head>
<body class="bg-light">
<div class="container py-4">
<div class="text-center mb-3">
<h4>📚 Vocabulary Reinforcement</h4>
<p>Total Terms: <strong>{total}</strong></p>
</div>
{cards}
</div>

<script>
$(document).ready(function(){{
    initToggle();
    initLikeButton();
}});

// =============================================
// Toggle Control (existing behavior)
// =============================================
function initToggle(){{
    $(".toggle-header").click(function(){{
        var target = $(this).data("target");
        $(".collapse").not(target).collapse("hide");
        $(target).collapse("toggle");
    }});
}}

// =============================================
// Like Button Feature (NEW - Modular)
// =============================================
function initLikeButton(){{
    $(".like-btn").click(function(event){{
        event.stopPropagation();
        var cardId = $(this).data("card");
        $("#" + cardId).fadeOut(300, function(){{
            $(this).remove();
        }});
    }});
}}
</script>

</body>
</html>"""

    with open(INDEX_HTML, "w", encoding="utf-8") as f:
        f.write(html)

# ==========================================================
# SERVER
# ==========================================================

def start_server(port):
    os.chdir(BASE_DIR)

    class Handler(SimpleHTTPRequestHandler):
        def log_message(self, format, *args):
            return

    ThreadingTCPServer.allow_reuse_address = True

    with ThreadingTCPServer(("0.0.0.0", port), Handler) as httpd:
        httpd.serve_forever()

# ==========================================================
# MAIN
# ==========================================================

def main():

    port = random.randint(8000, 9000)

    if os.path.exists(INDEX_HTML):
        update_choice = input("HTML já existe. Deseja atualizar? (s/n): ").strip().lower()
        if update_choice != "s":
            threading.Thread(target=start_server, args=(port,), daemon=True).start()
            time.sleep(1)
            webbrowser.open(f"http://127.0.0.1:{port}/index.html")
            input("Press ENTER to exit...")
            return

    data = load_vocab()
    terms = filter_terms(data)

    generate_html(terms)

    threading.Thread(target=start_server, args=(port,), daemon=True).start()
    time.sleep(1)
    webbrowser.open(f"http://127.0.0.1:{port}/index.html")

    input("Press ENTER to exit...")

if __name__ == "__main__":
    main()