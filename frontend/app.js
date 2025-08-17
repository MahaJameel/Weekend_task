// const $ = (sel) => document.querySelector(sel)
// const api = (path, opts = {}) =>
//   fetch(`/api${path}`, {
//     headers: { 'content-type': 'application/json', ...(opts.headers || {}) },
//     ...opts,
//   }).then(async r => {
//     const text = await r.text()
//     let data = null
//     try { data = text ? JSON.parse(text) : null } catch { /* noop */ }
//     if (!r.ok) throw new Error((data && (data.detail || data.message)) || r.statusText)
//     return data
//   })

// const toast = (msg, type='info') => {
//   const t = $('#toast')
//   t.textContent = msg
//   t.style.borderColor = type === 'error' ? '#ef4444' : 'rgba(255,255,255,.2)'
//   t.classList.remove('hidden')
//   setTimeout(() => t.classList.add('hidden'), 2200)
// }


// let ACCESS_TOKEN = null

// const setLoggedInUI = async () => {
//   $('#auth-forms').classList.add('hidden')
//   $('#app').classList.remove('hidden')

//   // Load /me
//   const me = await api('/me', { headers: { Authorization: `Bearer ${ACCESS_TOKEN}` } })
//   $('#user-id').textContent = me.id
//   $('#user-email').textContent = me.email

//   // Load profile (create if missing)
//   let pr = await api('/profile', { headers: { Authorization: `Bearer ${ACCESS_TOKEN}` } })
//   if (!pr.profile) pr.profile = {}
//   $('#pf-fullname').value = pr.profile.full_name || ''
// }

// const ensureProfile = async () => {
//   // Try to insert an empty row for this user if it doesn't exist yet
//   try {
//     const me = await api('/me', { headers: { Authorization: `Bearer ${ACCESS_TOKEN}` } })
//     // PATCH will fail if row doesn't exist; so first try a GET, if empty the backend returns placeholder.
//     // We'll trigger a save which will create the row via UPSERT-like behavior (policy allows insert if id==auth.uid()).
//     await api('/profile', {
//       method: 'PATCH',
//       headers: { Authorization: `Bearer ${ACCESS_TOKEN}` },
//       body: JSON.stringify({ full_name: '' })
//     })
//   } catch (_) { /* ignore */ }
// }

// $('#signup-form').addEventListener('submit', async (e) => {
//   e.preventDefault()
//   const email = $('#su-email').value.trim()
//   const password = $('#su-password').value
//   try {
//     const res = await api('/auth/signup', { method: 'POST', body: JSON.stringify({ email, password }) })
//     if (res.session && res.session.access_token) {
//       ACCESS_TOKEN = res.session.access_token
//       await ensureProfile()
//       await setLoggedInUI()
//     } else {
//       toast('Signed up! Check your email to confirm.', 'info')
//     }
//   } catch (err) {
//     toast(err.message || 'Sign up failed', 'error')
//   }
// })

// $('#login-form').addEventListener('submit', async (e) => {
//   e.preventDefault()
//   const email = $('#li-email').value.trim()
//   const password = $('#li-password').value
//   try {
//     const res = await api('/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) })
//     ACCESS_TOKEN = res.session?.access_token
//     if (!ACCESS_TOKEN) throw new Error('No session returned (email confirmation required?)')
//     await setLoggedInUI()
//   } catch (err) {
//     toast(err.message || 'Login failed', 'error')
//   }
// })

// $('#profile-form').addEventListener('submit', async (e) => {
//   e.preventDefault()
//   try {
//     const full_name = $('#pf-fullname').value
//     await api('/profile', {
//       method: 'PATCH',
//       headers: { Authorization: `Bearer ${ACCESS_TOKEN}` },
//       body: JSON.stringify({ full_name })
//     })
//     toast('Profile saved!')
//   } catch (err) {
//     toast(err.message || 'Save failed', 'error')
//   }
// })

