// login/index.html: page script, kept out of the HTML so the Content-Security-Policy needs no 'unsafe-inline'
if (AdminSession.read()) location.replace("/dashboard");

const form = document.getElementById("loginForm");
const submit = document.getElementById("submit");
const status = document.getElementById("status");
const password = document.getElementById("password");
const reveal = document.getElementById("reveal");

reveal.addEventListener("click", () => {
	const show = password.type === "password";
	password.type = show ? "text" : "password";
	reveal.textContent = show ? "Hide" : "Show";
	reveal.setAttribute("aria-pressed", show);
});

function setStatus(text, ok = false) {
	status.textContent = text;
	status.classList.toggle("ok", ok);
}

form.addEventListener("submit", async (event) => {
	event.preventDefault();
	const email = form.email.value.trim();
	if (!email || !password.value) {
		setStatus("Enter your e-mail and password.");
		return;
	}

	submit.disabled = true;
	submit.textContent = "Signing in…";
	setStatus("");

	try {
		const response = await fetch("/api/auth/admin/login", {
			method: "POST",
			headers: { "Content-Type": "application/json" },
			body: JSON.stringify({ email, password: password.value }),
		});
		const data = await response.json().catch(() => ({}));

		if ((data.status ?? response.status) === 200 && data.token) {
			AdminSession.save(data.token);
			setStatus("Signed in. Redirecting…", true);
			location.href = "/dashboard";
			return;
		}
		setStatus(data.status === 401 ? "Wrong e-mail or password." : (data.description || "Sign in failed. Try again."));
	} catch {
		setStatus("Can't reach the server. Check your connection.");
	}
	submit.disabled = false;
	submit.textContent = "Sign in";
});

// Isometric warehouse floor, drawn once. Grid units: x to the lower right, y to the lower left, z up.
(function drawScene() {
	const svg = document.getElementById("scene");
	const NS = "http://www.w3.org/2000/svg";
	const S = 22, C = Math.cos(Math.PI / 6), H = 0.5;
	const P = (x, y, z) => [(x - y) * C * S, (x + y) * H * S - z * S];
	const pts = (list) => list.map((p) => P(...p).map((n) => n.toFixed(1)).join(",")).join(" ");

	let seed = 7;
	const rand = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

	const boxes = [];
	const box = (x, y, z, w, d, h, tone = "dark") => boxes.push({ x, y, z, w, d, h, tone });

	// floor plates
	const plates = [[0, 0, 13, 9], [15, 0, 9, 9], [0, 11, 13, 8], [15, 11, 9, 8], [-11, 0, 9, 9], [0, -11, 13, 9], [-11, 11, 9, 8], [15, -11, 9, 9]];
	plates.forEach(([x, y, w, d]) => box(x, y, -0.5, w, d, 0.5, "plate"));

	// racks of crates on the main plate
	for (let row = 0; row < 3; row++) {
		for (let col = 0; col < 7; col++) {
			for (let lvl = 0; lvl < 3; lvl++) {
				if (rand() < 0.18) continue;
				box(1 + row * 4, 1 + col, lvl, 1.6, 0.86, 0.86, rand() < 0.22 ? "lit" : "dark");
			}
		}
	}
	// a lit storage hall on the right plate
	box(16.5, 1.5, 0, 6, 6, 2.2, "frame");
	for (let i = 0; i < 3; i++) box(17.2 + i * 1.8, 2.2, 2.2, 1.2, 4.6, 0.5, "lit");
	// tanks and a pallet yard below
	[[2, 13], [5, 13], [2, 16]].forEach(([x, y]) => box(x, y, 0, 2, 2, 2.6, "dark"));
	for (let i = 0; i < 5; i++) box(8 + (i % 2) * 2, 12.5 + Math.floor(i / 2) * 2, 0, 1.4, 1.4, 0.7 + rand(), rand() < 0.3 ? "lit" : "dark");
	box(16.5, 12.5, 0, 6, 1.2, 0.6, "lit");
	for (let i = 0; i < 4; i++) box(16.5 + i * 1.6, 14.5, 0, 1.2, 3, 1 + rand() * 1.5, "dark");
	// outer plates, kept quiet
	for (let i = 0; i < 6; i++) box(-10 + (i % 3) * 2.6, 1 + Math.floor(i / 3) * 4, 0, 1.8, 3, 1 + rand() * 2, rand() < 0.25 ? "lit" : "dark");
	for (let i = 0; i < 5; i++) box(1 + i * 2.4, -9, 0, 1.6, 6, 0.8 + rand() * 1.4, rand() < 0.25 ? "lit" : "dark");

	const tones = {
		plate: ["#1d1e22", "#151619", "#111214"],
		dark: ["#2b2d33", "#1b1c20", "#151619"],
		frame: ["#202227", "#18191c", "#131417"],
		lit: ["url(#litTop)", "#1c3d78", "#152f5e"],
	};

	boxes.sort((a, b) => (a.x + a.w / 2 + a.y + a.d / 2 + a.z * 0.01) - (b.x + b.w / 2 + b.y + b.d / 2 + b.z * 0.01) || a.z - b.z);

	let markup = `<defs>
		<linearGradient id="litTop" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8bb8ff"/><stop offset="1" stop-color="#2f74e8"/></linearGradient>
	</defs>`;
	for (const b of boxes) {
		const { x, y, z, w, d, h } = b;
		const [top, left, right] = tones[b.tone];
		const topFace = pts([[x, y, z + h], [x + w, y, z + h], [x + w, y + d, z + h], [x, y + d, z + h]]);
		const cls = b.tone === "lit" ? ' class="lit"' : "";
		markup += `<g${cls} stroke="rgba(255,255,255,.05)" stroke-width="1" stroke-linejoin="round">
			<polygon points="${pts([[x, y + d, z], [x + w, y + d, z], [x + w, y + d, z + h], [x, y + d, z + h]])}" fill="${left}"/>
			<polygon points="${pts([[x + w, y, z], [x + w, y + d, z], [x + w, y + d, z + h], [x + w, y, z + h]])}" fill="${right}"/>
			<polygon points="${topFace}" fill="${top}"/>
		</g>`;
	}
	svg.innerHTML = markup;

	const bb = svg.getBBox();
	svg.setAttribute("viewBox", `${bb.x + bb.width * 0.05} ${bb.y + bb.height * 0.06} ${bb.width * 0.88} ${bb.height * 0.88}`);
})();
