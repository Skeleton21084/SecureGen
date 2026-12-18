(() => {
  "use strict";

  const getElement = (id) => document.getElementById(id);
  const passwordOutput = getElement("password");
  const status = getElement("status");
  const generateButton = getElement("generateBtn");
  let mode = "random";

  getElement("length").addEventListener("input", () => {
    getElement("lengthValue").textContent = getElement("length").value;
  });

  function setMode(nextMode) {
    mode = nextMode;

    const isRandom = mode === "random";
    getElement("randomOptions").classList.toggle("hidden", !isRandom);
    getElement("phraseOptions").classList.toggle("hidden", isRandom);
    getElement("phraseOptions").hidden = isRandom;
    getElement("randomTab").classList.toggle("active", isRandom);
    getElement("phraseTab").classList.toggle("active", !isRandom);
    getElement("randomTab").setAttribute("aria-selected", String(isRandom));
    getElement("phraseTab").setAttribute("aria-selected", String(!isRandom));
    generateButton.textContent = isRandom
      ? "✦ Generate password"
      : "✦ Generate passphrase";
    status.textContent = "";
  }

  getElement("randomTab").addEventListener("click", () => setMode("random"));
  getElement("phraseTab").addEventListener("click", () => setMode("phrase"));

  function collectSettings() {
    if (mode === "phrase") {
      return {
        mode: mode,
        word_count: Number(getElement("wordCount").value),
        separator: getElement("separator").value,
        capitalize_words: getElement("capitalize").checked,
        phrase_number: getElement("phraseNumber").checked,
        phrase_symbol: getElement("phraseSymbol").checked
      };
    }

    return {
      mode: mode,
      length: Number(getElement("length").value),
      lowercase: getElement("lowercase").checked,
      uppercase: getElement("uppercase").checked,
      numbers: getElement("numbers").checked,
      symbols: getElement("symbols").checked,
      exclude_ambiguous: getElement("exclude").checked
    };
  }

  async function generatePassword() {
    const settings = collectSettings();

    generateButton.disabled = true;
    generateButton.textContent = "Generating…";
    status.textContent = "";

    try {
      const response = await fetch("/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(settings)
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.error || "Could not generate a password.");
      }

      passwordOutput.textContent = result.password;
      status.textContent = mode === "random"
        ? "Password generated successfully."
        : "Passphrase generated successfully.";

    } catch (error) {
      status.textContent = error.message || "Something went wrong. Please try again.";
    } finally {
      generateButton.disabled = false;
      generateButton.textContent = mode === "random"
        ? "✦ Generate password"
        : "✦ Generate passphrase";
    }
  }

  async function copyPassword() {
    const value = passwordOutput.textContent.trim();

    if (!value || value === "Click Generate to create one") {
      status.textContent = "Generate a password or passphrase first.";
      return;
    }

    try {
      if (!navigator.clipboard || !navigator.clipboard.writeText) {
        throw new Error("Clipboard access is unavailable in this browser context.");
      }

      await navigator.clipboard.writeText(value);
      status.textContent = "Copied to clipboard.";
    } catch (error) {
      status.textContent = "Copy failed. Check browser permissions or select and copy the result manually.";
    }
  }

  generateButton.addEventListener("click", generatePassword);
  getElement("copyBtn").addEventListener("click", copyPassword);
})();
