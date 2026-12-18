from flask import Flask, render_template, request, jsonify
import secrets
import string

app = Flask(__name__)

WORDS = """
amber anchor apple arctic artist atlas autumn bamboo beacon berry biscuit blossom
bluebird breeze brook cactus candle canyon captain caramel cedar cherry cinnamon
cobalt comet coral cosmos cricket crystal daisy delta desert diamond dolphin dragon
ember emerald falcon feather fern festival fieldfire flannel galaxy garden garlic
ginger glacier golden gravel harbor hazel horizon igloo indigo island ivory jasmine
jigsaw jungle kettle lantern lavender lemon lightning lilac maple marble meadow melon
Kobaryo WeBall
""".split()

CHARACTER_GROUPS = {
    "lowercase": string.ascii_lowercase,
    "uppercase": string.ascii_uppercase,
    "numbers": string.digits,
    "symbols": "!@#$%^&*()-_=+[]{};:,.?/",
}
AMBIGUOUS_CHARACTERS = set("Il1O0o")
ALLOWED_SEPARATORS = {"-", "_", ".", " ", ""}

# For Boolean check
def require_boolean(options, key, default=False):
    """Read a JSON Boolean option and reject unexpected data types."""
    value = options.get(key, default)
    if not isinstance(value, bool):
        raise ValueError(f"Invalid value for {key}.")
    return value

# For Generated Settings / Length
def generate_random_password(options):
    """Generate a character password using the selected character groups."""
    try:
        length = int(options.get("length", 20))
    except (TypeError, ValueError):
        raise ValueError("Password length must be a whole number.")

    if length < 4 or length > 128:
        raise ValueError("Password length must be between 4 and 128.")

    pools = []

# For Charactor checking
    for option_name, character_group in CHARACTER_GROUPS.items():
        if require_boolean(options, option_name, True):
            pools.append(character_group)

    if not pools:
        raise ValueError("Choose at least one character type.")

    if require_boolean(options, "exclude_ambiguous", False):
        pools = [
            "".join(char for char in pool if char not in AMBIGUOUS_CHARACTERS)
            for pool in pools
        ]
        pools = [pool for pool in pools if pool]

        if not pools:
            raise ValueError("The selected character types have no characters left.")

    if length < len(pools):
        raise ValueError(
            "Password length must be at least the number of selected character types."
        )

    password_chars = [secrets.choice(pool) for pool in pools]
    combined_alphabet = "".join(pools)

    for _ in range(length - len(password_chars)):
        password_chars.append(secrets.choice(combined_alphabet))


    for index in range(len(password_chars) - 1, 0, -1):
        swap_index = secrets.randbelow(index + 1)
        password_chars[index], password_chars[swap_index] = (
            password_chars[swap_index],
            password_chars[index],
        )

    return "".join(password_chars)

# For Passphase
def generate_passphrase(options):
    """Generate a passphrase from randomly selected words."""
    try:
        count = int(options.get("word_count", 4))
    except (TypeError, ValueError):
        raise ValueError("Number of words must be a whole number.")

    if count < 2 or count > 12:
        raise ValueError("Number of words must be between 2 and 12.")

    capitalize_words = require_boolean(options, "capitalize_words", False)
    add_number = require_boolean(options, "phrase_number", False)
    add_symbol = require_boolean(options, "phrase_symbol", False)

    words = [secrets.choice(WORDS) for _ in range(count)]

    if capitalize_words:
        words = [word.capitalize() for word in words]

    separator = options.get("separator", "-")
    if not isinstance(separator, str) or separator not in ALLOWED_SEPARATORS:
        separator = "-"

    phrase = separator.join(words)

    if add_number:
        phrase += str(secrets.randbelow(10000)).zfill(4)

    if add_symbol:
        phrase += secrets.choice("!@#$%&*?")

    return phrase


@app.get("/")
def home():
    return render_template("index.html")


@app.post("/generate")
def generate():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request. Please submit your settings again."}), 400

    try:
        mode = data.get("mode", "random")

        if mode == "phrase":
            password = generate_passphrase(data)
        elif mode == "random":
            password = generate_random_password(data)
        else:
            raise ValueError("Choose a valid password-generation mode.")

        return jsonify({"password": password})

    except (ValueError, TypeError) as error:
        return jsonify({"error": str(error)}), 400


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
