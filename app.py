from flask import Flask, render_template, request, jsonify
import hashlib, itertools, time
import bcrypt
from argon2 import PasswordHasher

app = Flask(__name__)

# ================= PAGE ROUTES =================

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/dictionary")
def dictionary_page():
    return render_template("dictionary.html")

@app.route("/bruteforce")
def bruteforce_page():
    return render_template("bruteforce.html")

@app.route("/rainbow")
def rainbow_page():
    return render_template("rainbow.html")

@app.route("/crunch")
def crunch_page():
    return render_template("crunch.html")

@app.route("/identify")
def identify():
    return render_template("identify.html")

@app.route("/hashcat")
def hashcat_page():
    return render_template("hashcat.html")

@app.route("/hash")
def hash_analyzer_page():
    return render_template("hash_analyzer.html")





# ================= API ROUTES =================

@app.route("/api/dictionary", methods=["POST"])
def dictionary_api():
    password = request.json["password"]
    start = time.time()
    attempts = 0

    with open("rockyou.txt", "r", errors="ignore") as f:
        for word in f:
            word = word.strip()
            attempts += 1
            if word == password:
                return jsonify({
                    "found": True,
                    "password": password,
                    "attempts": attempts,
                    "time": round((time.time() - start) * 1000, 2)
                })

    return jsonify({
        "found": False,
        "attempts": attempts,
        "time": round((time.time() - start) * 1000, 2)
    })


@app.route("/api/bruteforce", methods=["POST"])
def bruteforce_api():
    target = request.json["password"]

    # safety validation
    if len(target) > 4:
        return jsonify({
            "error": "Password length must be at most 4 characters"
        })

    charset = "abcdefghijklmnopqrstuvwxyz0123456789"
    max_len = 4

    start = time.time()
    attempts = 0

    for length in range(1, max_len + 1):
        for combo in itertools.product(charset, repeat=length):
            guess = "".join(combo)
            attempts += 1

            if guess == target:
                return jsonify({
                    "found": True,
                    "password": guess,
                    "attempts": attempts,
                    "time": round((time.time() - start) * 1000, 2)
                })

    return jsonify({
        "found": False,
        "attempts": attempts,
        "time": round((time.time() - start) * 1000, 2)
    })




@app.route("/api/rainbow", methods=["POST"])
def rainbow_api():
    target = request.json["hash"]
    table = {}

    with open("rockyou.txt", "r", errors="ignore") as f:
        for w in f:
            w = w.strip()
            table[hashlib.md5(w.encode()).hexdigest()] = w

    return jsonify({
        "found": target in table,
        "password": table.get(target)
    })

@app.route("/api/crunch", methods=["POST"])
def crunch_api():
    d = request.json
    words = []

    for l in range(int(d["min"]), int(d["max"]) + 1):
        for c in itertools.product(d["charset"], repeat=l):
            words.append("".join(c))
            if len(words) == 20:
                break

    return jsonify({"preview": words})


@app.route("/api/hashcat", methods=["POST"])
def hashcat_api():
    data = request.json
    target_hash = (data.get("hash") or "").strip().lower()
    mode = (data.get("mode") or "md5").lower()          # md5, sha1, sha256
    attack = (data.get("attack") or "dictionary").lower()  # dictionary, bruteforce

    # SAFE LIMITS (educational)
    MAX_WORDS = 14344393          # only scan first N words from rockyou
    BF_MAX_LEN = 4             # brute force up to length 4
    BF_CHARSET = "abc123"      # small charset to prevent misuse

    algo_map = {"md5": "md5", "sha1": "sha1", "sha256": "sha256"}
    if mode not in algo_map:
        return jsonify({"error": "Unsupported mode"}), 400

    def h(s: str) -> str:
        return hashlib.new(algo_map[mode], s.encode()).hexdigest()

    start = time.time()
    attempts = 0

    if attack == "dictionary":
        try:
            with open("rockyou.txt", "r", errors="ignore") as f:
                for line in f:
                    word = line.strip()
                    if not word:
                        continue
                    attempts += 1
                    if h(word) == target_hash:
                        return jsonify({
                            "found": True,
                            "password": word,
                            "attempts": attempts,
                            "time": round((time.time() - start) * 1000, 2),
                            "note": f"Simulated Hashcat (safe cap: first {MAX_WORDS} words)"
                        })
                    if attempts >= MAX_WORDS:
                        break
        except FileNotFoundError:
            return jsonify({"error": "rockyou.txt not found"}), 400

        return jsonify({
            "found": False,
            "attempts": attempts,
            "time": round((time.time() - start) * 1000, 2),
            "note": f"Simulated Hashcat (safe cap: first {MAX_WORDS} words)"
        })

    if attack == "bruteforce":
        for length in range(1, BF_MAX_LEN + 1):
            for combo in itertools.product(BF_CHARSET, repeat=length):
                guess = "".join(combo)
                attempts += 1
                if h(guess) == target_hash:
                    return jsonify({
                        "found": True,
                        "password": guess,
                        "attempts": attempts,
                        "time": round((time.time() - start) * 1000, 2),
                        "note": f"Simulated Hashcat (safe charset='{BF_CHARSET}', maxlen={BF_MAX_LEN})"
                    })

        return jsonify({
            "found": False,
            "attempts": attempts,
            "time": round((time.time() - start) * 1000, 2),
            "note": f"Simulated Hashcat (safe charset='{BF_CHARSET}', maxlen={BF_MAX_LEN})"
        })

    return jsonify({"error": "Unsupported attack type"}), 400

@app.route("/api/hash", methods=["POST"])
def hash_api():
    data = request.json
    password = data["password"]
    algo = data["algorithm"]
    cost = int(data.get("cost", 12))

    start = time.time()

    if algo == "md5":
        result = hashlib.md5(password.encode()).hexdigest()
    elif algo == "sha256":
        result = hashlib.sha256(password.encode()).hexdigest()
    elif algo == "bcrypt":
        salt = bcrypt.gensalt(rounds=cost)
        result = bcrypt.hashpw(password.encode(), salt).decode()
    elif algo == "scrypt":
        result = hashlib.scrypt(
            password.encode(),
            salt=b"salt",
            n=16384,
            r=8,
            p=1
        ).hex()
    elif algo == "argon2id":
        ph = PasswordHasher()
        result = ph.hash(password)
    else:
        return jsonify({"error": "Unsupported algorithm"}), 400

    elapsed = round((time.time() - start) * 1000, 2)

    return jsonify({
        "hash": result,
        "time": elapsed
    })


# ================= RUN =================

if __name__ == "__main__":
    print("Starting Flask server...")
    app.run(debug=True, use_reloader=False)
