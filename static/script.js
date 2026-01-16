/* =========================
   DICTIONARY ATTACK
========================= */
async function runDictionary() {
  const password = document.getElementById("dictPassword").value;
  const box = document.getElementById("dictResult");

  box.innerText = "Checking password in dictionary...";

  const res = await fetch("/api/dictionary", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ password })
  });

  const data = await res.json();

  if (data.found) {
    box.innerText = `Password FOUND in dictionary
Password: ${data.password}
Attempts: ${data.attempts}
Time: ${data.time} ms`;
  } else {
    box.innerText = `Password NOT found in dictionary
Attempts: ${data.attempts}
Time: ${data.time} ms`;
  }
}


/* =========================
   BRUTE FORCE ATTACK
========================= */
async function runBruteForce() {
  const password = document.getElementById("brutePassword").value;
  const box = document.getElementById("bruteResult");

  box.innerText = "Running brute force attack...";

  const res = await fetch("/api/bruteforce", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ password })
  });

  const data = await res.json();

  if (data.error) {
    box.innerText = data.error;
    return;
  }

  if (data.found) {
    box.innerText = `Password FOUND
Password: ${data.password}
Attempts: ${data.attempts}
Time: ${data.time} ms`;
  } else {
    box.innerText = `Password NOT found
Attempts: ${data.attempts}
Time: ${data.time} ms`;
  }
}


/* =========================
   RAINBOW TABLE ATTACK
========================= */
async function runRainbow() {
  const hash = document.getElementById("rainHash").value;
  const box = document.getElementById("rainResult");

  box.innerText = "Searching rainbow table...";

  const res = await fetch("/api/rainbow", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ hash })
  });

  const data = await res.json();

  if (data.found) {
    box.innerText = `Password found: ${data.password}`;
  } else {
    box.innerText = "Hash not found in rainbow table";
  }
}

/* =========================
   MINI CRUNCH
========================= */
async function runCrunch() {
  const charset = document.getElementById("charset").value;
  const min = document.getElementById("minLen").value;
  const max = document.getElementById("maxLen").value;
  const box = document.getElementById("crunchResult");

  box.innerText = "Generating wordlist...";

  const res = await fetch("/api/crunch", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ charset, min, max })
  });

  const data = await res.json();

  box.innerText =
    `Generated passwords (preview):\n\n${data.preview.join("\n")}`;
}

/* =========================
   HASH ANALYZER
========================= */
function toggleCost() {
  const algo = document.getElementById("hashAlgo").value;
  const box = document.getElementById("bcryptCostBox");
  if (box) {
    box.style.display = algo === "bcrypt" ? "block" : "none";
  }
}

async function runHash() {
  const password = document.getElementById("plainText").value;
  const algo = document.getElementById("hashAlgo").value;
  const cost = document.getElementById("bcryptCost")?.value || 12;
  const box = document.getElementById("hashResult");

  if (!password) {
    box.innerText = "Please enter a password.";
    return;
  }

  box.innerText = "Hashing...";

  const res = await fetch("/api/hash", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      password,
      algorithm: algo,
      cost
    })
  });

  const data = await res.json();

  if (data.error) {
    box.innerText = data.error;
    return;
  }

  box.innerText = `Hash:
${data.hash}

Time:
${data.time} ms`;
}


/* =========================
   HASHCAT SIMULATION
========================= */
async function runHashcat() {
  const hash = document.getElementById("hashcatHash").value;
  const mode = document.getElementById("hashcatMode").value;
  const attack = document.getElementById("hashcatAttack").value;
  const box = document.getElementById("hashcatResult");

  if (!hash) {
    box.innerText = "Please enter a hash.";
    return;
  }

  box.innerText = "Running Hashcat simulation...";

  const res = await fetch("/api/hashcat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ hash, mode, attack })
  });

  const data = await res.json();

  if (data.error) {
    box.innerText = data.error;
    return;
  }

  if (data.found) {
    box.innerText =
      `PASSWORD FOUND\n\n` +
      `Password: ${data.password}\n` +
      `Attempts: ${data.attempts}\n` +
      `Time: ${data.time} ms\n\n` +
      `${data.note}`;
  } else {
    box.innerText =
      `Password NOT found\n\n` +
      `Attempts: ${data.attempts}\n` +
      `Time: ${data.time} ms\n\n` +
      `${data.note}`;
  }
}
