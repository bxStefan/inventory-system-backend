// dash/index.html: page script, kept out of the HTML so the Content-Security-Policy needs no 'unsafe-inline'
const session = AdminSession.read();
if (!session) location.replace("/dash/login/");

// Where the sidebar links go. The front-end URL comes from the token's audience (MAIN_URL_FE).
const LINKS = {
	docs: "https://bxstefan.github.io/inventory-system-backend/",
	legacy: "/docs/",
	// the phpMyAdmin container from compose.yaml (PMA_HOST_PORT, default 8080)
	pma: `${location.protocol}//${location.hostname}:8080/`,
	app: session?.aud || "http://localhost:3000",
};
const VIEWS = {
	overview: { src: "homepage.html", title: "Overview" },
	swagger: { src: "/swagger/", title: "API reference" },
};

const frame = document.getElementById("frame");
const loading = document.getElementById("loading");

document.getElementById("link-docs").href = LINKS.docs;
document.getElementById("link-legacy").href = LINKS.legacy;
document.getElementById("link-pma").href = LINKS.pma;
document.getElementById("link-app").href = LINKS.app;
if (session) {
	document.getElementById("admin-email").textContent = session.email;
	document.getElementById("admin-email").title = session.email;
	document.getElementById("avatar").textContent = (session.email || "A").charAt(0);
}

function go(view) {
	if (!VIEWS[view]) view = "overview";
	if (!AdminSession.read()) return location.replace("/dash/login/");

	document.querySelectorAll("[data-view]").forEach((el) => {
		if (el.dataset.view === view) el.setAttribute("aria-current", "page");
		else el.removeAttribute("aria-current");
	});
	document.title = `InSystem | ${VIEWS[view].title}`;
	if (location.hash.slice(1) !== view) history.replaceState(null, "", `#${view}`);

	loading.className = "loading";
	requestAnimationFrame(() => { if (!loading.classList.contains("done")) loading.classList.add("on"); });
	frame.src = VIEWS[view].src;
}
frame.addEventListener("load", () => loading.classList.add("done"));

document.querySelectorAll("[data-view]").forEach((el) => el.addEventListener("click", () => go(el.dataset.view)));
window.addEventListener("hashchange", () => go(location.hash.slice(1)));

const signout = document.getElementById("signout");
function closeModal() {
	if (!signout.open || signout.classList.contains("closing")) return;
	signout.classList.add("closing");
	// close after the fade-out; the timer covers browsers that skip the animation (hidden tab)
	const done = () => {
		clearTimeout(timer);
		if (!signout.classList.contains("closing")) return;
		signout.classList.remove("closing");
		signout.close();
	};
	const timer = setTimeout(done, 300);
	signout.addEventListener("animationend", done, { once: true });
}
document.getElementById("logout").addEventListener("click", () => signout.showModal());
signout.querySelector("[data-close]").addEventListener("click", closeModal);
signout.addEventListener("cancel", (e) => { e.preventDefault(); closeModal(); }); // Esc
signout.addEventListener("click", (e) => { // backdrop: a click on the dialog element outside its box
	const r = signout.getBoundingClientRect();
	if (e.target === signout && (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)) closeModal();
});
document.getElementById("signout-confirm").addEventListener("click", () => {
	AdminSession.clear();
	location.replace("/dash/login/");
});

// the token lasts 8 hours; send the admin back to sign in once it runs out
setInterval(() => { if (!AdminSession.read()) location.replace("/dash/login/"); }, 60000);

window.Dashboard = { go, links: LINKS };
if (session) go(location.hash.slice(1));
