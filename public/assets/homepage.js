// dashboard/homepage.html: page script, kept out of the HTML so the Content-Security-Policy needs no 'unsafe-inline'
const dashboard = window.parent !== window ? window.parent.Dashboard : null;
const session = AdminSession.read();
const token = AdminSession.token();

if (session) {
	document.getElementById("token").textContent = `${token.slice(0, 12)}${"•".repeat(24)}${token.slice(-6)}`;
	document.getElementById("greeting").textContent = `Signed in as ${session.email}.`;

	const time = (s) => new Date(s * 1000).toLocaleString([], { dateStyle: "medium", timeStyle: "short" });
	if (session.iat) document.getElementById("issued").textContent = time(session.iat);

	const showExpiry = () => {
		const left = Math.max(0, session.exp * 1000 - Date.now());
		const h = Math.floor(left / 3600000), m = Math.floor(left / 60000) % 60;
		document.getElementById("expires").textContent = `Expires in ${h ? h + " h " : ""}${m} min`;
		document.getElementById("dot").classList.toggle("low", left < 1800000);
	};
	if (session.exp) { showExpiry(); setInterval(showExpiry, 30000); }
}

document.getElementById("copy").addEventListener("click", async (e) => {
	const btn = e.currentTarget;
	try {
		await navigator.clipboard.writeText(token);
	} catch {
		// clipboard API needs a secure context; fall back for plain-http deployments
		const area = Object.assign(document.createElement("textarea"), { value: token });
		document.body.append(area);
		area.select();
		document.execCommand("copy");
		area.remove();
	}
	btn.textContent = "Copied";
	setTimeout(() => (btn.textContent = "Copy"), 1200);
});

if (dashboard) {
	document.getElementById("docs").href = dashboard.links.docs;
	document.getElementById("app").href = dashboard.links.app;
	document.querySelector("[data-go]").addEventListener("click", () => dashboard.go("swagger"));
}
