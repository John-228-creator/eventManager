import axios from "axios";


const clientApi = axios.create({
    baseURL: "http://localhost:8001/clients",
    headers: {"Content-Type": "application/json"}
})


clientApi.interceptors.request.use(config => {
    const token = localStorage.getItem("token");
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
})


// ----------------------------------------------------------------
// ----------------------------- GET ------------------------------
// ----------------------------------------------------------------

export const getClientByMongoId = async (id) => {
    const res = await clientApi.get(`/${id}`);
    return res.data;
}

// export const getClientsByFields = async ({email, nume, prenume, social_media}) => {
//     const res = await clientApi.get(...);
// }

export const getAllClients= async () => {
    const res = await clientApi.get("");
    return res.data;
}


// ----------------------------------------------------------------
// --------------------------- UPDATE -----------------------------
// ----------------------------------------------------------------

export const updateClient = async ({email, nume, prenume, social_media}) => {
    const res = await clientApi.patch(`/${email}`, {nume, prenume, social_media});
    return res.data;
}

export const deleteClientByEmail = async (email) => {
    const res = await clientApi.delete(`?email=${email}`);
    return res.data;
}
export default clientApi;

