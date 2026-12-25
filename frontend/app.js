const $ = (id) => document.getElementById(id);
let token = sessionStorage.getItem("token");

async function api(path, method = "GET", data) {
  const headers = { "Content-Type": "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;
  const res = await fetch(`/api/${path}`, { method, headers, body: data && JSON.stringify(data) });
  const json = await res.json();
  if (!res.ok) throw new Error(json.error);
  return json;
}

function show(user) {
  $("auth").hidden = Boolean(user);
  $("profile").hidden = !user;
  if (!user) return;
  $("email").textContent = user.email;
  $("profile").elements.name.value = user.name;
  $("profile").elements.bio.value = user.bio;
}

function logout() {
  token = null;
  sessionStorage.removeItem("token");
  show(null);
}

function onSubmit(id, action) {
  $(id).addEventListener("submit", async (event) => {
    event.preventDefault();
    $("message").textContent = "";
    try {
      await action(Object.fromEntries(new FormData(event.target)), event.target);
    } catch (err) {
      $("message").textContent = err.message;
    }
  });
}

onSubmit("register", async (data, form) => {
  await api("register", "POST", data);
  form.reset();
  $("message").textContent = "Compte créé. Vous pouvez vous connecter.";
});

onSubmit("login", async (data, form) => {
  token = (await api("login", "POST", data)).token;
  sessionStorage.setItem("token", token);
  form.reset();
  show(await api("profile"));
});

onSubmit("profile", async (data) => {
  show(await api("profile", "PUT", data));
  $("message").textContent = "Profil enregistré.";
});

$("logout").addEventListener("click", () => {
  logout();
  $("message").textContent = "Vous êtes déconnecté.";
});

if (token) api("profile").then(show).catch(logout);
