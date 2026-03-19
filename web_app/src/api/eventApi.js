import axios from 'axios';

const eventApi = axios.create({
    baseURL: "http://localhost:8000/",
    headers: {"Content-Type": "application/json"}
})

eventApi.interceptors.request.use(config => {
    const token = localStorage.getItem("token");
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

// ----------------------- Owners ------------------------
export const getOwnerEvents = async (owner_id) => {
    const res = await eventApi.get(`events?owner=${owner_id}`);
    return res.data;
}

export const getOwnerEventPackets = async (owner_id) => {
    const res = await eventApi.get(`event-packets?owner=${owner_id}`);
    return res.data;
}

// ------------------------ POST -------------------------
export const postEvent = async ({nume, locatie, descriere, numarLocuri}) => {
    return await eventApi.post(
        `events`, {nume, locatie, descriere, numarLocuri}
    );
}

export const postEventPacket = async ({nume, locatie, descriere, numarLocuri, event_ids}) => {
    return await eventApi.post(
        `event-packets`, {nume, locatie, descriere, numarLocuri, event_ids}
    );
}

// ------------------------ PATCH -------------------------
export const patchEvent = async ({id, nume, locatie, descriere, numarLocuri}) => {
    return await eventApi.patch(`events/${id}`, {nume, locatie, descriere, numarLocuri});
}

export const patchEventPacket = async ({id, nume, locatie, descriere, numarLocuri, event_ids}) => {
    return await eventApi.patch(`event-packets/${id}`, {nume, locatie, descriere, numarLocuri, event_ids});
}


// ----------------------- Delete ------------------------
export const deleteEventById = async (id) => {
    const res = await eventApi.delete(`events/${id}`);
    return res.data;
}

export const deleteEventPacketById = async (id) => {
    const res = await eventApi.delete(`event-packets/${id}`);
    return res.data;
}

// ----------------------- Guests -------------------------
export const getAllEvents = async () => {
    const res = await eventApi.get("events");
    return res.data;
}

export const getAllEventPackets = async () => {
    const res = await eventApi.get("event-packets");
    return res.data;
}

export default eventApi;
