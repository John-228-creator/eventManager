import { useState } from "react";
import { postEvent } from "../api/eventApi.js";


const AddEventForm = ({ onSuccess }) => {
    const [nume, setNume] = useState("");
    const [locatie, setLocatie] = useState("");
    const [descriere, setDescriere] = useState("");
    const [numarLocuri, setNumarLocuri] = useState("");

    const [success, setSuccess] = useState(null);
    const [message, setMessage] = useState();


    const handleSubmit = async (e) => {
        e.preventDefault();

        try {
            await postEvent(
                {nume, locatie, descriere, numarLocuri: Number(numarLocuri)}
            );
            setSuccess(true);
        }
        catch (error) {
            setSuccess(false);
            setMessage(error.message);
        }
        finally {
            setTimeout(() => {
                if (onSuccess) onSuccess();
            }, 1500);
        }
        // console.log(`Success: ${success}`);
        // console.log(`Message: ${message}`);
    }

    return (
        <>
            <h1 className="form-page-title">Add Event</h1>

            <form
                className="add-event-form"
                onSubmit={ handleSubmit }
                id="add-event-form"
            >
                <input
                    required={true}
                    name="numeEveniment"
                    placeholder="Nume eveniment"
                    type="text"
                    value={nume}
                    id="add-event-name"
                    onChange={ (e) => setNume(e.target.value)}
                />
                <input
                    required={true}
                    name="locatieEveniment"
                    placeholder="Locatie"
                    type="text"
                    value={locatie}
                    id="add-event-locatie"
                    onChange={ (e) => setLocatie(e.target.value)}

                />
                <textarea
                    name="descriereEveniment"
                    placeholder="Descriere"
                    value={descriere}
                    id="add-event-descriere"
                    onChange={ (e) => setDescriere(e.target.value)}
                />
                <input
                    required={true}
                    name="numarLocuriEveniment"
                    placeholder="Numar Locuri"
                    type="number"
                    min="0"
                    max="1000"
                    value={numarLocuri}
                    id="numar-locuri-eveniment"
                    onChange={ (e) => setNumarLocuri(e.target.value) }
                    onWheelCapture={(e) => e.preventDefault()}
                />
            </form>

            {/* -------------------------- Form button ------------------------- */}
            <button
                type="submit"
                className="add-event-button"
                form="add-event-form"
            >
                Submit
            </button>

            {success !== null &&
                <h2 className={
                    success ? "success-msg" : "error-msg"
                }>
                    {success ? `Success: Event registered` : `Error: ${message}`}
                </h2>
            }
        </>
    )
}

export default AddEventForm