// $('#logout-btn').addEventListener('click', async () => {
//   try {
//     await api('/auth/logout', { method: 'POST' })
//   } catch (_) {}
//   ACCESS_TOKEN = null
//   $('#app').classList.add('hidden')
//   $('#auth-forms').classList.remove('hidden')
//   toast('Logged out')
// })
// ===== Helpers =====
const $ = sel => document.querySelector(sel);
const API_BASE = "/api"; // all FastAPI routes are under /api

// Show toast message
const toast = (msg) => {
  const t = $("#toast");
  if (!t) return;
  t.textContent = msg;
  t.style.display = "block";
  setTimeout(() => (t.style.display = "none"), 2200);
};

// Helper for API calls with token
async function apiFetch(endpoint, options = {}) {
  const token = localStorage.getItem("access_token");
  const headers = {
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options.headers,
  };
  const res = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers,
  });

  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || "Request failed");
  }
  return res.json();
}

// Show section (signup/login/dashboard)
const show = (id) => {
  ["signup", "login", "dashboard"].forEach((s) =>
    $("#" + s).classList.add("hidden")
  );
  $("#" + id).classList.remove("hidden");
};

// ================== Page Logic ==================
document.addEventListener("DOMContentLoaded", async () => {
  const token = localStorage.getItem("access_token");

  try {
    if (token) {
      const me = await apiFetch("/me");
      const profile = await apiFetch("/profile");
      $("#user-email").textContent = me.email;
      $("#pf-fullname").value = profile.profile.full_name || "";
      show("dashboard");
      return;
    }
  } catch (e) {
    console.warn("Token invalid or expired");
    localStorage.removeItem("access_token");
  }

  // Default show signup
  show("signup");
});

// ================== Signup ==================
$("#signup-form")?.addEventListener("submit", async (e) => {
  e.preventDefault();
  const email = $("#su-email").value;
  const password = $("#su-password").value;

  try {
    const res = await apiFetch("/auth/signup", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    toast("Signup successful, please login.");
    show("login");
  } catch (err) {
    toast("Signup failed: " + err.message);
  }
});

// ================== Login ==================
$("#login-form")?.addEventListener("submit", async (e) => {
  e.preventDefault();
  const email = $("#li-email").value;
  const password = $("#li-password").value;

  try {
    const res = await apiFetch("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });

    localStorage.setItem("access_token", res.session.access_token);
    toast("Login successful!");

    const me = await apiFetch("/me");
    const profile = await apiFetch("/profile");
    $("#user-email").textContent = me.email;
    $("#pf-fullname").value = profile.profile.full_name || "";
    show("dashboard");
  } catch (err) {
    toast("Login failed: " + err.message);
  }
});

// ================== Profile Update ==================
$("#profile-form")?.addEventListener("submit", async (e) => {
  e.preventDefault();
  const full_name = $("#pf-fullname").value;

  try {
    await apiFetch("/profile", {
      method: "PATCH",
      body: JSON.stringify({ full_name }),
    });
    toast("Profile updated!");
  } catch (err) {
    toast("Update failed: " + err.message);
  }
});

// ================== Logout ==================
$("#logout-btn")?.addEventListener("click", async () => {
  try {
    await apiFetch("/auth/logout", { method: "POST" });
  } catch (err) {
    console.warn("Logout error:", err.message);
  }
  localStorage.removeItem("access_token");
  toast("Logged out!");
  show("login");
});

// ================== Delete Account ==================
$("#delete-account")?.addEventListener("click", async () => {
  if (!confirm("Delete account permanently?")) return;

  try {
    // Option 1: delete profile + user manually
    await apiFetch("/profile", { method: "DELETE" }); // you'd need to add this route
    localStorage.removeItem("access_token");
    toast("Account deleted.");
    show("signup");
  } catch (err) {
    toast("Delete failed: " + err.message);
  }
});

