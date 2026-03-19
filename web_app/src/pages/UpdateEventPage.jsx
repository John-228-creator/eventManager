import { useLocation } from "react-router-dom";
import {useState} from "react";
import {patchEvent} from "../api/eventApi.js";

const UpdateEventPage = () => {
    const { state } = useLocation();
    const event = state?.event;

    const [nume, setNume] = useState(event?.Nume || "");
    const [locatie, setLocatie] = useState(event?.Locatie || "");
    const [descriere, setDescriere] = useState(event?.Descriere || "");
    const [numarLocuri, setNumarLocuri] = useState(event?.NumarLocuri || "");

    const [success, setSuccess] = useState(null);
    const [message, setMessage] = useState(null);


    const onSubmit = async (e) => {
        e.preventDefault();

        try {
            await patchEvent({id: event.ID, nume, locatie, descriere, numarLocuri});
            setSuccess(true);
            setMessage("Event updated successfully!");
        }
        catch (err) {
            setSuccess(false);
            setMessage(err.response?.data?.detail || "An error occurred");
            console.error(err);
        }
    };

    return (
        <>
            <form className="add-event-form">
                <input
                    type="text"
                    value={nume}
                    onChange={(e) => setNume(e.target.value)}
                />

                <input
                    type="text"
                    value={locatie}
                    onChange={(e) => setLocatie(e.target.value)}
                />

                <input
                    type="text"
                    value={descriere}
                    onChange={(e) => setDescriere(e.target.value)}
                />

                <input
                    type="number"
                    value={numarLocuri}
                    onChange={(e) => setNumarLocuri(e.target.value)}
                    onWheelCapture={(e) => e.preventDefault()}
                />

                <button
                    type="submit"
                    value="Update"
                    onClick={onSubmit}
                >
                    Submit
                </button>
            </form>

            {success !== null &&
                <h2 className={
                    success ? "success-msg" : "error-msg"
                }>
                    {message}
                </h2>
            }
        </>
    )
}

export default UpdateEventPage