// Session helpers shared by the admin login and dashboard pages.
// The admin JWT from POST /api/auth/admin/login is kept in sessionStorage under "token".
const AdminSession = {
	key: "token",

	// Decoded payload of a stored, unexpired token, or null.
	read() {
		const token = sessionStorage.getItem(this.key);
		if (!token) return null;
		try {
			const part = token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/");
			const payload = JSON.parse(atob(part.padEnd(part.length + (4 - part.length % 4) % 4, "=")));
			if (payload.exp && payload.exp * 1000 <= Date.now()) {
				this.clear();
				return null;
			}
			return payload;
		} catch {
			this.clear();
			return null;
		}
	},

	token() { return this.read() ? sessionStorage.getItem(this.key) : null; },
	save(token) { sessionStorage.setItem(this.key, token); },
	clear() { sessionStorage.removeItem(this.key); },
};
