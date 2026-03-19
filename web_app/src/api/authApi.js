import axios from 'axios';

const authApi = axios.create({
    baseURL: "http://localhost:8002/",
    headers: {"Content-Type": "application/json"}
})

authApi.interceptors.request.use(config => {
    const token = localStorage.getItem("token");
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});



// ------------------------------------------------------------------
// --------------------------- REGISTER -----------------------------
// ------------------------------------------------------------------

export const registerClient = async ({email, password, nume, prenume, social_media}) => {
    const res = await authApi.post(
        '/register/client',
        {email, password, nume, prenume, social_media}
    );
    return res.data;
}

export const registerOwner = async ({email, password}) => {
    const res = await authApi.post(
        '/register/owner',
        {email, password}
    );
    return res.data;
}


// ------------------------------------------------------------------
// ----------------------------- LOGIN ------------------------------
// ------------------------------------------------------------------

export const Login = async ({email, password}) => {
    const res = await authApi.post("/login", {email, password});
    return res.data;
}

// ------------------------------------------------------------------
// --------------------------- VALIDATE -----------------------------
// ------------------------------------------------------------------

export const Validate = async ({token}) => {
    const res = await authApi.post("/validate", {token});
    return res.data;
}


// ------------------------------------------------------------------
// -------------------------- INVALIDATE ----------------------------
// ------------------------------------------------------------------

export const Invalidate = async ({token}) => {
    const res = await authApi.post("/invalidate", {token});
    return res.data;
}



// ------------------------------------------------------------------
// ------------------------------ GET -------------------------------
// ------------------------------------------------------------------

export const getAllCLients = async () => {
    const res = await authApi.get("/clients");
    return res.data;
}

export const getCLientByEmail = async (email) => {
    const res = await authApi.get(`/clients/${email}`);
    return res.data;
}

export const getAllOwners = async () => {
    const res = await authApi.get("/owners");
    return res.data.users;
}

export const getOwnerByEmail = async (email) => {
    const res = await authApi.get(`/owners/${email}`);
    return res.data.user;
}


// ------------------------------------------------------------------
// ----------------------------- DELETE -----------------------------
// ------------------------------------------------------------------
//--------------------------needs testing
export const deleteAllClients = async () => {
    const res = await authApi.delete("/clients");
    return res.data;
}


export const deleteAllOwners = async () => {
    const res = await authApi.delete("/owners");
    return res.data;
}

export const deleteOwnerByEmail = async (email) => {
    const res = await authApi.delete(`/owners/${email}`);
    return res.data;
}

// ------------------------------------------------------------------
// ----------------------- PATCH (password) -------------------------
// ------------------------------------------------------------------
// -----                   also needs testing                --------

export const patchClient = async ({password}) => {
    const res = await authApi.patch("/clients/password", password);
    return res.data;
}

export const patchOwner = async ({password}) => {
    const res = await authApi.patch("/owners/password", password);
    return res.data;
}


export default authApi;






